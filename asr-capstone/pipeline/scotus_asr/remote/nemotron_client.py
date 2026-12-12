"""Sending one piece of audio to the Nemotron server, and reading the answer.

The request is the model card's own (huggingface.co/nvidia/NVIDIA-Nemotron-3.5-
Transcribe-30B-A4B): OpenAI-style `/v1/chat/completions`, the audio as a base64
`audio_url`, thinking off, temperature 0, seed 0, and
`mm_processor_kwargs: {capture_ctc_timestamps: true}` for word times. The times come
back beside the answer as `ctc_timestamps.words[] {word, start, end, speaker}`, in
seconds from the start of the piece, with `ctc_timestamps.error` set when the
alignment failed.

**Whose words.** The transcript's own words are kept (with their punctuation and
capitals, which the scoring rules read), and the alignment's times are copied onto
them by matching the two word lists. The alignment head may spell words differently
or drop punctuation, so they are matched on a stripped, lowercase form; a transcript
word the alignment has no time for gets one interpolated from its neighbours.

**Loops.** Like every other engine here, a piece that comes back looking like a
repetition loop is decoded again at a higher temperature (`asr/base.py`,
`decode_with_fallback`), so Nemotron gets the same protection and no more.
"""

from __future__ import annotations

import base64
import difflib
import logging
import re
import time
from dataclasses import dataclass, field

import requests

from ..asr.base import Word

logger = logging.getLogger(__name__)

MODEL = "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B"

#: The card's prompts, with one sentence added from the card's own timestamp prompt:
#: "Write numbers in their standard written form."
#:
#: Why the addition. With the card's verbatim prompt word for word ("verbatim-card"
#: below), Nemotron spells numbers as spoken: "six oh two" for section 602, "zero eight
#: thirteen fourteen" for docket 08-1314. The court record and every other engine here
#: write digits, and the scoring normalizer turns "six oh two" into three tokens, so
#: each number counts as several errors. On the first pilot arguments (8 Nov 2026,
#: 22 h kept in D:/scotus-corpus/superseded/run-scotus250-nemotron-cardprompt) that
#: put Nemotron 3-6 points behind Qwen3 and Whisper on the standard rule, mostly from
#: numbers. Fillers and repetitions are still asked for, so the text stays verbatim.
_CARD_VERBATIM = ("Audio transcription. Language: as spoken. Wording: verbatim, including "
                  "fillers and repetitions. Formatting: punctuation and capitalization. "
                  "Output: transcript only.")
_CARD_CLEAN = ("Audio transcription. Language: as spoken. Wording: omit fillers and "
               "accidental repetitions; keep the remaining spoken wording unchanged. "
               "Formatting: punctuation and capitalization. Output: transcript only.")
_NUMBERS = "Write numbers in their standard written form. "
PROMPTS = {
    "verbatim": _CARD_VERBATIM.replace("Output:", _NUMBERS + "Output:"),
    "clean": _CARD_CLEAN.replace("Output:", _NUMBERS + "Output:"),
    "verbatim-card": _CARD_VERBATIM,
    # The wording NVIDIA's technical report uses when it wants written numbers
    # (Appendix A.1, its FLEURS prompt): the number form goes inside the Formatting
    # field. The sentence added above, outside it, changed nothing (9 Nov 2026).
    "verbatim-numbers": ("Audio transcription. Language: as spoken. Wording: verbatim, "
                         "including fillers and repetitions. Formatting: punctuation and "
                         "capitalization; numbers in their standard written form. Output: "
                         "transcript only."),
}

#: Room for 280 s of the densest argument (about 1,100 tokens) four times over, and a
#: bound on a runaway loop.
MAX_TOKENS = 4096

#: Under RunPod's 100 s proxy limit, so a slow answer fails here, cleanly, first.
REQUEST_TIMEOUT = 95

#: For whole recordings (55-minute pieces, sent over a direct connection, not the
#: proxy). The card: "A dense one-hour conversation can need about 20,000 output
#: tokens. For long recordings, raise `max_tokens` or remove it."
LONG_MAX_TOKENS = 24_000
LONG_REQUEST_TIMEOUT = 1800

#: HTTP statuses that mean "try again": the proxy timed out (524), or the server or
#: proxy is briefly unavailable.
RETRYABLE = {408, 425, 429, 500, 502, 503, 504, 520, 522, 524}

_TAG = re.compile(r"<[^<>\s]{1,40}>")
_STRIP = re.compile(r"[^\w']+")


class RetryableError(RuntimeError):
    """The piece can be sent again: timeout, proxy or server hiccup."""


class FatalError(RuntimeError):
    """Sending again will not help: bad token, bad request, server misconfigured."""


@dataclass
class Answer:
    """What came back for one piece."""

    text: str
    words: list[Word] = field(default_factory=list)
    alignment_error: str | None = None
    latency: float = 0.0
    output_tokens: int | None = None
    timed_words: int = 0       # words the alignment gave a time
    interpolated_words: int = 0


class NemotronClient:
    """One server, one prompt. Thread-safe enough for a pool: one session per thread."""

    def __init__(self, base_url: str, token: str, prompt: str = "verbatim",
                 timeout: float = REQUEST_TIMEOUT, max_tokens: int = MAX_TOKENS):
        if prompt not in PROMPTS:
            raise ValueError(f"prompt must be one of {', '.join(PROMPTS)}")
        self.base_url = base_url.rstrip("/")
        self.prompt = prompt
        self.timeout = timeout
        self.max_tokens = max_tokens
        self._token = token

    #: Not the library's default name. On 4 Dec 2026 something between the laptop and a
    #: Community pod's public port dropped every plain-HTTP request whose User-Agent was
    #: "python-requests/..." (no answer, while curl and any other name got one at once),
    #: so a serving pod looked dead to ready() for as long as it was rented.
    USER_AGENT = "scotus-asr-client/1.0"

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._token}", "User-Agent": self.USER_AGENT}

    def ready(self) -> bool:
        """Is the server up and accepting our token?"""
        try:
            health = requests.get(f"{self.base_url}/health", timeout=15,
                                  headers={"User-Agent": self.USER_AGENT})
            if health.status_code != 200:
                return False
            models = requests.get(f"{self.base_url}/v1/models", headers=self._headers(),
                                  timeout=15)
            return models.status_code == 200
        except requests.RequestException:
            return False

    def request_body(self, audio: bytes, mime: str, temperature: float) -> dict:
        """The card's request, for one piece."""
        data = base64.b64encode(audio).decode("ascii")
        return {
            "model": MODEL,
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": PROMPTS[self.prompt]},
                {"type": "audio_url", "audio_url": {"url": f"data:{mime};base64,{data}"}},
            ]}],
            "temperature": temperature,
            "top_p": 1.0,
            "max_tokens": self.max_tokens,
            "seed": 0,
            "chat_template_kwargs": {"enable_thinking": False},
            "skip_special_tokens": False,
            "spaces_between_special_tokens": False,
            "mm_processor_kwargs": {"capture_ctc_timestamps": True},
        }

    def transcribe(self, audio: bytes, offset: float, seconds: float | None = None,
                   mime: str = "audio/mpeg", temperature: float = 0.0,
                   session: requests.Session | None = None) -> Answer:
        """Send one piece. Word times come back shifted to the whole recording.

        Raises:
            RetryableError: timeouts, proxy errors, server hiccups.
            FatalError: anything that will fail the same way again.
        """
        http = session or requests
        body = self.request_body(audio, mime, temperature)
        started = time.monotonic()
        try:
            reply = http.post(f"{self.base_url}/v1/chat/completions", json=body,
                              headers=self._headers(), timeout=self.timeout)
        except requests.Timeout as error:
            raise RetryableError(f"no answer within {self.timeout:.0f} s") from error
        except requests.ConnectionError as error:
            raise RetryableError(f"connection failed: {type(error).__name__}") from error
        latency = time.monotonic() - started

        if reply.status_code in RETRYABLE:
            raise RetryableError(f"HTTP {reply.status_code}: {reply.text[:200]}")
        if reply.status_code != 200:
            raise FatalError(f"HTTP {reply.status_code}: {reply.text[:500]}")
        try:
            data = reply.json()
        except ValueError as error:
            raise RetryableError(f"reply was not JSON: {reply.text[:200]}") from error
        answer = parse_reply(data, offset, seconds)
        answer.latency = latency
        return answer


def clean_text(content: str) -> str:
    """The transcript without special tags (<spk:0>, <noise>, ...) or extra spaces."""
    return " ".join(_TAG.sub(" ", content or "").split())


def _norm(word: str) -> str:
    return _STRIP.sub("", word.lower())


def parse_reply(data: dict, offset: float, seconds: float | None = None) -> Answer:
    """Text and timed words from one chat-completions reply."""
    try:
        message = data["choices"][0]["message"]
    except (KeyError, IndexError, TypeError) as error:
        raise FatalError(f"unexpected reply shape: {str(data)[:300]}") from error
    text = clean_text(message.get("content") or "")
    usage = data.get("usage") or {}
    stamps = data.get("ctc_timestamps") or {}
    error = stamps.get("error")
    aligned = stamps.get("words") or []
    words, timed, guessed = attach_times(text.split(), aligned, offset, seconds)
    return Answer(text=text, words=words, alignment_error=str(error) if error else None,
                  output_tokens=usage.get("completion_tokens"), timed_words=timed,
                  interpolated_words=guessed)


#: Loop clean-up for whole-recording pieces, after NVIDIA's guardrail (technical
#: report, section 4.1 and Appendix E: "collapses long exact repetitions to a single
#: copy", adapted from the Qwen3-ASR toolkit). A phrase of up to COLLAPSE_MAX_PERIOD
#: words repeated back to back, at least COLLAPSE_MIN_COPIES times and over at least
#: COLLAPSE_MIN_WORDS words, keeps its first copy only. The 30-word floor is the
#: project's own loop threshold (asr/base.py, LOOP_REPEATED_WORDS): no clean chunk in
#: 26,161 had a run over 19 words, so real speech ("no, no, no, no") is left alone.
COLLAPSE_MAX_PERIOD = 20
COLLAPSE_MIN_COPIES = 4
COLLAPSE_MIN_WORDS = 30


def collapse_repeats(words: list[Word]) -> tuple[list[Word], int]:
    """Drop the extra copies of a long back-to-back repetition. Returns (words, dropped)."""
    keys = [_norm(w.text) for w in words]
    drop = [False] * len(words)
    for period in range(1, COLLAPSE_MAX_PERIOD + 1):
        i = period
        while i < len(keys):
            if keys[i] != keys[i - period] or not keys[i]:
                i += 1
                continue
            start, end = i - period, i
            while end < len(keys) and keys[end] == keys[end - period]:
                end += 1
            span = end - start
            if span >= COLLAPSE_MIN_WORDS and span >= COLLAPSE_MIN_COPIES * period:
                for k in range(start + period, end):
                    drop[k] = True
            i = end + 1
    kept = [w for w, d in zip(words, drop) if not d]
    return kept, len(words) - len(kept)


def attach_times(tokens: list[str], aligned: list[dict], offset: float,
                 seconds: float | None = None) -> tuple[list[Word], int, int]:
    """Give each transcript word a time from the alignment's word list.

    Matched on a stripped lowercase form, so "Court," takes the time of "court".
    Words left without a time are placed between their timed neighbours, evenly.
    If the alignment returned nothing, every word is spread evenly over the piece
    (`seconds`) and counted as interpolated, so the result says how much of its
    timing is a guess.

    Returns:
        (words, how many had a real time, how many were interpolated)
    """
    if not tokens:
        return [], 0, 0
    if not aligned and seconds:
        step = seconds / len(tokens)
        words = [Word(text=" " + tok, start=round(offset + k * step, 3),
                      end=round(offset + (k + 1) * step, 3)) for k, tok in enumerate(tokens)]
        return words, 0, len(tokens)
    starts: list[float | None] = [None] * len(tokens)
    ends: list[float | None] = [None] * len(tokens)
    a_norm = [_norm(str(w.get("word", ""))) for w in aligned]
    t_norm = [_norm(t) for t in tokens]
    matcher = difflib.SequenceMatcher(a=t_norm, b=a_norm, autojunk=False)
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            w = aligned[block.b + k]
            starts[block.a + k] = float(w["start"])
            ends[block.a + k] = float(w["end"])
    timed = sum(s is not None for s in starts)

    # Fill the gaps: between the timed words either side, evenly.
    first_time = next((s for s in starts if s is not None), 0.0)
    last_time = next((e for e in reversed(ends) if e is not None), first_time)
    i = 0
    while i < len(tokens):
        if starts[i] is not None:
            i += 1
            continue
        j = i
        while j < len(tokens) and starts[j] is None:
            j += 1
        left = ends[i - 1] if i > 0 else first_time
        right = starts[j] if j < len(tokens) else max(last_time, left)
        step = (right - left) / (j - i + 1) if right > left else 0.0
        for k in range(i, j):
            starts[k] = left + step * (k - i + 1) - step / 2 if step else left
            ends[k] = starts[k] + (step / 2 if step else 0.0)
        i = j

    words = [Word(text=" " + tok, start=round(offset + s, 3), end=round(offset + max(e, s), 3))
             for tok, s, e in zip(tokens, starts, ends)]
    return words, timed, len(tokens) - timed
