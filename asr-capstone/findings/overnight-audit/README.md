# Overnight audit of the paper's figures (10 to 11 December 2026)

**The question.** Before the paper goes in: for each figure Noah listed, what was counted, out of
what, and does code back it? The answer, with a plain summary first, is `final-paper/overnight-audit.md`.

**How it was done.** Seven subagents each took a group of items, worked from `BRIEF.md` (the rules:
audit only, edit nothing that exists), recomputed the figures from the files under `findings/`, and
wrote one report each in `parts/`. No graphics card, paid call or network request was used.

**How to run the checks again.** Each `tools/audit_overnight_*.py` says in its docstring how to run it
and which of these tables it writes. Some need the full runs on `D:/scotus-corpus/`.

## Files

| Files | What they hold |
|---|---|
| `BRIEF.md` | The instructions every auditing agent worked from. |
| `parts/*.md` | The seven reports, one per group of items. |
| `record-corrections.md` | Every correction to the technical record the reports asked for, and whether it was applied in the copy (`technical-record-internal-audit-copy.md`, kept out of git like the original). |
| `01-*.csv` | Overlap: the model refitted, per engine; checks that avoid estimated word times; noise with and without overlap; the held-out terms by engine. |
| `02-*.csv`, `03-*.csv` | Sound-alikes recomputed with their sensitivity checks; the slip share; hypotheses 8 and 9 recomputed, and recounted on today's line-ups. |
| `04-*.csv`, `05-*.csv` | Legal-term plain rates, by word and by frequency; speed ratios; the reversal counts recounted. |
| `06-*.csv`, `07-*.csv` | Every AUC between error rate and seriousness, weighted and not, by sentence length; the model's calibration against the judge, per engine and data set. |
| `08-*.csv` | Error rates under each scoring rule; the "hm" and restart costs; CORAAL, EdAcc and Earnings-22 group figures. |
| `09-*.csv`, `10-*.csv` | Random forest against logistic regression under one grouped cross-validation; checks on the second draw; the severity model retrained. `10-judged-factors.csv` (3.7 MB) is not in git; `audit_overnight_models.py` rebuilds it. |

## Run again on 11 December 2026

A code review found a timing fault in the speech detector's per-second values. After the repair,
`audit_overnight_overlap.py` (all four steps) and `audit_overnight_verbatim_accents.py` were run again.
`01-overlap-refit.csv` and `01-overlap-snr-interaction.csv` moved a little (largest move 5%, in a count
of low-SNR words); `08-coraal-clean.csv` moved by at most 0.04 points; every other table came out
identical, the four timing checks included. No conclusion of the audit changes. What moved is listed at
the top of `parts/01-overlap-audio.md`.
