# Hypothesis 2b: do engines built differently make different kinds of errors? (30 Nov 2026)

Tool: `tools/error_kinds_by_engine.py` (its docstring has every rule). Plan: `hypothesis-tests.md`,
"Hypothesis 2b", written and committed (ad5169b) before this ran. Free: about 2 minutes on the
processor, reusing hypothesis 2's labels and GPT-2 scores (`findings/error-kinds/cache/`; every
engine swap already had a score, so nothing was re-scored).

**Noah's expectation.** The three ways of building an engine should show in its errors.
Parakeet, the transducer, has a tiny text network, so it follows the sounds: its wrong words
should more often be near-spellings and non-words. Engines with a real language model writing
the words (the encoder-decoders Whisper and Canary; even more the LLM-based Qwen3, Nemotron and
Granite) should more often put in a fluent, likely word. Predicted order for "fluent word":
LLM-based > encoder-decoder > transducer.

**The answer, on the planned tests.** Half of it holds, and holds everywhere. Parakeet stands
apart from the rest on all four data sets: about twice the share of slips, and 8-18 points fewer
fluent words. The LLM-based engines do **not** put in fluent words more often than the
encoder-decoders: a tie on the Supreme Court, and the other way round on the three replications.
And engines of the same design can differ as much as engines of different designs. So the data
show "Parakeet against the rest", not a three-step ladder by design.

## Correction, 30 Nov 2026: "one steno key off" is no longer a slip

The same correction as hypothesis 2 (`findings/error-kinds/README.md` has Noah's reasoning):
Plover is one open steno dictionary, not a reference. Every reporter's own dictionary differs,
briefs are arbitrary short forms, and closeness in Plover catches sound-alikes. Slips are now
"not a word" and "one letter off" only; the old label is "close in Plover", a description. The
tool was rerun. The first run's files are in `superseded-plover-slips-2026-11-30/`; `counts.csv`,
`tests.csv` and `summary.txt` here are the corrected run. **The tables further down are the first
run's.**

Corrected slips, share of each engine's spots:

| Data set | Parakeet | Whisper | Canary | Qwen3 | Nemotron | Granite |
|---|---|---|---|---|---|---|
| Supreme Court | **8.8%** | 4.0% | - | 5.7% | 4.8% | - |
| CORAAL | **5.4%** | 2.8% | - | 2.7% | 2.8% | - |
| EdAcc | **7.5%** | 4.4% | 3.6% | 3.9% | 3.2% | 4.2% |
| Earnings-22 | **10.5%** | 5.4% | - | 7.0% | 6.4% | - |

The planned slip test, Parakeet against the LLM-based engines: Supreme Court 8.8% vs 5.3% (+3.5
points [+2.8, +4.2]), CORAAL 5.4% vs 2.7%, EdAcc 7.5% vs 3.8%, Earnings-22 10.5% vs 6.7%. Holm p
0.0004 on all four, as before. **Still supported on all four, but the gap is about half the first
run's** (Supreme Court then 14.1% vs 7.1%): much of Parakeet's old excess was "close in Plover"
pairs, led by "council" for "counsel". The fluent-word tests don't use these labels and are
unchanged. The mix of kinds barely moves (engines V 0.18, 0.16, 0.13, 0.13; designs V 0.16, 0.12,
0.11, 0.13). On EdAcc, slips within a design: Whisper 4.4% vs Canary 3.6% (Holm p 0.40); the
LLM-based three 3.2-4.2%, no pair different.

## What was tested

154,129 spots from the meaning study, after its cleaning, where **one engine alone** has a
different word from the record and the other engines. The engine's word is taken as its error
(presumed, not heard). Each spot has the kind hypothesis 2 gave it, by the same code:

| Kind | What it means |
|---|---|
| not a word | the engine's word is not a known word; the right one is, spelled within 2 letters |
| one steno key off | both real words, 4+ letters, one key apart in Plover's steno dictionary |
| one letter off | both real words, one letter apart, not sounding alike |
| word form | the same word in another form ("say"/"said") |
| other swap | any other swap of one real word for another |
| omitted / added | a word missing or extra |

**Slips** are the first three. **Fluent word**: for a swap, GPT-2 scored the passage once with the
engine's word and once with the majority's; fluent means the engine's word made it more likely.

The designs (`engine-architectures.md`): transducer = Parakeet; attention encoder-decoder =
Whisper, Canary; LLM-based = Qwen3, Nemotron, Granite. Canary and Granite were run on EdAcc only.

**Sanity check.** Adding the engines back together gives exactly the engine rows of
`findings/error-kinds/counts.csv` on all four data sets.

## The results (first run; slips then included "one steno key off")

Share of each engine's spots, Supreme Court (95% ranges from resampling whole recordings):

| Engine | Design | Spots | Not a word | One key off | One letter | Word form | Other swap | Omitted | Added | Slips | Fluent word (of swaps) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Parakeet | transducer | 18,203 | 4.1% | 5.7% | 4.3% | 13.3% | 31.3% | 18.9% | 22.4% | **14.1%** [13.3, 14.9] | **33.2%** [32.1, 34.3] |
| Whisper | encoder-decoder | 13,154 | 1.1% | 3.1% | 2.6% | 11.0% | 21.5% | 43.4% | 17.4% | 6.7% [6.0, 7.6] | 41.4% [40.0, 42.8] |
| Qwen3 | LLM-based | 12,054 | 2.1% | 2.0% | 3.3% | 13.0% | 25.3% | 42.0% | 12.2% | 7.4% [6.8, 8.2] | 41.6% [40.0, 43.1] |
| Nemotron | LLM-based | 10,387 | 1.6% | 1.9% | 3.1% | 14.5% | 23.2% | 19.6% | 36.1% | 6.6% [5.9, 7.5] | 42.5% [40.9, 44.2] |

The other three data sets are in `counts.csv` and `summary.txt`. The two headline columns:

| Data set | Slips: Parakeet / Whisper / Canary / Qwen3 / Nemotron / Granite | Fluent word: same order |
|---|---|---|
| Supreme Court | 14.1 / 6.7 / - / 7.4 / 6.6 / - | 33.2 / 41.4 / - / 41.6 / 42.5 / - |
| CORAAL | 7.9 / 4.3 / - / 4.1 / 4.2 / - | 36.5 / 48.9 / - / 46.3 / 41.3 / - |
| EdAcc | 9.9 / 6.1 / 6.2 / 5.2 / 3.9 / 6.3 | 32.1 / 41.9 / 54.7 / 37.2 / 42.1 / 46.8 |
| Earnings-22 | 12.4 / 6.9 / - / 8.5 / 8.1 / - | 32.4 / 48.7 / - / 41.0 / 42.3 / - |

### The planned tests

Each p-value comes from 10,000 shuffles of the engine labels within each recording, so the
smallest possible p is 0.0001; "Holm" is corrected for the four data sets. Differences are in
percentage points, with 95% ranges.

| Data set | Mix of kinds, engines: V, p (Holm) | Designs: V | Fluent: LLM-based vs Parakeet | Fluent: LLM-based vs enc-dec | Fluent: enc-dec vs Parakeet | Slips: Parakeet vs LLM-based |
|---|---|---|---|---|---|---|
| **Supreme Court** | 0.18, 0.0004 | 0.16 | +8.8 [+7.3, +10.3], **0.0004** | +0.7 [-1.2, +2.4], 1.00 | +8.2 [+6.6, +9.8], **0.0004** | +7.0 [+6.2, +7.9], **0.0004** |
| CORAAL | 0.16, 0.0004 | 0.12 | +7.4 [+6.0, +8.8], **0.0004** | -5.0 [-6.5, -3.4], 1.00 | +12.4 [+10.8, +14.0], **0.0004** | +3.7 [+3.2, +4.2], **0.0004** |
| EdAcc | 0.13, 0.0004 | 0.11 | +10.9 [+8.2, +13.5], **0.0004** | -7.2 [-9.4, -5.1], 1.00 | +18.0 [+15.0, +20.9], **0.0004** | +4.7 [+3.5, +5.8], **0.0004** |
| Earnings-22 | 0.13, 0.0004 | 0.13 | +9.2 [+7.0, +11.7], **0.0004** | -7.1 [-9.5, -4.4], 1.00 | +16.3 [+13.7, +19.1], **0.0004** | +4.1 [+2.7, +5.5], **0.0004** |

(Before Holm, every p shown as 0.0004 is 0.0001; the LLM-based vs enc-dec p is 0.32 on the
Supreme Court and 1.00 on the other three.)

- **Fluent word, LLM-based against Parakeet (the primary test): supported on all four.** The
  LLM-based engines' wrong word is the more likely one 7-11 points more often than Parakeet's.
- **Slips, Parakeet against LLM-based: supported on all four.** Parakeet's share is roughly
  double (14.1% against 7.1% on the Supreme Court).
- **The ladder, LLM-based above encoder-decoder: not supported anywhere.** A tie on the Supreme
  Court; on the other three the encoder-decoders' words are the *more* fluent.
- **The mix of kinds differs between engines** everywhere (V 0.13-0.18, small). Most of it is
  omitted against added, which follows each engine's style rather than its design: Nemotron, told
  to write verbatim, adds words (36% of its spots on the Supreme Court); Whisper and Qwen3 leave
  them out (42-43%). Grouping by design gives a *smaller* V than by engine on three data sets.

Each pair of engines, both measures, is in `summary.txt` (two-sided, Holm across the pairs).
Every pair with Parakeet in it differs on both measures on every data set (Holm p ≤ 0.045). Pairs
without Parakeet differ by up to 2.3 points on slips, and by up to 8 points on fluent words,
except Canary, which sits 8-18 points above the other engines on EdAcc.

### EdAcc: the check within a design

EdAcc is the only data set with two or more engines of a design. If design drove the kind of
error, engines of the same design should be alike:

| Comparison (EdAcc) | Mix of kinds, V | Fluent word | Slips |
|---|---|---|---|
| Within encoder-decoder: Whisper, Canary | 0.07 | 41.9% vs **54.7%** (Holm p 0.003) | 6.1% vs 6.2% |
| Within LLM-based: Qwen3, Nemotron, Granite | **0.23** | 37.2%, 42.1%, 46.8% (each pair Holm p ≤ 0.045) | 5.2%, 3.9%, 6.3% |
| Between designs, one each: Parakeet, Whisper, Qwen3 | 0.14 | 32.1%, 41.9%, 37.2% | 9.9%, 6.1%, 5.2% |

Mixed. Whisper and Canary write almost the same mix and the same share of slips, but Canary's
wrong words are the most fluent of any engine on any data set. The three LLM-based engines differ
*more* among themselves in their mix than one engine of each design does (V 0.23 against 0.14),
again mostly omitted against added. On slips, everything but Parakeet sits between 3.9% and 6.3%.

## What it means

The prediction that came from how the engines are built holds for the one engine that is built
very differently. Parakeet, with a 12M-parameter text network, makes about twice the near-miss
spellings and non-words of the others and puts in fewer fluent words, on courtroom speech,
conversation, accented English and earnings calls alike. Among the engines with a real language
model writing the words, the size of that model doesn't show: a 1.7B or 30B text LLM does not
make the errors more fluent than Whisper's own decoder, and Canary's 151M decoder makes the most
fluent errors of all.

So, stated plainly: **"weak language model, more slips and fewer fluent words" is supported;
"LLM-based engines guess more fluently than encoder-decoders" is not.**

## Caveats

- **One transducer.** Every Parakeet result is "Parakeet against the rest". Its training data
  (Canary's Granary mix, then 7,500 hours of human transcripts), its size and its maker ride
  along with its design. The result fits the design explanation but can't prove it.
- **Already seen.** Parakeet's high non-word share and Sonnet calling its words "garbled" were
  known (`findings/smoothing/README.md`); the slip result is close to a confirmation. The
  fluent-word scores per engine had not been looked at.
- **"council" for "counsel".** Parakeet writes it 369 times on the Supreme Court, counted as one
  key off. With sound-alike pairs taken out (exploratory, below) Parakeet still has the most
  slips everywhere (9.0% against 4.5-5.4% on the Supreme Court).
- **Presumed errors.** The engine's lone word is taken as wrong. Here the majority includes the
  record and the other engines, so this is much safer than hypothesis 2's record side, but not
  heard.
- **Omitted and added follow prompts and style** (Nemotron's verbatim prompt, Whisper's and
  Qwen3's cleaner output), so the chi-square "mix of kinds" mostly measures style, not design.

## Exploratory, read after the planned tests

- **Swap kinds only** (omitted and added left out): V falls to 0.04-0.08 by engine and
  0.05-0.10 by design. On EdAcc, Whisper against Canary (V 0.09) differs as much as one engine
  of each design (0.09); the LLM-based three, 0.07.
- **Without the swaps that recur in 3+ recordings**, both primary results hold on all four
  (Supreme Court: fluent 41.0% LLM-based vs 29.7% Parakeet; slips 21.2% vs 14.6% of the
  remaining spots).
- **Strict slips (sound-alike pairs out) / sound-alike share of swaps**, Supreme Court:
  Parakeet 9.0% / 18.4%, Whisper 4.5% / 15.8%, Qwen3 5.4% / 14.2%, Nemotron 4.9% / 11.4%.
  Parakeet also writes the most sound-alikes, on every data set.
- **Top word pairs, Supreme Court** (`summary.txt` has more): Parakeet's slips are led by
  "council"/"counsel" (369), "is"/"as", "precedence"/"precedents"; Whisper's by "semen"/"seamen".
  Qwen3's and Nemotron's slips and swaps include mangled acronyms ("nitsa" for NHTSA, "arissa" for ERISA,
  "erca" for IRCA). The commonest swap for every engine is "and"/"in".

## Files

- `counts.csv`: per data set and engine, spots of each kind, the shares, slips (with range),
  strict slips, sound-alikes, fluent-word share (with range) and mean and median GPT-2 l.
- `tests.csv`: every test (planned, EdAcc check, and pair descriptions) with p and Holm p.
- `summary.txt`: the tool's own report, with every pair and the exploratory looks.
