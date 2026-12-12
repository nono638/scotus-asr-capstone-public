# What makes speech-to-text hard to measure: lessons from this project

Written 13 November 2026, for readers new to the project. It explains why our results changed
several times during the semester, which changes were our mistakes, and how we check the
results now. The detailed record is in `findings/audit/README.md`, `WHERE-I-LEFT-OFF.md` and, for
November and earlier, `WHERE-I-LEFT-OFF-archive.md`.

## The short version

Most of the effort in comparing speech-to-text engines goes into the code around them, not
the engines. A long recording has to be cut into pieces, sent to each engine, joined back
together, timed and compared with a human transcript (the "reference"). Each of those steps
can quietly lose or add words, and an error made there looks exactly like the engine's own
mistake. Several of ours did, and we found them only by checking the results in ways that do
not rely on our own code.

## How a recording becomes a result

1. **Cut.** Engines cannot take an hour of audio at once, so we cut it into pieces (40
   seconds to 55 minutes, depending on the engine), usually overlapping a little.
2. **Decode.** Each engine turns each piece into text.
3. **Join.** The pieces' text is joined back into one transcript, with the overlap removed.
4. **Time.** Each word gets a start and end time, so we can play the audio for it.
5. **Score.** The transcript is compared with the reference, word by word. The share of words
   wrong is the word error rate.
6. **Search and judge.** Our scripts look for serious errors, such as a "not" lost or a number
   changed, and an AI model (Claude Sonnet) reads each one and says how much it changes the
   meaning.
7. **Count and publish.** The cases are counted by engine and shown on the website.

Steps 1, 3, 4, 5 and 7 are our code. A mistake at any of them is charged to the engine.

## What went wrong, step by step

**Cutting: Parakeet got stuck, and our pieces kept it stuck (found 23 October).** Parakeet's
decoder sometimes stops writing after a full stop and stays silent until the next piece
begins, for up to two and a half minutes. Our pieces were five minutes long, so the stall
could last that long. Decoding those silent stretches again on their own brought back
111,000 words; Parakeet's Supreme Court error rate fell from 7.24% to 6.18%. The engine
causes the stall, but how much it costs depends on how we cut the audio.

**Cutting: Nemotron's piece length changes what it leaves out.** Nemotron was run on
55-minute pieces. Of the 319 stretches it left out, 180 were written when the same audio was
decoded as a 280-second piece. So "Nemotron skipped this" often means "Nemotron skipped this
at that length".

**Joining: Canary and Granite lost words at the joins (fixed 13 November).** Our code chose
which overlapping words to keep by their start times, and could drop a word from both sides.
We now join by matching the overlapping words themselves, as NVIDIA's own toolkit does. On
EdAcc this lowered Canary's error rate from 15.68% to 15.46%; Granite's gain was similar on the
recordings without other problems. Their Supreme Court runs still use the old join.

**Timing: word times were wrong in places (fixed 12 November).** Nemotron's own times drift
over long pieces, and the tool that times Qwen3, Canary and Granite fails late in a piece.
This did not change any error rate, but it changed which errors our searches found and which
stretch of audio a website card played.

**Scoring: our handling of the reference dropped real words (fixed 11 November).** The CORAAL
interview references mark some lines, such as an interviewer's "yeah", to be set aside from
scoring. Our code also threw away the speaker's real words that overlapped those lines and
then counted them as missed. Every engine's CORAAL error rate was 0.6 to 0.9 points too high.

**Scoring: a choice, not a bug.** On 13 November we decided to treat "hm", "hmm", "mm" and
similar as fillers and ignore them, as the standard OpenAI scoring rule already does for "um"
and "uh". This is our choice, and it is stated as one. It hides one real habit: Nemotron often
writes "hm" where nobody spoke.

**Counting: the midterm's chart was wrong (fixed 12 November).** It said the most accurate
engine, Qwen3, reversed the meaning most often: 146 times, against Parakeet 121 and Whisper 80.
The transcripts and the AI judge's answers were fine; the counting was not. Where every engine
wrote the same wrong thing, the search files the spot under one engine (Qwen3) so the website
shows it once, and the chart counted those as Qwen3's own: 54 of its 146. Cases dropped by
later repairs were also counted. The corrected counts are Parakeet 124, Qwen3 93, Nemotron 89,
Whisper 81, and only Parakeet's lead is larger than chance would produce. The chart had no
test of chance at all, which is how the claim got through.

## Lessons

- **An engine's error and a pipeline error look the same in the output.** Every missing word
  needs the question: did the engine miss it, or did our code lose it?
- **Long audio is where the trouble is.** Short clips decode well. The problems were at piece
  edges, in long pieces and over long stretches of time.
- **A count by engine needs the same filters everywhere.** One function now does it, and the
  paper and the website both use it.
- **A ranking needs a test of chance.** Several "engine A does this most" claims did not
  survive one.
- **A measurement can mislead in its own way.** Our first estimate of the join problem was
  more than twice the real size, because a long gap in a transcript covers a join by
  coincidence. Counting again at fake joins, where nothing is stitched, showed the real size.
- **When a result changes, say so.** The paper carries dated notes where numbers changed.
- **A chain of tools run by hand from notes goes stale without a sound.** After the scoring
  change of 22 November the whole-recording pages were not rebuilt, and a typed "70 of 105"
  stayed on the site after the count became 78 of 110. Nothing failed; the numbers were
  simply old. One command now runs the whole chain in order.

## How we check now

None of these is proof, but each checks the results from outside our own pipeline.

- **Published results.** Our Whisper error rate on Earnings-22 is 12.4%; OpenAI's paper reports
  12.6% for an earlier version. Where we differ from published figures, the reason is known: a
  different model version, data release or scoring rule.
- **Decode the spot alone.** For a stretch an engine left out, we cut a fresh minute of audio
  around it and decode it alone. If the words come back, the omission comes from the
  long-audio pass, not from the engine being unable to hear them. More than half came back.
- **Fake joins.** Errors are counted at real joins and at fake ones; only the difference is
  the join's doing.
- **Every website card is fact-checked.** An AI reviewer read the evidence for each card
  (reference, every engine's text, where the joins are), and 67 of 192 cards were taken down.
- **The AI judge is re-asked when its input changes.** Each case's prompt is fingerprinted,
  and a case is asked again only if its prompt changed.
- **The site cannot publish stale numbers.** `tools/rebuild.py` records the fingerprint of the
  transcripts, scoring code and judges' answers each step was run with; the check before every
  deploy fails if they have changed since. A word standing for a number ("often") has a range,
  and the build stops if the number leaves it.
- **The paper's numbers are re-derived from the files** and recorded in
  `findings/audit/claims-paper.csv`.

## Still open

- **Nobody has listened yet.** Every check reads text. A listening list is in
  `findings/audit/cards.csv`.
- Canary's and Granite's Supreme Court runs still use the old join, so those rates may be
  about 0.2 points high.
- What Nemotron leaves out still depends on how long its pieces are.
- The judge of meaning is an AI model reading text, not a person.
