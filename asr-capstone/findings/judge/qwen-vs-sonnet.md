# Qwen against Sonnet: how far do the two judges agree on meaning?

20 November 2026. Made by `tools/qwen_vs_sonnet.py` (numbers copied from its output).

Both judges answered the same question (prompt 0.4): does the engine's version change the
meaning, and how badly? Sonnet answered every case. Qwen 3.8 27B, run free on the 5090
laptop, answered a target list drawn on 30 October (`qwen-targets-v1.csv`): every case
Sonnet then called *changed* or *opposite*, plus a random 10% of the rest. Because the
list leans so heavily toward Sonnet's changes, a plain count over the cases both judges
read would mislead. To speak about all cases, each case in the random part counts for
about ten (exactly 13,846 / 1,388 = 9.98, from the counts still in play; the rate at the
draw was 2,017 / 20,167 = 10.0%). Intervals are 95%, from resampling the 722 recordings
1,000 times, so cases from one recording rise and fall together.

## 1. Coverage

| | cases |
|---|---|
| counted cases now (not "gone") | 39,517 |
| answered by Sonnet | 39,517 |
| answered by Qwen (all of these also by Sonnet) | 22,417 |
| on the target list and still counted (all answered by Qwen) | 12,680 (11,292 Sonnet changes + 1,388 random) |
| added since the list was drawn, no Qwen answer | 14,256 of 14,379 |

**The check covers only the 25,138 counted cases that existed on 30 October.** The
14,379 added since, including all 6,031 Nemotron cases and the Whisper re-run's
5,146, have almost no Qwen answers (123), so nothing below speaks for them. Qwen also
read 9,614 old cases that are not on the list (before the narrowing, and in the 4-9 Nov
full run); they are left out of the weighted figures because they are not a fair draw.

## 2. Labels: Sonnet (rows) against Qwen (columns)

Weighted to the 25,138 old counted cases (as drawn, the raw counts are in the script output):

| Sonnet \ Qwen | same | reworded | garbled | changed | opposite |
|---|---|---|---|---|---|
| same | **4,097** | 361 | 21 | 414 | 2 |
| reworded | 837 | **1,983** | 12 | 786 | 1 |
| garbled | 144 | 77 | **1,677** | 3,582 | 27 |
| changed | 369 | 630 | 111 | **8,437** | 89 |
| opposite | 19 | 20 | 23 | 277 | **1,143** |

| Agreement over all old cases | share (95%) | Cohen's kappa (95%) |
|---|---|---|
| same label, five labels | 69% (67-71%) | 0.57 (0.54-0.59) |
| change (changed/opposite) or not | 76% (75-78%) | 0.53 (0.51-0.56) |
| change or not, counting garbled as a change | 90% | 0.78 (0.76-0.80) |
| serious (changed/opposite, severity 3-4) or not | 96% (95-96%) | 0.72 (0.69-0.75) |

As drawn, without weights, the two agree 79% (kappa 0.55); that figure flatters them,
because most of the list is cases Sonnet was sure about. Over all 22,417 cases both read,
it is 69.8% (kappa 0.57), close to the weighted figure.

Almost half of all disagreement (3,582 of about 7,800 weighted cases) is one boundary:
a misheard word that Sonnet calls **garbled** and Qwen calls **changed**. Next come
same/reworded against changed (about 2,200) and same against reworded (about 1,200).
Treat garbled as a change too, and the judges agree 90% of the time.

## 3. The checks that matter for the site

| Question | Qwen's answer, weighted (95%) | cases |
|---|---|---|
| Sonnet says changed/opposite: Qwen says changed/opposite too | 89% (88-90%) | 10,426 |
| Sonnet says serious: Qwen says changed/opposite | 96% (94-97%) | 1,695 |
| Sonnet says serious: Qwen also says serious | 84% (81-86%) | 1,695 |
| Sonnet says opposite: Qwen says opposite | 77% (74-80%) | 1,464 |
| Sonnet says opposite: Qwen says changed or opposite | 96% (95-97%) | 1,464 |
| Random check, Sonnet says no change: Qwen says changed/opposite | 32% (29-34%) | 1,311 |
| Random check, Sonnet says no change: Qwen says serious | 2% (1-2%) | 1,311 |

In the random check, 317 of Qwen's 414 extra changes are cases Sonnet called *garbled*
(Qwen calls 317 of those 501 a change); it calls only 37 of Sonnet's 481 *same* and 60
of its 329 *reworded* a change.
Scaled up, Qwen would add about 4,100 changes to Sonnet's 11,100, but only about 220
serious ones to Sonnet's 1,730.

**Severity** (9,443 cases both call a change): the same number 52% of the time, within
one 98%. Qwen rates higher by 0.38 on average, mostly Sonnet's 1s that Qwen calls 2
(3,027). At the serious line: both say 3-4 in 1,433 cases, Sonnet alone in 200, Qwen
alone in 471.

## 4. By data set, kind and engine

| | label agreement | Sonnet change, Qwen agrees | Sonnet serious, Qwen says a change | Sonnet opposite, Qwen opposite | random: Qwen adds a change |
|---|---|---|---|---|---|
| Supreme Court | 59% (55-63%) | 88% of 1,764 | 98% of 379 | 85% of 293 | 48% of 229 |
| CORAAL | 69% (67-71%) | 89% of 3,566 | 95% of 764 | 72% of 771 | 23% of 692 |
| Earnings-22 | 73% (70-75%) | 90% of 3,389 | 95% of 287 | 83% of 139 | 39% of 257 |
| EdAcc | 75% (71-78%) | 91% of 1,707 | 96% of 265 | 81% of 261 | 32% of 133 |
| kind: meaning | 67% | 90% of 9,665 | 97% of 1,592 | 78% of 1,356 | 40% of 992 |
| kind: edits | 80% | 79% of 491 | (89) | 64% of 107 | 3% of 302 |
| kind: invented | 57% | 69% of 166 | (1) | (1) | (16) |
| Parakeet | 64% | 91% of 3,755 | 95% of 644 | 73% of 510 | 43% of 576 |
| Qwen3 | 71% | 87% of 2,328 | 95% of 509 | 77% of 467 | 22% of 325 |
| Whisper | 73% | 89% of 3,555 | 97% of 425 | 80% of 372 | 23% of 345 |

Groups under 100 are shown as a bare count. Skips (107 cases), Canary and Granite (about
450 each) agree on the label 77-82% of the time but are too small to split further; intervals for every cell
are in the script output.

The Supreme Court has the lowest agreement because Qwen seldom uses *garbled* there: a
misheard legal term such as "clear **air** review" for "clear error review" is garbled to
Sonnet and a change of meaning to Qwen. On **edits** (dialect smoothing) Qwen is the
more forgiving judge: it backs 79% of Sonnet's changes (90% on word errors) and 64% of
its reversals. Of the 107 edit reversals, 94 are an "ain't"; Qwen still calls 25 of all
107 a change, but 13 harmless, such as "ain't had none" becoming "had none", where "none"
still carries the negative.

## 5. Examples of disagreement

Drawn at random within each pattern by the script (seed fixed), then one or two kept per
pattern. Brackets mark the spot.

| Case | Reference | Engine | Sonnet | Qwen |
|---|---|---|---|---|
| f06347 scotus, Whisper | the question that received clear [error] review | clear [air] review | garbled 2: "nonsense in context" | changed 2: not a recognised legal phrase |
| f36476 coraal, Parakeet | I got you [champ.] | I got you, [chat.] | garbled 1 | changed 1 |
| f19747 scotus, Whisper | before Election Day and I [have it] notarized | I [haven't] notarized | opposite 3 | changed 2, though its reason says it "flips this to a negative" |
| f25256 coraal, Qwen3 (edits) | Case if we [ain't had none] on us | case we [had none] on us | opposite 3: reads as if they had makeup | reworded 0: "none" still carries the negation |
| f12317 edacc, Whisper | the fact that you [DO NOT] know me, you do know me | the fact that you [] know me | opposite 4 | same 1: the speaker corrects it anyway |
| f05610 coraal, Qwen3 (edits) | [She start] looking at me | [She started] looking at me | changed 1: tense moved | same 0: AAE unmarked past means the same |
| f02005 earnings22, Qwen3 (invented) | Also, credit was quite benign | [Cost] of credit was quite benign | changed 1, but the reference probably dropped it | same 0 |
| f00799 coraal, Parakeet | He's running out the [hole] | running out the [whole.] | same 1: a homophone | changed 2 |
| f08160 edacc, Parakeet | and then [DON'T] have to worry about throwing it | and then [then] have to worry | changed 1 | opposite 4: the negation is lost |
| f36586 earnings22, Qwen3 | an expiry that we [weren't] gonna have in 2023 | that we [were] going to have | opposite 3, though it says the engine fits better | opposite 0 |

## 6. Conclusions

When Sonnet says the meaning changed, a second, independent model agrees nine times in
ten (89%), and for the serious cases the site counts it agrees 96% of the time that the
meaning changed and 84% that it is serious, so the site's headline counts rest on labels
another judge mostly backs. Where the judges split, it is mostly over a name, not a
judgement: *garbled* against *changed* for a misheard word, and *changed* against
*opposite* for a lost negative; most of Sonnet's reversals that Qwen does not call
"opposite" it still calls a change. Two real splits stand out: Qwen is more forgiving of
dialect edits (it backs 79% of Sonnet's changes there, against 90% for word errors), and
Qwen finds about a third more changes than Sonnet overall, though only about 13% more
serious ones, so Sonnet's serious count looks more like a floor than an overcount. Both
judges read text, not audio, and neither knows when the reference itself is wrong (f02005,
f36586), and Qwen is a much smaller model at temperature 0, so a disagreement is a flag
for a human to listen, not proof that Sonnet is wrong. None of this covers the cases added
after 30 October, including every Nemotron case.
