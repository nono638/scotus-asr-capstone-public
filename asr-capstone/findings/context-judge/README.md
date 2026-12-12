# How far does the text alone settle a disputed spot? (24 Nov 2026)

**Run 24 Nov 2026: 1,560 answers, none failed, $9.24.** Noah's question: will bigger LLMs get better than people at using the whole
context of what was said? `tools/context_judge.py` asks Claude Sonnet 5.5 about the 195 listening
spots (`findings/whose-error/`), from text only, and sets its answers beside Noah's.

- It sees Qwen3's transcript with the disputed words blank, and the two versions as A and B, not
  told which is the record's. It answers A, B or cannot tell, with one sentence of reason.
- Four amounts of text: 7 s each side (the page's longer clip), 45 s (what Noah reads before his
  second answer), 3 minutes, the whole recording. The text is the same Noah sees.
- Each asked twice, A and B swapped; a pair that disagrees counts as cannot tell. 1,560 questions.
- `run` without `--send` sends nothing (the estimate beforehand was $10.29).
- `report` covers only spots Noah has finished. **Noah: don't open `answers.csv` before then.**

## First results: the 77 spots Noah had finished (by ear only), 24 Nov

Where Noah was sure by ear (49):

| Text each side | Same as Noah | Other version | Cannot tell |
|---|---|---|---|
| 7 s | 36 | 5 | 8 |
| 45 s | 38 | 5 | 6 |
| 3 minutes | 36 | 8 | 5 |
| whole recording | 36 | 6 | 7 |

- **More text did not help.** From 7 s to the whole recording, one spot gained and one lost; 10 of
  the 77 answers changed at all, 1 to the opposite version. About 73% the same as Noah, and 86-88%
  of the ones it chose on.
- By data set at 7 s: Earnings-22 12 of 12, EdAcc 3 of 4, Supreme Court 11 of 17, CORAAL 10 of 16.
  No sign that having seen Supreme Court transcripts helped.
- Negation and disputed-card spots are harder for it: 15 of 25 the same at 7 s, against 21 of 24 of the rest.
- **Where Noah could not tell (20 ambiguous, 1 inaudible)** it chose on 19 of 21 at 7 s: record 14,
  engines 5. On the 11 negation ones it chose the record every time at 7 s, 45 s and 3 minutes (10
  with the whole recording); not told which that was. Claude's own reading earlier the same day had
  8 decisive and 2 leaning to the record, but Claude and Sonnet are the same family, so that is not
  an independent check. There is no answer to score these against yet.
- **It answers for what makes sense.** "I was not a bad student. And that's why I [can / cannot]
  understand why I got whoopings": Noah by ear "can", sure; the LLM "can't" every time, because the
  context requires it. Either the speaker said "can't" without a "t" to be heard, or the LLM is
  correcting. This is the question to listen for.

Flaws: (1) the negation versions are shown as the scoring writes them ("is not it" for "isn't it"),
which the LLM called ungrammatical (w152); the same form is on Noah's page. (2) w106 and w139 are
the same place in the same recording, so 49 is really 48. (3) Sonnet thought very little: about 100
tokens a reply at medium effort, the same for 7 s and for whole recordings. So this does not show
that a bigger model, or more thinking, would not use the context.

Limits, known before running: Supreme Court transcripts are public, so the model may have seen
them in training (report by data set). 195 spots can show a large effect, not a small one. The
standard is Noah's ear, weakest on the hardest spots. The line around the blank is the record's
words, as on the page. Speaker labels come from the record. It tests context, not hearing.
