# Only one can be right, or more than one? A first look (24 Nov 2026)

Noah's question: have we found the most interesting findings about human against ASR, and court
reporter against other transcribers? He wants spots where only one version can be right (can /
can't) told apart from spots where several could be, which need a human's opinion.

**Exploratory, not a result.** Quick scripts in `scripts/` over the line-ups (730 recordings,
6.2 million reference words); they write to the current folder. Text only: nothing here was heard
except Noah's 77 answers. "All engines" means every engine in the data set's line-up wrote the
same thing. Not on the site.

## 1. The Supreme Court's two reporting firms

Per 100,000 record words, where every engine agrees against the record (95% range, resampling
recordings; "quote/unquote" left out of the first column):

| Record by | Words left out | Swaps | Left-out passages of 3+ words |
|---|---|---|---|
| Alderson, OT2010 (77 arguments) | 167 (145-189) | 303 (278-330) | 34 (4.4) |
| Heritage, OT2017/21/25 (181) | 35 (32-38) | 161 (150-173) | 1 (0.04) |
| EdAcc (76) | 93 (75-114) | 321 (291-351) | 7 (2.3) |
| CORAAL (271) | 118 (111-125) | 354 (335-372) | 19 (1.2) |
| Earnings-22, Rev (125) | 328 (290-365) | 831 (771-898) | 235 (23.9) |

- Not audio quality on its own: each engine's own lone swaps change by about 10-30% between OT2010
  and later terms, the record's by 1.9 times (swaps) and 3-4 times (words left out). Whisper's lone
  added words are the exception (106 against 26-33), not looked at.
- Not OCR: all the PDFs hold real text (no page images) and read as our data does where checked.
- Not the "subject to final review" version: OT2025's PDFs (57 of 58) carry that line and are as clean.
- **Firm and date are the same thing here.** The firm changed between OT2016 and OT2017; we have the
  audio and PDFs of OT2011-OT2016 but have not transcribed them. Transcribing OT2016 (64 arguments,
  local engines) compares neighbouring terms. How either firm makes its transcripts (steno, voice,
  editing against audio) is not established.
- **Answered 26 Nov: the firm, not the date.** OT2016 transcribed (Qwen3, Whisper W1, Parakeet,
  each in its own folder; 15-797's missing Qwen3 chunk re-decoded). Every term lined up with the
  same three engines (`scripts/an8_ot2016.py`, `an8_ot2016.csv`), so the figures are a little
  higher than the four-engine ones above. Per 100,000 record words, where all three engines agree
  against the record (95% range, resampling recordings):

  | Term | Firm | Words left out | Swaps | Left-out passages of 3+ words |
  |---|---|---|---|---|
  | OT2010 | Alderson | 183 (161-206) | 353 (326-382) | 5.4 (42) |
  | **OT2016** | **Alderson** | **155 (134-178)** | **396 (368-426)** | **3.4 (23)** |
  | **OT2017** | **Heritage** | **43 (35-52)** | **198 (183-214)** | **0 (0)** |
  | OT2021 | Heritage | 35 (30-40) | 185 (168-204) | 0 (0) |
  | OT2025 | Heritage | 43 (39-47) | 223 (199-247) | 0.1 (1) |

  Neighbouring terms, a year apart: 3.6 times as many words left out and twice the swaps under
  Alderson, and the ranges don't touch. OT2016 sits with OT2010, six years earlier, not with OT2017.
  The audio is not the difference: Qwen3 scores about the same on both terms (4.79% and 4.46%
  WER on the leaderboard rule, which counts the record's own errors too). How either firm makes its
  transcripts is still not established.
- Part of "2010 is the hardest term for every engine" (numbers-pack R3) is then the record.
- Crossing data sets mixes the transcriber with the speech (accents, dialect, crosstalk) and style.

## 2. Can / can't

Where every engine wrote can or cannot there (20,292 places): all agree 99.0%. Any disagreement:
Supreme Court 0.53% (65 of 12,174), CORAAL 1.6%, EdAcc 4.2%, Earnings-22 0.5%. Supreme Court, record
alone against all engines: 13, and 10 of them have "can" in the record. 9 of the 13 are OT2010
(24% of the words).
- **09-751 (Snyder v. Phelps), 38:01:** record "Yes, I can imagine, Mr. Chief Justice"; every engine
  "can't imagine". The Chief Justice asked: "I'm sorry -- can or cannot?" "I can." "You can." "I can
  imagine that there could be a circumstance, a hypothetical". So the sound was unclear in the room,
  and the next few seconds settle what she meant: "can", the record's word. **Corrected 24 Nov:** the
  first version of this note stopped at the question and made it look undecidable.
- **09-1498, 57:07:** record "Zedner [held] that defendants can prospectively waive"; engines
  "can't". The holding itself is checkable (Zedner v. United States, 2006).
- **10-174, 3:14:** record "the cause of action can proceed", said by counsel arguing that it should
  not; engines "can't".
- **25-365, 25:11:** "Congress can dictate" (record, Parakeet) / "can't" (three engines).

## 3. Settled by the sentence, without the audio

- 25-5, 14:05: record "whether you got here illegally or illegally"; engines "legally or illegally".
- 21A244, 47:21: record "their legal action ... If the Court considers it illegal"; engines "illegal action".
- 09-1454, 13:42: record "selling drugs ... involved in legal activity"; engines "illegal".
- 4446796, 7:24: record margin "increased from 17.8 to 16.7 percent"; engines "decreased".
- 4483589, 9:46: record Google Cloud a highlight "in 2001"; engines "2021". 4466607, 1:45: "2021" / "2020".

## 4. Only one can be right, and the audio still does not say

Noah's blind answers on negation spots: 7 of 29 "the audio fits both" (24%, range 12-42%), 1 not
audible. Record alone (18): record wrong 10, right 2, ambiguous 5, same 1. One engine alone (11):
engine wrong 7, engine right 1, ambiguous 2, inaudible 1. Small; 118 of 195 left.

**Context often settles what the sound does not (24 Nov, after Noah: more context than the clip, even
the longer one, might settle some).** "Ambiguous" on that page means the *sound* fits either, so the
24% is not a rate of undecidable spots. Claude read 45 seconds of record either side of the 20 spots
Noah marked ambiguous. 11 of the 20 turn on a negation (the 7 above and 4 disputed cards):
- **Context looks decisive: 8, all for the record.** w116, w133, w143, w096, w107 (the sentence, or the
  question it answers), w117 (Justice Sotomayor says it again 2 s later), w098 (the next sentence, 9 s
  later), w097 (an outside fact: OSHA is in the Labor Department; Noah's own note leaned to a stutter).
- Leans to the record: 2 (w179, w188). Unsettled: 1 (w135).
- The deciding words were inside the local long clip (7 s either side) for 6 of the 8. Of the other
  9 ambiguous spots, one was settled beyond any clip: w065 "bricking" / "breaking", where the speaker
  said 26 s earlier that he studied "brick masonry".
Not blind: Claude read the record's own words, and knew which version was the record's. The context
shows what was meant, which is not proof of what was said (people misspeak). To do properly: a
second question or a second, blind pass with the surrounding text.

**Did the engines use the context they had?** (24 Nov; hand-picked spots, so it happens, not how
often.) Snyder: all four wrote "can't imagine", then the Chief Justice's question and at least part
of the answer; Qwen3 (280 s pieces), Parakeet (300 s) and Nemotron (up to 55 minutes) had both in
one piece. 24-5438: those three wrote "they're now certifying", then "they've already said they're
not"; Whisper (30 s) got it right. w065: all four "breaking". To be tested properly with
`tools/context_judge.py` (`findings/context-judge/`).

## 5. Which way each side leans (all engines agree on a one-word swap)

- was/were in the record, is/are in every engine, against the reverse: Supreme Court 145/64, EdAcc
  36/10, CORAAL 130/34, Earnings-22 30/19.
- -ed in the record and not in the engines, against the reverse: Supreme Court 225/130, EdAcc 61/23;
  reversed on CORAAL (157/279) and Earnings-22 (153/205). CORAAL's records keep "say", "start" where
  engines write "said" (92/16), "started" (29/0).
- Justices' and counsel's words are left out at the same rate in the record (within a term).

## 6. Perhaps a correction by the reporter

16-784, 7:32: record "absent 546(e)"; every engine "548(e)". 546(e) is the provision being argued
about. If she said 548, the record corrected her. To listen to.
