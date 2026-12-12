# The winner depends on the scoring rule, in all four terms (18 October 2026; counts redone 13 November 2026)

Argument by argument: which engine did better, Qwen3 or Whisper? On the benchmark rule
(capitals and punctuation ignored) and on the verbatim rule (every word as the record
writes it). Rates are the harmonised re-scores, with the October fixes. Built by
`tools/flip.py`; it reproduces the counts in `midterm/numbers-pack.md`.

| Term | Arguments | Qwen3 better, benchmark | Whisper better, verbatim | Both at once (a flip) |
|---|---|---|---|---|
| OT2010 | 77 | 69 (90%) | 64 (83%) | 56 (73%) |
| OT2017 | 61 | 60 (98%) | 52 (85%) | 51 (84%) |
| OT2021 | 62 | 62 (100%) | 46 (74%) | 46 (74%) |
| OT2025 | 58 | 58 (100%) | 37 (64%) | 37 (64%) |
| All four | 258 | 249 (97%) | 199 (77%) | 190 (74%) |

Counts redone 13 November 2026, after the November repairs and the "hm" rule (`tools/flip.py`).
Qwen3's stripped pieces were decoded again on 6-7 November, so its verbatim figures are no
longer provisional. A fact-check (`../audit/claims-paper.csv`, paper-11) found the flip comes
almost entirely from punctuation and capitals: ignore just those, still counting fillers,
restarts and contractions, and Qwen3 is better in about 238 of 258 arguments.

- **The flip holds in every term**, in 64% (2025) to 84% (2017) of arguments.
- **Since 2020 Qwen3 wins every argument on the benchmark rule**, and Whisper's verbatim
  lead covers fewer arguments (64-74%, against 83-85% in 2010 and 2017).
- Parakeet is last of the three on most arguments on the verbatim rule (236 of 258), but
  on the benchmark rule only on 101 (`by-term.csv`). Its scores come from the `-reread`
  runs, after its full-stop fix (`../parakeet-stall/`).

**Dated (checked 8 Dec 2026).** The rates are the harmonised re-scores of 6-7 November.
They come before the two-pass scoring of 22 November (`site-decisions.md`, 21 Nov), which the
site's error rates use, and `tools/rebuild.py` does not remake them (it lists this folder as a
snapshot). A paper that quotes these counts beside the site's error rates should say so.

Cautions: three engines, not seven, outside OT2017. A "flip" here is a count of
arguments, not a test; how big the gaps are is in `per-argument.csv`. Why the recent
terms differ (something that changed around 2020 in the transcripts or the recordings,
or simply longer arguments) is not yet looked at.

## Files

| File | What it holds |
|---|---|
| `by-term.csv` | per term, the arguments where Qwen3 is better on the benchmark rule, Whisper on the verbatim rule, and both at once, plus how often Parakeet is last |
| `per-argument.csv` | every argument's rate for each engine on both rules |
| `figure-1.png` | Figure 1: one dot per argument, Whisper across, Qwen3 up, one panel per rule; below the diagonal Qwen3 did better. On the verbatim rule Whisper did better on 199, Qwen3 on 58, and one is a tie (the figure prints these counts from the data; "234 and 24" here before 8 Dec 2026 was left over from before the 13 Nov recount) |
