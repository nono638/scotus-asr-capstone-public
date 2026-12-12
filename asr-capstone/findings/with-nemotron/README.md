# The failure searches with Nemotron added (10 November 2026)

**Superseded the same day: Nemotron joined the main line-up** (`tools/lineup.py`), so
`../failures/` and the judge's full-v1 now hold these same results (identical, engine by
engine), and Sonnet's answers here were copied to full-v1 (`../judge/README.md`, "Nemotron
joins the line-up"). This folder stays as the record of the trial. `LINEUP_EXTRA=nemotron`
no longer works; `tools/judge_by_engine.py` still reads these files.

The same five searches as `../failures/` (meaning changes, invented words, edits, skips,
breakdowns), run with a fourth engine: Nemotron 3.5 Transcribe on whole recordings, with
the fallback for failed long pieces (`../nemotron/README.md`,
`run-<corpus>-nemotron-3300s-fallback`). Made with

    LINEUP_EXTRA=nemotron python tools/lineup.py           # the line-up cache
    LINEUP_EXTRA=nemotron python tools/find_<search>.py    # each of the five

`LINEUP_EXTRA` (in `tools/lineup.py`) adds the engine and sends every search's output,
cache and the judge's files here, so `../failures/` and the published pages are
unchanged. Every engine's cases are here, not only Nemotron's: with a fourth engine the
"how many others got it right" columns change for all of them.

Nemotron's cases, per search (the other engines on the same 730 recordings for scale):

| Cases | Nemotron | Qwen3 | Whisper | Parakeet |
|---|---|---|---|---|
| Meaning changes | 3,863 | 4,365 | 5,915 | 8,919 |
| Dialect edits (CORAAL) | 858 | 1,341 | 1,721 | 1,439 |
| Breakdowns | 107 | 59 | 53 | 11 |

Fewer meaning changes and dialect edits than any other engine, but the most breakdowns:
the long-piece failures the fallback's thresholds let through
(`../nemotron/README.md`, "Some failures stay below both thresholds").

`judge/nemotron-v1.csv` is the judge sample: every Nemotron case from the four searches
the judge reads (meaning, invented, edits, skips), shuffled with seed 2027 as full-v1
was, 5,773 cases.

    LINEUP_EXTRA=nemotron python tools/judge_failures.py --make-full-sample \
        --sample nemotron-v1 --engine Nemotron

## Sonnet's judgement (10 November)

Sonnet read all 5,773 with full-v1's settings (prompt 0.4, thinking at medium effort,
a minute of context), approved by Noah the same day:

    LINEUP_EXTRA=nemotron python tools/judge_failures.py --prompt 0.4 --model claude-sonnet-5-5 \
        --think --batch --sample nemotron-v1 --ask meaning --sizes minute

One batch, `msgbatch_016NXHL4cESRvNeNtuwxnDt3`, 07:58-08:05; all 5,773 answered and
valid. 13.3M tokens in and 767k out: $17.15 at batch prices (the estimate was $16.51).
Answers in `judge/answers-claude-sonnet-5-5-nemotron-v1.csv`, the request log gzipped
beside them.

**Comparing engines needs care.** The meaning-change search keeps a word change only
when at least half the *other* engines heard the reference's word. With Nemotron added
that went from one of two others to two of three, so every engine has fewer cases here
than in full-v1 (Qwen3's meaning changes 5,455 to 4,365). Setting Nemotron's new count
beside full-v1's would make it look far better than it is. `tools/judge_by_engine.py`
instead takes every engine's cases from these four-engine searches and looks up the label
Sonnet already gave each (full-v1 for the others; nothing new sent). 95-97% of the other
engines' cases have one; the rest are cases the earlier searches did not have.
`judge/sonnet-by-engine.csv` has the full table.

Cases Sonnet says change the meaning (changed, opposite or garbled):

| | Nemotron | Qwen3 | Whisper | Parakeet |
|---|---|---|---|---|
| Supreme Court | 651 | **600** | 912 | 1,814 |
| Earnings-22 | 833 | **761** | 968 | 1,906 |
| CORAAL | **1,443** | 1,622 | 2,451 | 3,580 |
| EdAcc (Canary 520, Granite 571) | 307 | **211** | 471 | 664 |
| All four | 3,234 | **3,194** | 4,802 | 7,964 |
| of which "opposite" (the sense flipped) | **405** | 468 | 485 | 561 |
| share of cases with a label | 100% | 96% | 95% | 95% |

So on mistakes that matter Nemotron and Qwen3 are level overall (Qwen3's few unlabelled
cases would add about 120 at its rate), each about a third fewer than Whisper and well
under half Parakeet's. Nemotron is the best on CORAAL and flips the sense least often;
Qwen3 is ahead on the Supreme Court, Earnings-22 and EdAcc. This follows the error rates
(`../nemotron/README.md`) except on Earnings-22, where Nemotron's lower error rate comes
from numbers written as words, which the judge does not count against it. Of Nemotron's
5,773 flagged cases, Sonnet said 44% do not change the meaning (1,746 same, 793
reworded), against 46% for Qwen3.

Qwen 3.8 has not read these cases (about 45 hours of the laptop's card at its pace).
