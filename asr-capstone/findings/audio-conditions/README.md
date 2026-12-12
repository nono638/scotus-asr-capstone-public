# Audio conditions: time-aligned labels of what the audio is like

Started 9 December 2026 (Noah asked; plan approved by Noah the same night, before it was
written down in full). Claude Code (Claude Opus 5.5) wrote the code and ran it, with Claude
sub-agents for the separate tool families. **Pilot only so far**; nothing here feeds the site,
the counts or any other finding yet.

## The question

Where in the audio do the engines go wrong, and what was the audio like there? Silence and
long pauses, two people talking at once, background noise, an echoing room, music or hold
music, laughter, telephone-band audio, clipping, fast or slow talk, high or low voices,
another language. Each label is a time span (or a per-second value) in one recording, so a
later analysis can line it up against the places where the engines insert, skip, substitute
or loop.

**The labels come from the audio alone.** No transcript, no engine output, no error rate is
read to make them, so relating them to the engines' errors is not circular. (One exception,
in choosing the sample, not the labels: the Earnings-22 call with the most Korean speech was
picked on purpose, from the breakdown search's notes, so the language label has something to
find.) Whisper's own language detection and voice detection are not used, because Whisper is
one of the engines under test.

## The tools, and why these

Each family runs in its own Python environment under `D:/audio-labels-env/` (Python 3.12.16
from `uv` 0.13.13, both kept in that folder, nothing on PATH, nothing in the project's
`.venv`), built by `tools/audio_conditions/install.ps1`. Exact package versions are in
`pilot/versions/`.

| Family | Tool | Labels | Environment | Licence (code / weights) |
|---|---|---|---|---|
| speech, pauses, level | Silero VAD v6 as shipped in faster-whisper 1.2.1, the repo's own rule (`pipeline/scotus_asr/scoring/speech.py`) and 15 dB quiet rule (`tools/find_invented_words.py`) | speech spans; pauses by length; level of every second against the recording | project `.venv` (nothing installed) | MIT / MIT |
| speakers | pyannote.audio 4.2 with `pyannote/speaker-diarization-community-1` | speaker turns, overlapping speech, speaker changes | `diarize` (torch 2.11.0+cu128) | MIT / CC-BY-4.0, **gated**: needs Noah's Hugging Face account to have accepted its terms |
| noise and room | Brouhaha (Lavechin et al. 2023), the MIT checkpoint in its GitHub repo | signal-to-noise ratio (dB), C50 reverberation (dB), a second speech detector | `brouhaha` (torch 2.8.0+cu128, pyannote.audio 3.3) | MIT / MIT |
| quality | DNSMOS (Microsoft, via torchmetrics) and TorchAudio SQUIM objective | estimated MOS (signal, background, overall); STOI, PESQ, SI-SDR estimates | `tagging` (torch 2.8.0+cu128: the planned 2.11 download kept failing on a slow network, and 2.8 was already in the cache) | MIT / CC BY 4.0 (SQUIM); DNSMOS ONNX files carry no licence of their own |
| sound events | PANNs Cnn14 sound-event detection (AudioSet's 527 classes) | music, laughter, applause, cough, telephone and dial tones, static, hum, noise... | `tagging` | MIT / CC BY 4.0 |
| voice and signal | penn (pitch), pyloudnorm's K-weighting filters (EBU short-term loudness, built by hand: pyloudnorm itself only gives integrated loudness), own numpy code (clipping, bandwidth, and a transcript-free syllable rate: our own intensity-peak counter in the spirit of de Jong & Wempe 2009, with our own voicing check, unvalidated, filled pauses counted as syllables) | pitch, loudness, clipped samples, narrowband (telephone) audio, syllables a second | `tagging` | MIT, MIT, this repo |
| language | SpeechBrain `lang-id-voxlingua107-ecapa` | stretches confidently not English | `tagging` | Apache-2.0 / Apache-2.0 |

Left out on purpose: Whisper-based language or voice detection (circular); GPL code
(parselmouth and the Praat syllable-nuclei scripts) and non-commercial weights (SQUIM
subjective, MMS-LID, NISQA, openSMILE), so the code can sit in the public repo; YAMNet
(TensorFlow on Windows runs on the processor only); pyannote's paid precision models; Brouhaha's
gated copy on Hugging Face (the repo's own checkpoint is the same model under MIT).

Known limits, from the tools' own papers and cards: Brouhaha's SNR and C50 were trained on
synthetic mixtures, so on telephone or tape audio they are relative indicators, not calibrated
measurements. DNSMOS was built to rate noise suppressors and scores telephone-band speech low
by design, so a low score is not by itself "noisy". VoxLingua107 "doesn't work well on speech
with a foreign accent" (its card), so only confident non-English is labelled. AudioSet taggers
have no class for "narrowband speech"; bandwidth comes from the signal.

## The shared format

Every family writes two files to `pilot/` (and later to the full run's folder):

- **`spans-<family>.csv`**, one row per labelled stretch: `recording`, `start`, `end` (seconds
  from the start of the recording, not of the excerpt), `family`, `label`, `value`, `unit`,
  `confidence` (0 to 1 where the tool gives one), `uncertain` (True when the label should not
  be trusted without a listen), `reason` (why, in words), `tool`.
- **`frames-<family>.csv`**, one row per second (`recording`, `second`, then that family's
  numeric columns), for analyses that want a value rather than a label.

`pilot/sample.csv` lists the excerpts: recording, data set, part, audio file, length, where
the excerpt starts and ends, its sampling rate and why it was picked.

## The pilot (9 Dec 2026)

16 excerpts of up to 10 minutes (146 minutes in all: CORAAL's PRV and ROC parts are shorter,
so their excerpts are the whole part), four per data set, each starting 30% of the way into
its recording, picked with seed 2026 by `tools/audio_conditions/prepare.py`:

- Supreme Court: one argument from each of the four terms;
- CORAAL: two tape parts (PRV, DCA) and two digital ones (ROC, ATL);
- Earnings-22: the call with the most Korean speech (4463693), and one call each from the
  English, Spanish/Portuguese and African regions;
- EdAcc: two conversations from test, two from dev.

The excerpts' audio is on `D:/scotus-corpus/experiments/audio-conditions/pilot/audio/` (16 kHz,
32 kHz and the file's own rate), not in git. The MP3 decoder reported a damaged frame in two
Earnings-22 calls (4468307 and the African-region call); it skips such frames.

## Pilot results (run 9 Dec 2026, overnight)

Every family ran on all 16 excerpts. The scripts are `tools/audio_conditions/` `prepare.py`
(speech and pauses), `speakers.py`, `noise.py`, `events.py`, `quality.py`, `voice.py` and
`language.py`; `merge.py` counts the labels into `pilot/counts.csv` and cuts the clips. **No
label has been checked by ear yet.** Until Noah has listened, treat every count below as what the
tool says, not what is there.

Two files differ from the shared format: `frames-quality.csv` has one row per 10-second window
(`second` is the window's start), and `frames-events.csv` is wide, one column per sound class
holding that second's highest probability. The speech family writes its gaps with family
`pause`. `voice-timing.csv` and `language-timing.csv` record how long each step took.

### Counts per label per data set

Spans / seconds of audio. The last column counts the spans marked uncertain.

| Family | Label | Supreme Court | CORAAL | Earnings-22 | EdAcc | Uncertain |
|---|---|---|---|---|---|---|
| speech | speech | 673 / 2076 s | 565 / 1034 s | 702 / 1499 s | 872 / 1771 s | 1316 of 2812 |
| pause | brief gap (under 0.5 s) | 422 / 120 s | 164 / 51 s | 254 / 80 s | 294 / 88 s | 5 of 1134 |
| pause | brief gap (not quiet) | 44 / 12 s | 55 / 17 s | 108 / 35 s | 126 / 38 s | 333 of 333 |
| pause | pause (0.5 to 2 s) | 180 / 148 s | 203 / 187 s | 123 / 100 s | 276 / 254 s | 5 of 782 |
| pause | pause (not quiet) | 21 / 16 s | 95 / 88 s | 154 / 148 s | 139 / 133 s | 409 of 409 |
| pause | long pause (2 to 5 s) | 2 / 4 s | 21 / 60 s | 6 / 18 s | 14 / 40 s | 0 of 43 |
| pause | long pause (not quiet) | 1 / 2 s | 16 / 42 s | 39 / 120 s | 18 / 53 s | 74 of 74 |
| pause | long silence (5 s or more) | – | 5 / 36 s | 1 / 6 s | 2 / 11 s | 0 of 8 |
| pause | long silence (not quiet) | 2 / 22 s | 8 / 62 s | 19 / 394 s | 2 / 12 s | 31 of 31 |
| speakers | turn | 912 / 2027 s | 607 / 1253 s | 583 / 2075 s | 1075 / 1864 s | 590 of 3177 |
| speakers | speaker change | 182 | 220 | 80 | 458 | 578 of 940 |
| speakers | overlap (two at once) | 45 / 17 s | 72 / 46 s | 10 / 4 s | 112 / 63 s | 82 of 239 |
| speakers | speakers in excerpt | 7, 6, 5, 8 | 2, 3, 2, 2 | 7, 6, 2, 2 | 2, 2, 2, 2 | 1 of 16 |
| noise | low SNR (under 10 dB) | 8 / 11 s | 44 / 97 s | – | 91 / 316 s | 88 of 143 |
| noise | very low SNR (under 5 dB) | 1 / 1 s | 19 / 32 s | – | 56 / 141 s | 53 of 76 |
| noise | reverberant (C50 under 10 dB) | – | 8 / 51 s | – | – | 3 of 8 |
| quality | poor quality | 7 / 80 s | 23 / 310 s | 42 / 550 s | 26 / 590 s | 92 of 98 |
| events | clicking | – | 1 / 2 s | 1 / 2 s | 25 / 47 s | 23 of 27 |
| events | busy signal; sine wave | – | 6 / 11 s; 6 / 12 s | – | – | 11 of 12 |
| events | whispering | – | 4 / 8 s | – | 2 / 4 s | 5 of 6 |
| events | telephone; DTMF | – | – | 3 / 6 s; – | 1 / 1 s; 1 / 1 s | 5 of 5 |
| events | music | – | 2 / 3 s | – | 1 / 2 s | 3 of 3 |
| events | laughter | – | 1 / 1 s | – | 1 / 1 s | 2 of 2 |
| events | sneeze, cough, throat clearing | – | – | – | 5 / 8 s | 5 of 5 |
| events | inside small room; vehicle | – | 2 / 3 s; 1 / 1 s | 1 / 1 s; – | – | 4 of 4 |
| voice | clipping | 30 / 78 s | – | – | 1 / 1 s | 19 of 31 |
| voice | narrowband (telephone band) | – | – | 11 / 1494 s | – | 4 of 11 |
| voice | fast speech (top 10% of the data set) | 28 / 198 s | 17 / 107 s | 24 / 162 s | 28 / 186 s | 97 of 97 |
| voice | slow speech (bottom 10%) | 28 / 205 s | 16 / 90 s | 24 / 134 s | 28 / 166 s | 96 of 96 |
| language | not English (probability 0.9 or more) | 2 / 9 s | 1 / 3 s | 29 / 217 s | 4 / 15 s | 26 of 36 |
| language | uncertain language | 21 / 110 s | 47 / 345 s | 50 / 446 s | 48 / 235 s | 166 of 166 |

Each excerpt also has one "recording band" span: an MP3 encoder cut at 13.4 to 15.7 kHz on the
Supreme Court, a telephone cliff near 4 kHz on three Earnings-22 calls, no sharp cut on CORAAL
(5.4 kHz on the DCA tape) or EdAcc.

Per-second medians worth knowing (speech seconds):

| | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Brouhaha SNR | 27.2 dB | 25.4 dB | 44.0 dB | 43.0 dB |
| Brouhaha C50 | 49.5 dB | 46.0 dB | 35.9 dB | 52.3 dB |
| SQUIM SI-SDR (10 s windows) | 20.9 dB | 19.2 dB | 11.6 dB | 10.9 dB |
| SQUIM STOI | 0.98 | 0.97 | 0.92 | 0.92 |
| DNSMOS overall | 2.88 | 2.86 | 2.84 | 2.88 |
| Loudness (LUFS) | −22.4 | −36.0 | −29.1 | −23.4 |
| Pitch, Hz (10th to 90th percentile) | 116 (91–157) | 164 (109–222) | 182 (123–231)* | 195 (99–256) |

\* Telephone audio lacks the voice's fundamental, so a pitch tracker can read an octave high.

### What each family's thresholds are, and how far to trust them

- **Speech and pauses** (Silero): the repo's rule (0.5, 250 ms, 100 ms); a gap is "not quiet"
  unless it is 15 dB below the recording's level. Trusted, except on Earnings-22 call 4468307
  (below).
- **Speakers** (pyannote): turns under 0.5 s and overlaps under 0.3 s are uncertain. Overlap is
  always "2", because the model marks at most two speakers at once. EdAcc's many short
  backchannels make most of its speaker changes uncertain. Supreme Court argument 24-781 has a
  speaker with only 5 s of speech (perhaps one speaker split in two).
- **Noise** (Brouhaha): averaged over seconds where Brouhaha's own speech probability is 0.78 or
  more (its pipeline's cut-off). 10 and 5 dB follow the Aurora-2 test's steps, where recognition
  falls steeply below 10 dB. Low-SNR seconds are mostly noisy speech, not silence (Silero hears
  speech in 67% of them). **Brouhaha's own speech detector over-calls speech** (94% of seconds
  against Silero's 72%; kappa 0.13), so it is not used as a speech label. **"Reverberant" on tape
  and telephone audio probably reflects the narrow band, not a room**: all of it is on the DCA
  tape.
- **Quality** (DNSMOS, SQUIM): a 10 s window is "poor quality" when DNSMOS overall is under 2.5
  or SQUIM STOI is under 0.8, and certain only when both agree; they agree only loosely
  (Spearman 0.38). SQUIM separates the data sets; DNSMOS overall hardly does.
- **Sound events** (PANNs): a span starts where a class reaches 0.2 and is uncertain unless some
  second reaches 0.5. The bar is low because this model's scores are squeezed toward zero (pure
  white noise scores 0.19 for "white noise"). Only 6 of 64 spans are confident. **There is no
  hold music** in the four call excerpts, and almost no laughter.
- **Voice**: clipping is a run of 3 or more samples at 0.99 of full scale (uncertain under 5
  runs); narrowband needs 99% of a speech second's energy at or below 4 kHz *and* the energy
  above 4 kHz at least 45 dB down. **The syllable counter is unvalidated** and its rates (about
  3.1 to 3.7 a second) look low, so fast and slow speech are relative to each data set and all
  marked uncertain.
- **Language** (VoxLingua107): raised from 0.7 to 0.9 on the pilot's evidence. At 0.9 the
  Korean call loses nothing (36% of its judged speech is Korean, all at about 1.0) and false
  "not English" falls about fivefold, to 0.2 to 0.9% of judged speech on CORAAL, EdAcc and the
  Supreme Court. It still misfires on accented English: Welsh and Maori on the Supreme Court,
  Shona and Hausa on the African-region call (8.6% of it). "Uncertain language" means the model
  could not place the speech (the DCA tape's median English probability is 0.02), not that
  another language is spoken.

### Problems found

1. **Silero misses most of the speech in Earnings-22 call 4468307.** It hears speech in 90 of
   the excerpt's 600 s; PANNs hears speech in 595 and Brouhaha in 98% of seconds. The audio is
   not quiet and is not damaged (the 16 and 32 kHz files line up). Its pause labels are probably wrong:
   320 of Earnings-22's 394 s of "long silence (not quiet)" are in this one call. Two clips of it
   are first on the listening page. Silero is also the voice detector behind the repo's own
   pause and quiet rules, so if this call is speech, it is worth knowing for those analyses too.
2. **Two CORAAL digital recordings (ROC, ATL) have "busy signal" and "sine wave" tags** in and
   between speech: perhaps a steady tone or whine in the recording.
3. **Install trouble.** A slow, flaky network made the large PyTorch download time out, and the
   installs then fell back to the processor-only PyTorch from PyPI (2.15.0+cpu) while appearing
   to succeed. Each family's helper caught it and reinstalled a CUDA build into its own
   environment only; all three now report `torch.cuda.is_available()` True. `torchmetrics[audio]`
   was dropped for plain torchmetrics, because its `pesq` extra needs a C compiler; DNSMOS
   does not need it.
4. **Two GPU quirks, both handled.** penn's default Viterbi pitch decoder has no RTX 5090 code
   and returns NaN without an error, so `voice.py` uses penn's argmax decoder (which can make
   more octave jumps). PyTorch's TF32 setting made PANNs on the card differ from the processor
   by up to 0.12; `events.py` and `quality.py` turn TF32 off, after which they agree to 0.001.
5. **The PANNs weights came from a Hugging Face copy** because Zenodo sent 3 kB a second; the size
   and md5 match Zenodo's record exactly (`pilot/versions/models.txt`).

### Clips to listen to

`merge.py` cut 89 clips (up to three per label, confident ones and one per data set first, plus
two hand-picked stretches of call 4468307) to
`D:/scotus-corpus/experiments/audio-conditions/pilot/clips/`, listed in `pilot/clips.csv`. The
local page `D:/scotus-corpus/experiments/audio-conditions/pilot/listen.html` plays each with its
label and the tool's reason. Most worth hearing first: call 4468307; the overlaps in CORAAL DCA
and ATL; "busy signal" and "sine wave" on ROC and ATL; "reverberant" on DCA; clipping on the
Supreme Court (arguments 20-7622 and 24-781); "not English" on the African-region call.

### Speed (compute per hour of audio), and the full run

About 630 hours across the four data sets. GPU numbers were measured with 5.2 GB of the card
free while the Qwen judge held the rest.

| Family | Where | Per audio hour | Full run, about |
|---|---|---|---|
| speakers (pyannote) | card, 2.7 GB peak | 159 s | 28 h |
| noise (Brouhaha) | card | 34 s | 6 h (about 1 h with a 3 s window step) |
| events (PANNs) | card | 4–7 s | 1 h |
| quality: SQUIM; DNSMOS | card; processor | 20 s; 27 s | 3.5 h; 5 h |
| voice: pitch; the rest | card; processor | 17–25 s; 13 s | 3–4.5 h; 2.4 h |
| language | processor | 23.5 s | 4 h |
| speech and pauses (Silero) | processor | fast | under 1 h |

About 42 card-hours and 11 processor-hours if nothing else is using the machine. Reading and
resampling the audio is likely to cost more than some of the models.

Changes the full run needs, from the families' reports: an input list instead of the pilot's
`sample.csv`; whole recordings for pyannote (so speaker identities hold across the recording),
10-minute blocks for the voice measures (a 48 kHz Supreme Court argument's spectrum would need
gigabytes); fast/slow percentiles computed after a whole data set is done; speaker changes
flagged only next to a turn under 0.3 s; "reverberant" marked uncertain wherever the voice
family finds narrowband audio; a 0.95 bar for "not English" on Earnings-22's African region;
a few hand counts to check the syllable counter; `HF_HUB_OFFLINE=1`; never two installs at once
(the families share one download cache).

## The full run (started 9 Dec 2026)

Noah: "Start the processor work now" (9 Dec), then, once the Qwen judge had finished, the card
work too. All 730 recordings (626.7 hours: Supreme Court 310, CORAAL 161, Earnings-22 120, EdAcc
36), whole, each family with `--full`. **Outputs are on D:, not in git**:
`D:/scotus-corpus/experiments/audio-conditions/full/` holds `list.csv`, a 16-bit 16 kHz copy of
every recording (`audio/`), one part per recording and family (`parts/<family>/`, written through
a temporary name, so a run can be stopped and restarted), and a log per family. When a family is
done, its `--collect` step joins the parts into `spans-<family>.csv.gz` and
`frames-<family>.csv.gz` beside them, and makes the labels that need a whole data set (fast and
slow speech) or another family (poor quality needs SQUIM; "reverberant" is marked uncertain on
narrowband audio from the voice family).

Card families do not queue on `gpu.lock` in the full run: each waits for 3 GB free before each
recording, and they share the card. Processor and card threads are capped (processor families
4 to 6, card families 2).

How the full run differs from the pilot, so the two are not mixed up:

- **Syllable rate:** without penn running inside voice.py, syllable peaks are called voiced by an
  autocorrelation check (Praat's 0.45 threshold), which accepts more peaks: rates read 6 to 40%
  higher than the pilot's. Fast and slow speech are relative within each data set, so the labels
  are less affected; the rates themselves are not comparable with the pilot's. Pitch itself runs
  separately on the card (`voice.py --full-pitch`) and is joined in at collect.
- **Speakers:** a speaker change is uncertain only next to a turn under 0.3 s (0.5 s in the
  pilot); a speaker needs 10 s of speech in the whole recording (5 s per pilot excerpt); the
  summary row is "speakers in recording".
- **Quality:** "poor quality" uses both tools where SQUIM has run, DNSMOS alone (all uncertain)
  where it has not.

The script changes were checked against the pilot: language and DNSMOS gave identical output;
voice's loudness, clipping, bandwidth and band are identical on the pilot excerpts, and its
10-minute pitch blocks agree with 1-minute ones within 1 Hz. speakers.py, noise.py, events.py and
SQUIM were not re-run on the pilot (the pilot code waits on the card lock the full runs use), but
their pilot code paths were not changed.

## Checked against best practice (9 Dec 2026), and what changed

Noah asked for each tool's use to be checked online against its authors' guidance. Three
research sub-agents read the scripts and the tools' code, papers, model cards and issue trackers.
Every model is called the way its authors' own code calls it; the problems were in how the
output is read, and one of our own measures was wrong. What changed (the full runs that needed
new output were stopped and restarted on 9 Dec, redoing only finished recordings):

- **Clipping was wrong.** Three samples at 0.99 of full scale is shorter than a natural loud peak
  lasts at 44.1 kHz (about 13 samples within 1% of a 150 Hz peak), so loud, normalised recordings
  showed clipping that was not there. Now (voice v2, per channel): flat tops of at least 0.5 ms at
  any level, and an amplitude-histogram test (after Aleinik et al. 2014), with a per-recording
  triage from the per-second peaks. MP3 decoding smooths flat tops, so on MP3s only the histogram
  and the triage can see clipping. The pilot's 30 "clipped" seconds in argument 20-7622 show no
  clipping by either test.
- **Syllable rate:** a local loudness floor (99th percentile over about 60 s of speech, minus
  25 dB) instead of one per hour, which made quiet speakers read slow; fast and slow speech judged
  within each recording (z-score, |z| > 1.28) rather than across a data set, where "fast" partly
  meant telephone audio. The voicing threshold 0.45 is Praat's general default, not de Jong &
  Wempe's (their script uses 0.25 with Praat's path search): ours is a custom measure. To be
  checked against syllables counted from the reference transcripts over timed segments (the
  transcripts test the counter; they make no label).
- **Loudness:** was already EBU short-term loudness. Added a speech-only level per second and each
  recording's median speech level; stereo channels' powers are summed as BS.1770 says (44 of
  730 sources, all Earnings-22, are stereo).
- **Speakers:** pyannote's exclusive diarization (one speaker at each moment, made by its authors
  for joining speakers to speech-to-text word times) is now saved, as "exclusive turn".
- **Noise:** Brouhaha's frame-level output is saved, so SNR and C50 are read only where Silero or
  pyannote also hear speech (Brouhaha's own speech detector over-calls); SNR is capped at 30 dB,
  the top of its training range; "reverberant" is given per recording and per speaker, since C50
  was trained and validated per utterance, not per second.
- **Sound events:** per-class thresholds (the higher of 0.2 and the class's 99.5th percentile in
  the data set) instead of one for all; "music" from AudioSet's top-level "Music" class only, not
  the highest of its 146 music classes.
- **Quality:** windows with under 5 s of speech are left out; a label needs two poor windows in a
  row; "telephone audio scores low by design" was unsourced and now reads "untested on
  narrowband or telephone audio". DNSMOS and SQUIM were trained and tested on simulated audio
  only, and in a 121-recording test they never agreed on a poor window: use their scores as
  continuous measures, not the label.
- **Language:** "not English" now needs English's own probability under 0.05 in two neighbouring
  windows (one window if it is near-certain), with a 0.95 bar on Earnings-22's African region.
  On the pilot this removes every false label (Welsh, Maori, Shona, Hausa, Tagalog) and keeps the
  Korean call.
- **Pitch:** seconds an octave from their speaker's running median are flagged at collect.
- **Narrowband:** the cut comes from each data set's own distribution where it has two clear
  groups (Earnings-22: -43.5 dB on the pilot; -70 dB on the full set, see below); files at 8 kHz
  or less are narrowband throughout.
- **Silero:** the model in faster-whisper 1.2.1 is v6.0; later releases (v6.2, v6.3) claim better
  short-pause and telephone detection. The repo's rule stays (other findings depend on it); a
  comparison with v6.3 is planned. "Brief gap" means 0.1 to 0.5 s, and gaps near 0.1 s are
  under-found.

## Continuous scores and discrete labels

Almost every tool gives continuous numbers that we threshold into labels; the per-second
`frames-<family>` files keep the numbers, the `spans-<family>` files the labels. Use the numbers
in the analysis (they need no hand-set cut) and the labels for finding moments to hear and for
simple counts.

| Family | Continuous (per second, finer where noted) | Discrete (spans) |
|---|---|---|
| speech (Silero) | speech probability mean and max; level vs recording; **every 32 ms** in `parts/speech/<file>.probs.npz` | speech, pauses |
| speakers (pyannote) | speakers active, speech and overlap seconds; **from the scores pass**: speech and overlap probability, expected speaker count, every ~17 ms in `parts/speaker-scores/<file>.npz` | turns, exclusive turns, overlap, changes, speaker count |
| noise (Brouhaha) | speech probability, SNR, C50; every frame in `parts/noise/<file>.frames.npz` | low SNR, reverberant |
| quality | DNSMOS (P.808, SIG, BAK, OVRL); SQUIM (STOI, PESQ, SI-SDR) | poor quality (do not use: the tools never agreed) |
| events (PANNs) | 45 class probabilities | each class over its own threshold |
| pitch, voice | F0, periodicity, voiced seconds; loudness, speech level, peak, clipped share, rolloff, energy above 4 kHz, syllables and rate | clipping, narrowband, fast and slow speech, octave flag |
| language | English probability, top language and its probability | not English |

The two finer-grained passes were added on 9 Dec 2026 without changing any other output.
`prepare.py --full-probs` decodes each recording as `--full` did and checks that the saved
probabilities average to the per-second `speech_prob_mean` (they did on all 730, to within 0.001,
the rounding of the per-second file). `speakers.py --full-scores` is explained in its docstring: pyannote's pipeline turns its
segmentation model's probabilities into a hard choice before anything is kept, so the pass runs
the same model without that step; its check reproduced the pipeline's own speaker count on 100%
of 205,631 frames.

## Running unattended overnight (9 Dec 2026, from 16:50)

Noah left the laptop for the night and asked that the work go on even if it lost the internet.
`tools/audio_conditions/supervise.py` was started outside the Claude session (through Windows'
process service, so it outlives the session). Every two minutes it checks each family's parts,
restarts a worker that has died while work is left (at most three times), and runs each family's
`--collect` once it is finished, voice and noise again after speakers (they use its turns). It
keeps the machine awake while it runs and exits when everything is collected. Workers it starts
have the Hugging Face libraries set to offline. Status: `full/supervise/status.txt`; log:
`full/supervise/supervise.log`; collect logs `full/collect-<step>.log`.

Speakers, noise and language each got a second worker walking the list from the end
(`--full --reverse`), so the two meet in the middle; each worker writes through temporary names
with its own process id, so at worst one recording is done twice. With the card shared, the
second speakers worker runs at about 425 s per audio hour against the first's 110 to 170: about a
third more speakers work an hour, not double.

## Full-run results so far (9 Dec 2026, evening)

Done: speech (730), Silero 32 ms probabilities (730), sound events (730, collected), voice and
pitch (730, collected). Running: pyannote scores, DNSMOS, SQUIM, language, noise, speakers.

- **Sound events** (collect 14:11): 2,255,294 seconds, 9,777 spans, 1,248 confident. Some fit
  what the data sets are (telephone in Earnings-22, 373 spans; laughter in CORAAL, 257). Some
  need hearing before use: 837 s of "vehicle" and 1,287 s of "music" in Supreme Court arguments,
  and 1,054 "sine wave" and 826 "busy signal" spans in CORAAL, probably hum and tones on the
  cassette tapes named after the nearest class PANNs knows.
- **Voice** (collect 16:40): 49,814 spans. Clipping somewhere in 20 CORAAL and 11 Supreme Court
  recordings, clipped stretches in 3 CORAAL recordings, none in Earnings-22 or EdAcc. Speaker
  parts existed for only 93 recordings, so this collect is re-run when speakers finishes.
- **Narrowband in Earnings-22 has no clean split.** Recording medians of energy above 4 kHz
  spread evenly from -100 to -10 dB; the valley finder chose -70 dB (23% of speech seconds
  narrowband), where the pilot's -43.5 dB would give 56%. Use `above4k_db` and each recording's
  measured band (`recording band`) rather than the label.
- **Damaged MP3 frames:** at least 10 Earnings-22 MP3s have damaged frames ("part2_3_length too
  large": 484 messages in the events run, 17 in the speech run). A decoder skips such a frame
  (about 26 ms); where they fall in each file is not recorded.

## The full run, finished (10 Dec 2026, 04:20)

Every family finished all 730 recordings with no failures, and the supervisor ran every collect
step and exited at 04:20 (`full/supervise/supervise.log`; it restarted nothing). Counts of spans
by label and data set:

| Label | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| overlap (pyannote) | 20,062 | 22,827 | 2,471 | 6,352 |
| speaker change | 72,205 | 89,224 | 14,949 | 22,990 |
| low SNR | 4,145 | 21,854 | 1,788 | 2,188 |
| very low SNR | 1,050 | 10,491 | 625 | 1,081 |
| reverberant speaker | 0 | 2,856 | 385 | 103 |
| not English | 4 | 33 | 1,007 | 94 |
| uncertain language | 6,570 | 14,962 | 14,673 | 4,948 |
| poor quality (do not use) | 1,121 | 1,549 | 817 | 244 |

- **Noise:** median SNR over speech seconds is 21.8 dB in CORAAL against 28.8 to 30.0 dB elsewhere;
  Earnings-22 and EdAcc sit at the 30 dB cap, so SNR separates CORAAL from the rest but little
  among the clean sets. Brouhaha's own speech detector against Silero's, second by second:
  kappa 0.03 to 0.15 (it calls 94% of seconds speech, Silero 79%), which is why SNR is read only
  where Silero or pyannote also hear speech.
  *Corrected 11 Dec 2026:* those figures used Silero's per-second values while they were out of
  time (see the corrections at the end). Re-timed and collected again: low SNR spans 3,826 /
  20,790 / 1,700 / 2,118 and very low SNR 959 / 9,727 / 600 / 1,023 (Supreme Court / CORAAL /
  Earnings-22 / EdAcc); median SNR 21.8 dB in CORAAL against 28.9 to 30.0 dB elsewhere; Brouhaha
  against Silero kappa 0.27 to 0.49 by data set (0.39 over all). The other rows of the table did
  not change.
- **"Uncertain language" (41,153 spans)** has not been looked at yet; do not use it before it is.
- **A bug fixed on 10 Dec:** noise's collect looked for the voice family's version-1 part files,
  found 174, and so marked no reverberant span as lying on narrowband audio. It now reads the
  collected `spans-voice.csv.gz` (where the full run decides "narrowband"); re-run, it marks 236
  (232 in Earnings-22). Counts are unchanged; only that uncertainty flag moved.

## The master tables (10 Dec 2026)

Noah: "Make the master tables now." `tools/audio_conditions/master_tables.py` (its docstring gives
every column) joins the audio labels to the engines' errors. The errors come from the same
word-by-word line-up as every other finding (`tools/lineup.py`, the `standard` rule with the
harmonise fixes), so a word counted wrong here is counted wrong everywhere. On D:, not in git:

| File | Rows | What one row is |
|---|---|---|
| `full/master/words.parquet` (259 MB) | 25,764,314 | one engine's token: correct, substituted, deleted or inserted, with its time, how the time was found, and the reference's speaker |
| `full/master/seconds.parquet` (114 MB; also `seconds.csv.gz`, 210 MB) | 2,255,319 | one second of one recording: each engine's C/S/D/I counts, reference tokens, 91 audio values and 92 label columns (217 columns) |

Made in two environments: the words step in the project `.venv` (it needs the line-up), the join
in a new `D:/audio-labels-env/venvs/tables` (pandas 3.1.2, pyarrow 26.0.1; `pilot/versions/tables.txt`),
since the project `.venv` has no pyarrow and the audio task keeps installs out of it.

**Checks.** For every recording and engine, the rows' counts of C, S, D and I equal the alignment's
own totals (730 of 730 pass). 0.005% of engine tokens fall after the last whole second of their
recording and are not in the second table. Error rates from the word table, (S+D+I)/(C+S+D):

| Engine | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Qwen3 | 4.12 | 12.75 | 10.78 | 10.85 |
| Nemotron | 4.87 | 12.16 | 10.48 | 12.73 |
| Parakeet | 5.47 | 13.05 | 11.42 | 12.58 |
| Whisper | 5.52 | 16.33 | 12.23 | 13.24 |
| Canary | | | | 15.32 |
| Granite | | | | 17.27 |

Nemotron's 4.87% on the Supreme Court is the post-repair figure in `findings/nemotron/README.md`.

**Times.** Correct, substituted and inserted tokens carry the engine's own word time (Qwen3, Canary
and Nemotron's from a forced aligner). Of 1,114,417 deleted tokens, 451,129 (40%) take the time of
the same reference word in an engine that got it right; 663,288 (60%) are spread over the gap
between the deleting engine's neighbouring words, so in a long skip they are placed evenly, not
exactly.

## First look: error rates with and without each condition (`first-look.csv`)

Figures here are the corrected run's (11 Dec 2026); see the corrections section for what moved.

`master_tables.py --first-look` writes the error rate in seconds where a condition covers at least
half the second against all other seconds, per data set and engine, and pooled over the four
engines every data set has (242 rows). **Descriptive only: no test has been run.** Seconds of one
recording are not independent, so any test needs recordings as clusters (a mixed model or a
recording-level bootstrap). Pooled over the four engines:

| Condition | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| overlap | 38.3 vs 4.5 (8.5x) | 38.7 vs 13.0 (3.0x) | 33.7 vs 11.2 (3.0x) | 38.9 vs 11.5 (3.4x) |
| speaker change in the second | 20.2 vs 4.1 (4.9x) | 26.1 vs 12.1 (2.2x) | 18.2 vs 11.1 (1.6x) | 25.1 vs 10.6 (2.4x) |
| low or very low SNR | 29.7 vs 4.8 (6.2x) | 21.7 vs 12.7 (1.7x) | 25.6 vs 11.1 (2.3x) | 30.5 vs 11.5 (2.7x) |
| laughter | 17.4 vs 5.0 | 40.1 vs 13.6 | (12 s) | 36.0 vs 12.3 |
| not English | (32 s) | (172 s) | 32.1 vs 10.9 (3.0x) | 12.8 vs 12.4 |
| music | 7.1 vs 5.0 | 25.0 vs 13.5 | 20.9 vs 11.2 | 13.1 vs 12.4 |
| narrowband | 3.4 vs 5.0 | | 13.7 vs 10.4 (1.3x) | 16.2 vs 12.3 |
| fast speech | 5.8 vs 4.9 | 11.8 vs 13.7 | 11.1 vs 11.2 | 12.9 vs 12.3 |

What can be said now: overlap goes with about three times the error rate in every data set and
eight times on the Supreme Court; speaker changes and a poor signal-to-noise margin follow; fast
speech, by our (unvalidated) syllable counter, hardly matters. What cannot be said yet:
- **Some of the overlap "errors" may be the reference's.** Transcribers write crosstalk partly or
  not at all, while an engine may write the other voice; an error there can be a gap in the record.
  The second table cannot tell these apart; the word table and listening can.
- **The conditions overlap one another** (overlap, speaker changes and laughter come together); a
  model with all of them at once, clustered by recording, is the next step.
- **Labels carry their tools' own errors**, and deleted words are placed in time from neighbours in
  60% of cases.

## All the conditions in one model, clustered by recording (10 Dec 2026, `adjusted.csv`)

Figures here are the corrected run's (11 Dec 2026); see the corrections section for what moved.

Noah: "Do a clustered test of all the conditions together ... 'controlling for everything else,
overlap gives an error rate of ...'". `tools/audio_conditions/condition_model.py` (its docstring
has the whole method; tables environment, with statsmodels 0.15.0 added).

**How it is set up.** A Poisson regression of errors per reference token (the word error rate),
with every condition in the model at once, plus the engine and the speaker's group. Each
condition's number is then its effect with the others held fixed, as a rate ratio (2.0 = twice the
error rate). Seconds of one recording are not independent, so the standard errors are clustered
by recording. The "adjusted error rate" is the model's prediction for the same seconds with the
condition switched on everywhere, and again with it off; its interval comes from resampling whole
recordings 300 times. Four engines (Whisper, Qwen3, Parakeet, Nemotron) unless said.

**Overlap and speaker change are one four-way term.** They do not multiply: on the Supreme Court a
second with overlap alone has 39% errors and one with overlap and a change 38%. A first version
with two separate yes/no terms assumed they multiply and put overlap at only 3.1x.

Adjusted error rate with the condition, against the comparison; rate ratio (95% interval):

| | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| comparison: one speaker, no change | 3.9% | 12.1% | 11.1% | 10.4% |
| overlap only | 31.9%, 8.1x (7.8-8.4) | 31.8%, 2.6x (2.5-2.8) | too few | 31.1%, 3.0x (2.7-3.3) |
| overlap and speaker change | 31.1%, 7.9x (7.6-8.1) | 32.2%, 2.7x (2.5-2.8) | too few | 33.1%, 3.2x (3.0-3.4) |
| speaker change only | 15.7%, 4.0x (3.9-4.1) | 20.9%, 1.7x (1.7-1.8) | 17.1%, 1.5x (1.4-1.7) | 21.5%, 2.1x (1.9-2.2) |
| low or very low SNR (vs not) | 8.0% vs 4.9%, 1.62x (1.57-1.68) | 16.4% vs 13.1%, 1.25x (1.19-1.31) | 22.4% vs 11.1%, 2.0x (1.6-2.6) | 18.8% vs 11.9%, 1.58x (1.47-1.71) |
| poor quality | 1.20x (1.12-1.30) | 1.02x (0.96-1.09) | 1.51x (1.16-1.98) | 1.22x (1.08-1.37) |
| music | 1.22x (1.04-1.43) | 1.52x (1.31-1.76) | too few | too few |
| not English | too few | too few | 3.6x (1.7-7.6) | 1.03x (0.88-1.21) |
| fast speech | 1.09x (1.07-1.12) | 0.85x (0.82-0.88) | 0.97x (0.92-1.03) | 0.99x (0.93-1.04) |
| slow speech | 0.87x (0.83-0.90) | 0.90x (0.87-0.93) | 0.97x (0.92-1.02) | 0.89x (0.83-0.95) |
| narrowband | 0.87x (0.79-0.95), 12 recordings | too few | 1.41x (1.16-1.72) | 1.47x (0.90-2.38) |

Raw against adjusted, to show what controlling did: Supreme Court low SNR is 6.2x raw and 1.62x
adjusted (noisy seconds are mostly overlap and turn changes); overlap is 9.6x to 10.0x raw and
about 8x adjusted. All four data sets in one model with a term per data set: overlap 4.3x to
4.5x, speaker change only 2.5x, low SNR 1.41x, music 1.42x, fast speech 0.98x.

**The stricter check.** A second model adds one term per recording, so a second is compared only
with other seconds of the same recording; nothing fixed about a recording can then explain a
result. Overlap, speaker change, low SNR and speech rate barely move (Supreme Court overlap only
7.9x, CORAAL 2.5x, EdAcc 3.1x). Narrowband does move: 1.41x between Earnings-22 recordings, 1.00x
within them, so that one is about which calls are narrowband, not about the narrowband seconds.

**Who is speaking**, other things in the model held fixed:

| Data set | Group | Adjusted error rate | Against | Rate ratio (95%) |
|---|---|---|---|---|
| Earnings-22, the call's language region | Asian (28 calls) | 16.3% | English 7.9% (26 calls) | 2.07 (1.57-2.74) |
| | Other Romance (13) | 12.7% | | 1.62 (1.31-1.99) |
| | Spanish/Portuguese (31) | 12.3% | | 1.57 (1.25-1.95) |
| | Slavic (10) | 10.3% | | 1.31 (1.00-1.70) |
| | African (5) | 9.6% | | 1.22 (0.92-1.63) |
| | Germanic (12) | 7.6% | | 0.96 (0.77-1.20) |
| EdAcc, the speaker's first language | another language (57 recordings) | 12.1% | English only 11.5% | 1.05 (0.87-1.27) |
| | English and another (26) | 13.5% | | 1.17 (0.97-1.41) |
| EdAcc | men | 13.3% | women 11.2% | 1.19 (1.07-1.32) |
| CORAAL | interviewee men | 13.6% | interviewee women 10.5% | 1.30 (1.16-1.46) |
| | interviewers | 17.9% | | 1.71 (1.55-1.88) |
| Supreme Court | justices | 5.7% | advocates 4.5% | 1.26 (1.23-1.30) |

Reading these: Earnings-22's region is the company's, per call, not a label on each speaker.
EdAcc's "English only" speakers are themselves varied (Scottish, Irish, American, Jamaican, Indian
English), so "no detectable difference by first language" is not "accent does not matter"; and
within a recording the two men/women and first-language contrasts fade (1.06 and 0.99), as they
must when both speakers share a call. CORAAL's speakers are all speakers of African American
English, so it has no accent comparison inside it; its interviewers are often further from the
microphone. By engine (`adjusted.csv`, model "engine"): Whisper is the least hurt by overlap
(Supreme Court 6.5x, against 8.1x to 9.3x for the others) and by region (Asian 1.6x, against 2.0x
to 2.6x), though it starts from the highest error rate.

**What this cannot say.** It is observational: an unmeasured thing that travels with a condition
is still inside its ratio. The labels are thresholds on tool scores, and mislabelled seconds pull
ratios towards 1. "With the condition everywhere" is a model's prediction, not something observed.
An error is a difference from the reference, which is the next section's question.

## Overlap errors: whose are they? (`overlap-error-types.csv`, `overlap-sample.csv`)

`tools/audio_conditions/overlap_listening.py`. If references left crosstalk out and the engines
wrote it, the extra errors in overlap would be insertions. They are mostly deletions:

| Per 100 reference tokens, four engines | substituted | deleted | inserted | all |
|---|---|---|---|---|
| Supreme Court, one speaker | 1.1 | 2.1 | 0.7 | 3.9 |
| Supreme Court, overlap | 7.1 | 28.1 | 3.1 | 38.3 |
| CORAAL, one speaker | 4.4 | 6.1 | 1.4 | 11.8 |
| CORAAL, overlap | 9.5 | 25.2 | 4.0 | 38.7 |
| EdAcc, one speaker | 4.1 | 4.1 | 2.1 | 10.2 |
| EdAcc, overlap | 9.5 | 23.5 | 6.0 | 38.9 |
| Earnings-22, one speaker | 4.6 | 3.2 | 3.3 | 11.1 |
| Earnings-22, overlap (5,944 tokens) | 9.8 | 15.1 | 8.9 | 33.7 |

So in overlap the engines mostly write fewer words than the reference has. In overlap only 2% to 3% of
inserted words are inserted by three or four engines at once (10% on Earnings-22; with one speaker
12% to 19%), which is against "the reference left out words everyone heard". What the counts cannot
say is whether the deleted words can be heard; that needs ears.

**The listening sample (waiting for Noah).** 60 errors, 15 per data set, drawn at random (seed
20261210), one per recording, from the four engines' errors in overlap seconds: 32 deletions, 19
substitutions, 9 insertions. `--sample` cut a 9-second clip for each and wrote a local page,
`D:/scotus-corpus/experiments/audio-conditions/full/overlap-listening/listen.html` (not published;
audio stays on D:), with the reference and each engine's words and four answers: the engine is
wrong, the reference is wrong, both are fair, cannot tell; and a box for "no overlap here". The
page's button downloads the answers; `--score FILE` counts them (totals only). 60 gives a rough
share (a true 20% would come out between about 11% and 32%), not a fine one.

## Nine follow-up analyses (10 Dec 2026)

Figures here are the corrected run's (11 Dec 2026); see the corrections section for what moved.

Noah, after the model: "do each of those analyses you mentioned."
Nine descriptions made after the model's results were seen, none pre-registered **[Post hoc]**.
Script: `tools/audio_conditions/condition_followups.py` (one step per analysis). Four engines
pooled unless said. "Clean" seconds have one speaker, no speaker change, and none of: low SNR, poor
quality, music, laughter, another language, a reverberant speaker.

**1. Do the serious errors happen in bad audio? Mostly not** (`serious-by-audio.csv`). Each of the
3,008 error sentences Sonnet rated for severity was matched to the audio of its seconds:

| Audio of the sentence | Sentences rated | Share of all error sentences | Share of serious (3 or 4) errors | Serious, of error sentences (95%) |
|---|---|---|---|---|
| clean | 1,506 | 55% | 55% | 2.0% (1.3-2.7) |
| speaker change | 940 | 29% | 21% | 1.5% (0.7-2.4) |
| overlap | 335 | 8% | 9% | 2.0% (0.8-4.0) |
| other flagged | 227 | 8% | 16% | 3.8% (0.9-8.4) |

Bad audio brings more errors, but an error there is no more likely to be serious, and over half the
serious errors sit in clean audio. Only 175 sentences were rated serious, so the per-data-set rows
in the file are thin. Measure 1 (changed sentences per 100, no judge) does rise with the audio,
because there are more errors to change a sentence: Supreme Court 2.9 clean, 6.8 at a speaker
change, 24.1 in overlap; CORAAL 10.8 / 19.9 / 37.8.

**2. Error rate on clean audio, and how much of each data set it is** (`clean-audio.csv`):

| | Share of words in clean seconds | Qwen3 | Nemotron | Parakeet | Whisper |
|---|---|---|---|---|---|
| Supreme Court | 91% | 3.05 (all audio 4.12) | 3.73 (4.87) | 4.14 (5.47) | 4.43 (5.52) |
| CORAAL | 74% | 10.58 (12.74) | 9.74 (12.15) | 10.78 (13.05) | 13.69 (16.32) |
| Earnings-22 | 89% | 9.37 (10.77) | 9.62 (10.48) | 10.21 (11.42) | 11.21 (12.23) |
| EdAcc | 79% | 8.72 (10.85) | 9.71 (12.73) | 10.18 (12.58) | 10.47 (13.24) |

Clean audio is easier but not solved: the best engine still gets about 3 words in 100 wrong on
clean Supreme Court speech, and about 9 to 10 on the other three.

**3. Where the errors are** (`error-shares.csv`). Share of words against share of errors:

| | clean | speaker change | overlap | other flagged |
|---|---|---|---|---|
| Supreme Court | 90.7% of words, 69.7% of errors | 4.6%, 15.4% | 1.4%, 10.9% | 3.3%, 4.1% |
| CORAAL | 74.4%, 61.4% | 9.3%, 16.7% | 2.2%, 6.2% | 14.1%, 15.8% |
| Earnings-22 | 88.8%, 79.9% | 1.9%, 2.9% | 0.2%, 0.5% | 9.2%, 16.8% |
| EdAcc | 79.4%, 62.9% | 9.9%, 18.0% | 3.2%, 10.0% | 7.5%, 9.2% |

Most errors are in clean audio, because most audio is clean. If overlap and speaker-change seconds
had the clean rate, Supreme Court errors would fall by about 22% (9.8 + 11.9 points), EdAcc by 18%,
CORAAL by 13%, Earnings-22 by 1.5%.

**4. Do engines add words where nobody speaks? Less than where someone does** (`insertions-by-speech.csv`;
corrected 11 Dec 2026, see the corrections below). Inserted tokens per minute are lower in seconds
with no speech (Silero under 0.1) than in seconds with speech for three engines on the Supreme Court
(Whisper 0.42 against 0.81, Qwen3 0.21 against 1.34, Nemotron 1.14 against 1.94) and about level for
Parakeet (1.60 against 1.71); 92% to 95% of Supreme Court insertions fall in speech seconds. Until 11 Dec
this paragraph said "about the same" (Whisper 0.81 against 0.81, Qwen3 0.99 against 1.31): the
seconds it called "no speech" were mostly mislabelled speech. Long silences (5 s or more) hold under 2% of insertions
everywhere. Parakeet is the exception worth a look: in long silences it has 9 to 16 bursts an hour
of three or more inserted words with no reference word, against 0 to 8 for the others (the silences
total only a few hours). Caveat: Qwen3's and Nemotron's word times come from a forced aligner, so
where their insertions fall is less sure.

**5. Error rate against the continuous scores** (`dose-response.csv`). It rises step by step, so
the results do not hang on where a threshold was put:

| pyannote overlap probability | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 0.01 | 3.3% | 9.2% | 10.2% | 8.5% |
| 0.03 to 0.1 | 14.9% | 18.3% | 15.7% | 17.3% |
| 0.2 to 0.3 | 26.5% | 27.5% | 18.6% | 27.3% |
| 0.5 to 0.7 | 36.7% | 37.2% | 37.9% | 38.0% |
| 0.9 to 1 | 43.5% | 51.0% | too few | too few |

| SNR, seconds with no overlap or speaker change | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| 0 to 5 dB | 21.9% | 19.0% | 28.9% | 24.9% |
| 10 to 15 dB | 13.5% | 13.7% | 17.2% | 18.1% |
| 20 to 25 dB | 4.8% | 10.5% | 11.9% | 12.8% |
| 30 dB (the cap) | 2.8% | 7.4% | 10.3% | 8.2% |

Even a 1 to 3% overlap probability, far under the label's threshold, goes with nearly three times
the Supreme Court's base rate, so the yes/no label understates how much speech is touched.

**6. Is one engine hurt more than another?** (`engine-robustness.csv`; the model with
engine-by-condition terms, Whisper the comparison, clustered by recording.) In overlap on the
Supreme Court, Qwen3 and Parakeet lose 1.49 times as much as Whisper (1.44-1.55 and 1.45-1.54) and
Nemotron 1.28 times (1.23-1.34); at a speaker change all three lose about 1.28 times as much. On
CORAAL overlap Nemotron loses 1.50 times as much as Whisper (1.44-1.55), Parakeet 1.24, Qwen3 1.14;
on EdAcc only Nemotron differs (1.32, 1.22-1.42). Low SNR hurts the engines about equally (all
within 1.0 to 1.2). Whisper degrades least but starts from the highest error rate.

**7. How much does the error rate vary by person?** (`speakers.csv`.) Observed errors over the
errors the model expects from the audio conditions and the engine alone; 1.0 is "as expected".

| Speakers with 3,000+ words | Number | 10th percentile | Median | 90th percentile |
|---|---|---|---|---|
| Supreme Court advocates | 200 | 0.60 | 0.88 | 1.30 |
| Supreme Court justices | 13 | 0.88 | 1.08 | 1.50 |
| CORAAL interviewees | 178 | 0.45 | 0.88 | 1.44 |
| EdAcc speakers | 33 | 0.65 | 0.94 | 1.25 |
| Earnings-22 speakers | 38 | 0.46 | 0.66 | 1.05 |

The person matters about as much as a speaker change does: a factor of two to three between the
10th and 90th percentile. Justices, lowest to highest (ratio, 95% interval over recordings):
Jackson 0.80 (0.76-0.85), Kagan 0.87 (0.84-0.90), Barrett 0.93 (0.87-0.99), Sotomayor 0.98
(0.95-1.01), Alito 1.04 (1.01-1.08), Kavanaugh 1.05 (0.98-1.12), Thomas 1.08 (1.02-1.15), Breyer
1.16 (1.13-1.20), Roberts 1.31 (1.27-1.37), Gorsuch 1.32 (1.28-1.36), Scalia 1.43 (1.36-1.51),
Kennedy 1.52 (1.46-1.58), Ginsburg 1.60 (1.53-1.67). These are not a ranking of how clearly anyone
speaks: Scalia, Kennedy and Ginsburg appear only in the older terms' recordings; the Chief Justice
speaks mostly short procedural turns; and names, case citations and cut-off sentences count as
errors like any other. Why any one speaker is high is **[Untested]**.

**8. EdAcc by first-language group** (`accent-edacc.csv`; in the model in place of
English-or-not; against the 20 English-only speakers at 11.6%):

| Group (speakers) | Adjusted error rate | Rate ratio (95%) |
|---|---|---|
| East and Southeast Asian (24) | 16.5% | 1.42 (1.13-1.77) |
| African (12) | 13.6% | 1.17 (0.97-1.41) |
| Romance (27) | 11.8% | 1.02 (0.84-1.23) |
| South Asian (13) | 11.2% | 0.96 (0.74-1.24) |
| Slavic and Baltic (15) | 10.8% | 0.93 (0.77-1.14) |
| Arabic and Hebrew (3) | 8.9% | 0.77 (0.62-0.95) |

The English-or-not split hid a difference: speakers whose first language is East or Southeast Asian
have about 1.4 times the error rate, which matches Earnings-22's Asian-region calls (2.1 times).
The other groups are not distinguishable from English-only speakers. The groups are small (3
speakers in the last row), the grouping is ours from each speaker's own survey answer, and
Caribbean and other-European speakers were too few to estimate.

**9. Checks of the labels that need no listening** (`label-checks.csv`).
- *Syllable counter.* Against the reference's own syllables per second (a rough vowel-group count
  of the reference words, 5-second windows, clean seconds), the counter's rate correlates only
  moderately: Spearman 0.50 Supreme Court, 0.46 EdAcc, 0.38 CORAAL and Earnings-22. Its labels do
  point the right way: Supreme Court seconds labelled fast have 5.0 reference syllables a second,
  slow 3.4, neither 4.3 (CORAAL 4.4 / 3.2 / 3.7). So "fast speech does not raise errors" rests on a
  weak measure of speed and should be said with that caveat.
- *"Uncertain language".* It covers 3% of Supreme Court audio but 15% of CORAAL, 32% of EdAcc and
  34% of Earnings-22, and its commonest top guess is Welsh (4,714 of 6,570 Supreme Court spans),
  with Latin and Maori. It is the language model failing on accented or unusual English, not a
  finding about language. It is not noise either: in clean seconds the error rate is higher where
  it fires (Supreme Court 5.3% against 3.8%; CORAAL 13.2 against 10.7; Earnings-22 10.9 against 9.6;
  EdAcc 10.0 against 9.7), so it may be picking up speech the engines also find harder.
- *"Music" and "vehicle" in Supreme Court audio.* Music: 778 spans, 1,287 s, in 231 of 258
  recordings, 119 confident, median 2 s, spread evenly (13% in the ten recordings with most).
  Vehicle: 522 spans, 837 s, 159 recordings, only 2 confident. Short, scattered and mostly
  low-confidence: these look like false alarms of the sound-event model, not events. Unheard.

**A second listening page (waiting for Noah).** The same step cut 50 clips of labels nobody has
heard (10 Supreme Court "music", 10 "vehicle", 10 "not English", 10 "uncertain language", 5 fast and
5 slow speech; `label-sample.csv`) to
`D:/scotus-corpus/experiments/audio-conditions/full/label-listening/listen.html`.

## The notebook, and the listening sample's first answers (10 Dec 2026)

Figures here are the corrected run's (11 Dec 2026); see the corrections section for what moved.

`notebooks/audio-conditions.ipynb` is the stand-alone write-up. It reads only this folder, so it runs on
either laptop. `model-cells.csv.gz` (95,945 rows, 0.6 MB; `condition_model.py --save-cells`) is the
model's input added up to recording x engine x conditions x speaker group; the notebook refits the
Poisson model from it and asserts its 60 rate ratios match `adjusted.csv` (largest difference 0.0005).

**Listening (`overlap-listening-totals.csv`).** Noah judged 17 of the 60 clips: the reference's word
was said (engine wrong) 6; the engine was right (reference wrong) 3; both said by different voices 2;
something else 1; cannot tell 5. He found it hard, and stopped there. An earlier version of the page
showed each line in clock order, which scrambled the reference in 18 of the 60 clips (a dropped word
has only an estimated time); it now shows transcript order. Answers given before that fix may be among
the 17. Reading: of 12 clips he could judge, the engine was clearly wrong in half, so the overlap
figures measure how often engine and reference disagree, not how often the engine is wrong.

## Hypothesis 15: the same findings on two held-out terms (10 Dec 2026, `heldout/`)

Figures here are the corrected run's (11 Dec 2026); see the corrections section for what moved.

The Supreme Court results above were tested on October Terms 2016 and 2018 (135 arguments, never
labelled before), with the predictions and the rule committed first. All twelve are confirmed. The
overlap ratios are a little smaller there (about 7.2x against 8.1x); noise adjusted for the rest is
1.64x there against 1.62x. Table, cautions and files: `heldout/README.md`.

## Corrections after a code review (11 Dec 2026)

Noah ran a review of the unpushed work and
said "Do all" to its fifteen findings. Three reach these results.

- **Silero's per-second values were out of time.** `prepare.py` cut Silero's probabilities into
  seconds 31 at a time, but there are 31.25 a second, so `speech_prob_mean` and `speech_prob_max`
  described audio 0.8% earlier than their second: 24 seconds early by second 3,000. The speech
  spans' own times were always right, so the families that ran on the card were not affected.
  `prepare.py --fix-frames` rebuilt the per-second files from the saved 32 ms values (worked out
  again from the audio for the held-out terms), keeping the old files as `*.v1.csv`. The side of
  0.5 changed in 13.7% of Supreme Court seconds, 37.8% of CORAAL's, 31.3% of Earnings-22's, 31.0%
  of EdAcc's and 12.7% of the held-out terms'. Then `noise.py`, `events.py` and `quality.py
  --collect`, `master_tables.py --join`, `condition_model.py`, `condition_followups.py` and
  `heldout_test.py` were run again for both sets. A check that the repair is right: Brouhaha's and
  Silero's speech detectors now agree second by second at kappa 0.39, where it was 0.13.
- **What moved.** Low-SNR seconds: 74,029, was 79,661. Low or very low SNR with the other
  conditions held equal, Supreme Court: 1.62x (1.57 to 1.68), was 1.65x (1.60 to 1.71); EdAcc 1.58x,
  was 1.63x; CORAAL 1.25x, was 1.27x; Earnings-22 2.02x, unchanged. Raw over adjusted on the Supreme
  Court: 3.81, was 3.74. Overlap only 8.09x (7.80 to 8.38), was 8.03x; overlap and a speaker change
  7.89x, was 7.85x; speaker change only 3.98x, was 3.97x. Words and errors in overlap or speaker
  changes, fast and slow speech, justices and poor quality: unchanged to the figures quoted.
  Clean-audio error rates moved by at most 0.04 points (CORAAL and EdAcc). Sound-event labels: none changed. The one conclusion that changes is the
  insertions paragraph (follow-up 4).
- **More words now have no SNR.** The SNR of a second is taken only over frames where Brouhaha
  and one other detector (Silero or pyannote) both hear speech. Words in seconds with no such frame:
  Supreme Court 2.8% (was 0.6%), CORAAL 11.1% (7.5%), Earnings-22 5.2% (2.5%), EdAcc 8.3% (3.7%).
  This is the repair working: the mistimed Silero values were close to a random flag and filled the
  gaps between the detectors. pyannote's values are the same in both runs (checked).
- **Held-out test (hypothesis 15): all twelve still confirmed.** Overlap only 7.22x (6.88 to 7.59),
  was 7.20x; overlap and a speaker change 7.14x, was 7.13x; speaker change only 3.76x, unchanged;
  low SNR adjusted 1.64x (1.57 to 1.72), was 1.65x, against the refit original 1.62x; raw over
  adjusted 3.94, was 3.90. The test was run again after its results were first seen, because its
  inputs were corrected; the first run's files are in git at commit 0727b22.
- **"Poor quality" labels** now read the collected voice and language spans, not stale part
  files, and use the same 4,500 Hz narrowband cut as `voice.py` and `noise.py`: the same 3,731
  spans, 117 marked certain (was 139). The model uses the label whether certain or not, so its
  1.20x did not move. The label is still marked "do not use".
- **"Deleted by all four engines"** in `overlap-error-types.csv` was counted inside each kind of
  second and understated. Counted per word: 16.5% in Supreme Court overlap (was 10.4%), 12.1% with
  one speaker (was 10.3%). On CORAAL and EdAcc overlap is still at or below one speaker.
- **Pauses:** the first and last pause of a recording are no longer marked "cut by the excerpt's
  edge" in the full run.
- Since this note was written, the sections from "First look" to "Hypothesis 15" have been brought
  up to the corrected run (each says so at its top). The pilot and full-run sections above them keep
  the first run's figures as history, with the corrected ones noted beside them.
  The CSV files are the corrected ones. The old collected files are in `before-fix-11dec/` in each
  run's folder on `D:`.
