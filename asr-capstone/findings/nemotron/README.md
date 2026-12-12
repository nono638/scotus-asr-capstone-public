# Nemotron 3.5 Transcribe, the eighth engine (8-10 November 2026)

NVIDIA's Nemotron 3.5 Transcribe (34B parameters, 4.3B active, released 28 October 2026)
is the biggest and newest engine in the study. It ran on rented RunPod cards
(`pipeline/scotus_asr/remote/`, cost note `runpod-nemotron-estimate.md`) over every
recording the line-up compares: 258 Supreme Court arguments, 125 Earnings-22 calls,
271 CORAAL interviews and 76 EdAcc conversations, 730 recordings in all. Full precision
(BF16), vLLM 0.32.0, NeMo Speech at commit cd61689, verbatim prompt. It ran twice:

- **280-second pieces** with 8 s overlap, the same as Qwen3 (8-9 November, $5.98; plus a
  clean-prompt pass of Earnings-22);
- **whole recordings**, 55-minute pieces with 5 s overlap, NVIDIA's own long-form set-up
  (9-10 November, $10.35, after a $2.35 test on 30 recordings). 729 of 730 finished; one
  EdAcc piece was still out when the pod's idle watchdog ended the session.

$18.68 of the $25 credit in all; $6.20 left. Later RunPod work (the integrity clips and the
broken stretches on 16 Nov, the repair on 8 Dec) is costed in `../integrity/README.md`; after
the last run on 8 Dec the balance was $16.52.

## Where Nemotron stands now (counted 8 December 2026)

The line-up no longer uses the runs in the tables below as they were. Broken stretches were
transcribed again on their own and spliced in: the Supreme Court and CORAAL on 16 Nov, all
four data sets on 8 Dec, after a gap in the first splice was found
(`../integrity/README.md`). The runs now are `run-<corpus>-nemotron-3300s-fallback-spliced-2`
(Supreme Court, CORAAL) and `run-<corpus>-nemotron-3300s-fallback-spliced` (Earnings-22,
EdAcc). The other engines changed too: Whisper's W1 and Parakeet's guarded runs (16 Nov),
numbers read whole (17 Nov) and the two-pass scoring (22 Nov).

Error rate on the benchmark rule the site uses, pooled over each data set's words
(`../recordings.csv`, 8 Dec):

| Data set | Qwen3 | Parakeet | Whisper | **Nemotron** | Nemotron before the 8 Dec repair |
|---|---|---|---|---|---|
| Supreme Court | **4.12** | 5.47 | 5.52 | 4.87 | 5.14 |
| Earnings-22 | 10.78 | 11.42 | 12.23 | **10.48** | 10.77 |
| CORAAL | 12.75 | 13.05 | 16.33 | **12.16** | 12.18 |
| EdAcc | **10.85** | 12.58 | 13.24 | 12.73 (Canary 15.32, Granite 17.27) | 12.79 |

(The "before" column is the same file as committed on 22 Nov.) So today Nemotron is best of
the four on Earnings-22 and CORAAL, second to Qwen3 on the Supreme Court, and on EdAcc level
with Parakeet (12.73 against 12.58 pooled; 12.51 against 12.58 as a mean per recording, the
measure of the 10 Nov table). **What changed since 10 Nov:** on the Supreme Court it was
level with Whisper and Parakeet and is now ahead of both (mean per recording 4.94 against
5.53 and 5.54); on EdAcc it was fourth of the four and is now level with Parakeet for second.

## Mean WER, same recordings for every engine (10 November, before the repairs; `wer-by-dataset.csv`)

The fair setting for Nemotron is whole recordings with a fallback: where a 55-minute
piece failed, its stretch comes from the 280 s run (next section). Numbers compared as
numbers (`standard_numbers`, `../numbers/README.md`), and the plain benchmark rule:

| Mean WER | Qwen3 | Parakeet | Whisper | **Nemotron** (whole, fallback) | Nemotron (280 s) |
|---|---|---|---|---|---|
| Supreme Court, numbers as numbers | **4.67** | 6.15 | 6.24 | 6.26 | 8.91 |
| Supreme Court, standard | **4.88** | 6.16 | 6.26 | 7.27 | 9.70 |
| Supreme Court, verbatim | 15.27 | 16.97 | **14.50** | 18.77 | 19.49 |
| Earnings-22, numbers as numbers | 12.05 | 12.71 | 13.39 | **11.98** | 14.33 |
| Earnings-22, standard | **12.60** | 13.39 | 13.52 | 16.33 | 18.06 |
| CORAAL, numbers as numbers | 14.23 | 14.41 | 17.81 | **13.47** | 17.74 |
| CORAAL, standard | 14.28 | 14.48 | 17.93 | **13.50** | 17.75 |
| CORAAL, verbatim | 28.59 | **26.98** | 33.73 | 30.43 | 31.27 |
| EdAcc, standard | **11.00** | 12.90 | 14.00 | 14.98 (Canary 15.70, Granite 17.75) | 15.56 |

So, on 10 Nov, set up as NVIDIA runs it and with numbers compared as numbers, the newest
model was best of the four on CORAAL and Earnings-22, level with Whisper and Parakeet on the
Supreme Court (Qwen3 still clearly ahead), and fourth on EdAcc. On the verbatim rule it
trailed, because it leaves out more fillers and false starts than the others. The
Whisper figures here are freshly scored; the 8-9 November version of this table had
Whisper's stale stored scores (6.31, 14.73, 17.97, 13.99; see `../numbers/README.md`).

## Whole recordings, all 730, and the fallback (10 November)

On whole recordings Nemotron is much better on a typical recording (Supreme Court median
6.50 against 9.03 on 280 s pieces; CORAAL 13.12 against 16.95) but it now and then fails
a 55-minute piece badly, which ruins the mean (Supreme Court 9.31, Earnings-22 22.27):

- **Loops:** it repeats whole paragraphs, 40 or more words long, until the 24,000-token
  limit (16-1435, 16-460 and 20-1530 each gained about 11,000 words). The loop clean-up
  only collapses repeats of up to 20 words, so these get through; where it does collapse
  one, the speech after the loop is lost with it (09-1088 lost about 3,000 words).
- **Quiet drops:** a fluent-looking 55-minute transcript with half the words (24-482:
  4,216 words where the 280 s run has 8,543), with no loop sign at all.

`tools/nemotron_fallback.py` builds `run-<corpus>-nemotron-3300s-fallback` from both
runs, judged only from Nemotron's own output: a whole-recording piece is used unless it
shows a loop (the clean-up fired, it hit the token limit, its text compresses more than
4 times, or it runs above 250 words a minute) or has under 70% of the words the 280 s
run gives for the same stretch; then that stretch comes from the 280 s run. 35 of 1,098
pieces fell back (17 loops, 12 of them full 55-minute pieces; 17 with too few words, 13
of them short end pieces that stopped early and 4 quiet drops in full pieces; 1 missing).
Each run's `fallback.csv` lists them.

Some failures stay below both thresholds: 16-980 gains 3,106 words, and 10-76 and
20-1143 each lose about 2,400, in pieces that look normal by both tests. A finer rule
comparing the two decodings stretch by stretch would catch these, but it would start to
pick whichever decoding looks better, which is harder to defend; not done.

**Later (16 Nov and 8 Dec): caught another way.** Not by comparing Nemotron's two decodings,
but by comparing it with the other engines minute by minute (`tools/broken_stretches.py`):
a minute where Nemotron is over 50% wrong while another engine is under 25% was
transcribed again on its own and spliced in. All three recordings above were among them
(`../integrity/splice-log.csv`, `splice-log-nemotron-2026-12-08.csv`). Since
8 Dec `nemotron_fallback.py` also warns of minutes with far fewer Nemotron words than the
other engines (`holes.csv`). The whole story: `../integrity/README.md`.

The session was slower than the card: at the end of each data set the card sat idle
for 10-20 minutes while the laptop finished sending the last pieces (17 GB of audio went
up in 3.6 hours). Starting the next data set while the last pieces of one are still out
would save most of that.

## Why the 280 s run came last, on 12 Supreme Court arguments (standard rule, gap to Qwen3 about 3.9 points)

- **Numbers, about 1.7 points: formatting, not hearing.** Nemotron writes numbers as
  spoken ("six oh two" for section 602, "zero eight thirteen fourteen" for a docket), and
  the scoring's normaliser turns that into several tokens that cannot match "602". No
  prompt changed it: the card's verbatim prompt, the same plus "Write numbers in their
  standard written form", the card's timestamp prompt and a "Numbers: digits" field all
  gave identical text on the same minute. NVIDIA's own figures (11.99 long-form
  Earnings-22) are scored with number-equivalent normalisation; ours is not. Earnings
  calls, full of figures, show the biggest gap; CORAAL, with few numbers, the smallest.
- **Long skips, about 1.0 point: caused by the short pieces** (corrected 9 Nov, see
  the next section). Stretches of 10+ record words left out: 0.99% of the record against
  Qwen3's 0.03%, up to 329 words at once (10-382 near 22 min). Many are whole pieces
  where the model wrote a sentence or two and then ended its answer, with no error and
  far below the token limit: 60 Supreme Court pieces (about 45,700 words Qwen3 heard in
  the same stretches), 17 Earnings-22 and 12 CORAAL. The loop fallback retries loops,
  not early stops, so nothing caught them. With whole recordings they nearly vanish.
- **Titles, about 0.2 points:** "Mister", "Missus" where the record has Mr., Mrs.
- **Long repeats at the joins, about 0.1:** the same passage written by both pieces,
  slightly differently, so the seam clean-up (`scoring/seams.py`) misses it.
- The rest, about 1 point, is ordinary substitutions and insertions.

## Whole recordings: the 2x2 test (`whole-recording-test.csv`, 9 November)

Two differences from NVIDIA's set-up were suspects: our 280 s pieces (NVIDIA sends
55-minute pieces with 5 s overlap) and the number form (NVIDIA's written-number wording
inside the prompt's Formatting field). The same 30 recordings, 10 per data set drawn
with a fixed seed (`tools/nemotron_whole_test.py`), were run all four ways on one Secure
pod over a direct connection (the 100 s proxy limit rules out hour-long requests).
Cost $2.35. Mean WER per recording, standard rule; the other engines on the same 10:

| Same 10 recordings | 280 s | 280 s + numbers | **3300 s** | 3300 s + numbers | Qwen3 | Parakeet | Whisper |
|---|---|---|---|---|---|---|---|
| Supreme Court | 8.92 | 10.36 | 6.38 | **5.82** | 4.42 | 5.56 | 5.99 |
| Earnings-22 | 16.43 | 27.77 | 14.82 | 14.82 | 9.71 | 11.46 | 13.14 |
| CORAAL | 17.23 | 20.30 | **12.16** | 15.21 | 14.24 | 13.59 | 16.77 |

Long skips (stretches of 10+ record words left out, as % of the record): Supreme Court
1.39% at 280 s against 0.21% at 3300 s; Earnings-22 0.73% against 0.51%; CORAAL 2.38%
against 0.20%.

- **Whole recordings help everywhere**, most on CORAAL (17.2 to 12.2), where Nemotron
  then beats every other engine on these 10. On the Supreme Court it moves from last to
  between Parakeet and Whisper. On Earnings-22 it improves but stays last, about 5 points
  behind Qwen3; number formatting is most of that (5.8% of the record is number errors).
- **The numbers prompt is no fix.** At 3300 s it helps a little on the Supreme Court
  (6.38 to 5.82), does nothing on Earnings-22, and hurts CORAAL (two interviews,
  DCB_se3_ag3 8.2 to 27.4 and DTA_se2_ag3 20.9 to 30.5). At 280 s it breaks: 13 of 106
  Earnings-22 pieces used the whole 4,096-token answer and kept 1-88 words, the rest
  stripped as tags or blank space (the raw reply was not saved). The loop check never
  saw it, because the cleaned text was too short to look like a loop.
- So the short pieces, not the model, explain most of the gap on the Supreme Court and
  CORAAL. The fair setting for Nemotron is NVIDIA's own: whole recordings, verbatim prompt.

## The prompt sets the style (`subset10-two-references-with-nemotron.csv`)

On the ten Earnings-22 calls with two human references, verbatim and cleaned up, the
verbatim prompt makes Nemotron the engine closest to the *verbatim* transcriber (closer
than Parakeet), and the clean prompt moves the same model to the *clean* side, beside
Whisper. Which reference is the record decides which prompt looks better.

## Open

- **The judge on Nemotron: Sonnet done (10 November, $17.15).** All 5,773 cases read.
  On mistakes Sonnet says change the meaning, Nemotron and Qwen3 are level (3,234 and
  3,194), Whisper 4,802, Parakeet 7,964; Nemotron best on CORAAL and fewest flipped
  meanings (`../with-nemotron/README.md`). Those counts are from the case list of 10 Nov.
  The list has been rebuilt several times since; counted 8 Dec 2026, `../judge/full-v1.csv`
  has 8,691 Nemotron cases, Sonnet has answered all of them, and the committed Qwen 3.8
  answers file covers 5,443 (its run is still going).
- **In the line-up since 10 November** (Noah's decision): whole recordings with the
  fallback is the fourth main engine in `tools/lineup.py`, so `findings/recordings.csv`, the
  searches, the judge's full-v1 and the website include it. Since 8 Dec the runs are the
  spliced copies named in "Where Nemotron stands now". In the error model since 2 Dec
  (`../error-model/four-engines-by-term/`, fitted on the runs before the 8 Dec repair). The
  headline-rule question is settled: since 17 Nov `standard` itself reads numbers whole
  (`../numbers/README.md`, "Adopted").
- **Deletion rates held back on the site** for the Supreme Court and Earnings-22 Nemotron
  runs (`DELETIONS_HELD` in `tools/site_stats.py`; the Supreme Court pair since 8 Dec): most
  of their left-out stretches show a sign of our handling (`../audit/skips.csv`, counted
  8 Dec 2026: Supreme Court 87 of 107, 73 of them depending on the piece length; Earnings-22
  76 of 105, 45 of them). CORAAL's are shown.
- EdAcc-C50's one whole-recording piece was never answered; the fallback run takes it
  from the 280 s run.
- The 24 arguments done first with the card's prompt word for word are in
  `D:/scotus-corpus/superseded/run-scotus250-nemotron-cardprompt/` (same text, in effect).
- Run folders: `D:/scotus-corpus/runs/run-scotus250-nemotron[-3300s[-fallback[-spliced[-2]]]]`,
  `D:/asr-corpora/<corpus>/runs/run-<corpus>-nemotron[-clean|-3300s[-fallback[-spliced[-2]]]]`.
