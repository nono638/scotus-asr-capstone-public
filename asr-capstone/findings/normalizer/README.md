# Where OpenAI's normalizer counts the same words as an error (21 Nov 2026)

Noah asked for a page on it ("There's no point spending millions of dollars developing ASR
models if they're being evaluated in a way that is conflating issues downstream"): the
site's "How errors are counted" page (`site/normalizer.html`, reached from the Findings
page), built by `tools/normalizer_page.py`.

`tools/normalizer_audit.py` scores every recording, every engine, twice: with OpenAI's
English normalizer (the Whisper paper's, as the leaderboards use it; package
whisper_normalizer 0.1.15) and with our rules after it (`harmonise.py`). A stretch counts
when OpenAI's finds an error, ours finds the same words, and OpenAI's still finds them
different when given the stretch whole, so a fault of our word-by-word use of it is never
blamed on it. Each stretch is put in one problem group from the words as written.

- `counts.csv` (in git): for each data set and engine, the reference words and errors under
  each scoring, and the errors in each group.
- `spots.csv` (not in git, 19 MB; rebuilt in about a quarter of an hour): one row per
  stretch, with the words on each side, the stretch with three matching words either side,
  and what OpenAI's normalizer makes of it.

Two groups are left out of every number on the page (`LEFT_OUT`):

- "other": stretches the two scorings simply lined up differently, and (since the fact-check
  of 22 Nov, `settle()`) the doubtful ones: a currency or percent sign on one side only,
  "uh-huh" against "mm-hm", and contraction or possessive stretches longer than four errors.
- "undecided": stretches that rest only on a spacing pair the author has not yet marked (a
  "your call" row of `spacing-pairs.csv`). The site's scoring still forgives these; this page
  does not count them against OpenAI's normalizer until they are marked.

With those out, the share of each engine's errors under OpenAI's normalizer that are the
same words written two ways is 6.4-9.2% on the Supreme Court and 0.9-3.4% elsewhere. On
CORAAL our rules count more errors than OpenAI's alone, not fewer.

The page's sentences were fact-checked by a second Claude agent
(`findings/audit/claims-2026-11-21-normalizer.csv`: 95 claims, 69 held, 26 changed; the
`settled` column says what was done about each). The Open ASR Leaderboard's own copy of the
normalizer was read on 22 Nov 2026 and is credited where it already makes a change we ask for.

    python tools/normalizer_audit.py
