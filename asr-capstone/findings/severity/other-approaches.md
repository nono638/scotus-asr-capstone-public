# Other ways to measure how much an error matters (looked up 5 Dec 2026)

Noah asked for other ideas beside embedding distance, negation checks and an LLM judge, and
which of them run on this project's Python 3.14. **Everything about the papers below comes from
search summaries; none of the papers was opened and read.** Check a paper before citing it.

## Ideas from the literature

| Idea | What it is | Source | Use here |
|---|---|---|---|
| LLM as the judge | On HATS (people chose the better of two transcripts), the best LLMs agreed with people 92-94% of the time, word error rate 63%, semantic metrics in between | arXiv 2604.21928 | Supports the choice already made |
| HATS-en | An English set of human judgments of speech recognition errors: 1,000 sentences, two faulty transcripts each, three people's votes on the better one. On the 481 unanimous ones, word error rate agrees with people 75.5%, character error rate 86.3%; SemDist beats word error rate and ties character error rate | arXiv 2609.21663 | A human check for our measures that needs no listening by Noah. **Downloaded 6 Dec** to `D:/scotus-corpus/hats-en/`; licence and limits in `datasets/hats-en.md` (a choice between two, not a 0-4 level; read audiobooks) |
| LASER | An LLM sorts each error into no penalty, minor (0.5) or major (1); score = 1 - penalties / reference words | arXiv 2510.07437 (EMNLP 2025) | A way to turn our levels into one number that reads like word error rate |
| The NER model | The standard for live captions (Ofcom, Spain's UNE): each error is minor, standard or serious, with weights; 98% is the pass mark | Romero-Fresco and Martinez 2015 | The same idea, with a regulator behind it. **Weights confirmed 6 Dec from the authors' slides** (webs.uab.cat/act/wp-content/uploads/sites/126/2017/03/ner-3.pdf): minor 0.25 (meaning still clear), standard 0.5 (loss of information, nonsense), serious 1 (misinformation); accuracy = (N - E - R) / N x 100, target 98%. No public code is needed or was found: people apply it by hand |
| Word importance | Weight each wrong word by how much a reader needs it (ACE for caption users; Semantic-WER; EmbER) | arXiv 1712.02033, 2106.02016 | A judge-free measure between word error rate and Measure 1 |
| Entity recall | Share of names, numbers and terms the engine got right | arXiv 2609.20828, 2406.12387 | Replaces our capital-letter rule for names |
| Hybrid scores | SeMaScore (similarity times 1 - match error rate), H_eval (semantic distance plus keyword errors) | arXiv 2401.07506, 2211.01722 | Close to what we have; little new |
| Fact-checking models | MiniCheck, AlignScore, SummaC: is text B supported by text A? | arXiv 2404.10774, 2305.16739 | Aimed at the gap embedding distance leaves between levels 2, 3 and 4 |
| Phonetic distance | A French legal benchmark scored engines with a sound-based distance beside word error rate | arXiv 2408.11940 | Sound-alike swaps read naturally, so a reader misses them |
| Critical errors in medicine | Speech recognition errors split into clinically significant and not: 15% critical in an emergency-department study, 6-9% in a 2018 study of 217 notes | JAMA Netw Open 2018; Zafar 2004 | A precedent for "serious" as its own count. No such study was found for court transcripts |
| Court reporters' standard | NCRA grades skills tests against a master transcript, 95% to pass a leg | ncra.org | The basis for a second, court-standard scale. The grading guide itself was not found |

## What runs on Python 3.14 (tested 5 Dec 2026, Python 3.14.6, Windows)

Two checks. First pip's dry run with ready-built files only, which installs nothing. Then, for
what passed, a small real test with the packages in a throwaway folder outside the project (pip
`--target --no-deps`), on the processor. **Nothing was added to `.venv` or `requirements.txt`.**

| Library | For | Result |
|---|---|---|
| transformers 5.17, sentence-transformers 6.3 | any Hugging Face model | Already in the project |
| MiniCheck model (`lytang/MiniCheck-RoBERTa-large`, 1.4 GB) | fact checking | **Runs with what is installed, no new package.** The package called `minicheck` on PyPI is an unrelated tool; do not install it |
| spaCy 3.8.18 + `en_core_web_sm` | names, numbers, word classes | Runs |
| GLiNER 0.2.30 | a tagger for any labels you name (statute, court case, person) | Runs (needs sentencepiece, also fine) |
| pronouncing 0.3.0 with RapidFuzz | sound distance from the CMU dictionary | Runs |
| jellyfish, RapidFuzz | Metaphone and edit distances | Already in the project |
| wordfreq 3.1.1 | how common a word is | Runs |
| quantulum3 0.11.0 | numbers with their units | Runs |
| nltk 3.10.4 | general text tools | Runs |
| bert-score 0.3.13 | BERTScore | Runs, not recommended (below) |
| negspacy 1.1.0 | negation around names | Runs, but built for clinical notes; nothing useful on our text |
| evaluate, stanza, abydos, phonemizer | | Resolve; not tested. phonemizer also needs the espeak program installed system-wide, which this project does not do |
| panphon, epitran, g2p-en | sound features | **No:** need old packages that only come as source |
| summac | fact checking | **No:** pins old versions of sentencepiece and huggingface-hub |
| alignscore | fact checking | **No:** not on PyPI, GitHub only with old pins |
| flair | name tagging | **No:** pins old torch |
| meeteval | speaker-aware error rate | **No:** source only, needs a compiler |
| text2num | number words to digits | **No:** no ready-built file for Windows on 3.14 |

## What the small tests showed (a handful of sentences, so only a first look)

- **MiniCheck** gave the negation flip ("wasn't a question" to "was a question") 0.17 and "three
  courses" to "two courses" 0.17 and 0.06, and a dropped "uh" 0.98. It missed "intrastate" to
  "interstate" (0.96).
- **BERTScore** gave the negation flip 0.968 and the dropped "uh" 0.898: the harmless change
  scored as the bigger one. This is the weakness SeMaScore's authors describe.
- **GLiNER** tagged "section 1983" as a statute and "400 billion won" as money, and missed
  "Chevron v. NRDC" as a court case. spaCy's small model called "1983" a date.
- **pronouncing**: "intrastate" and "interstate" are 2 sounds apart of 9; "three" and "two" 3 of 3.

## What I would try first

1. MiniCheck as a new factor for the severity model. **Done 5 Dec:** it does not separate levels
   2, 3 and 4 (0.59 against embedding distance's 0.57), but it helps the model a little and can
   replace embedding distance. See the README in this folder.
2. A weighted error rate from our levels in the manner of LASER and the NER model, so there is one
   number to set beside word error rate. **Done 7 Dec:** about a fifth of the word error rate is
   left under the caption standard's weights. See "Three more checks" in the README.
3. HATS-en as a human check. **The free part was run 7 Dec** (word and character error rate,
   embedding distance, MiniCheck): our meaning scores beat word error rate and not character
   error rate. Sonnet and Qwen as judges have not been run on it.
4. spaCy or GLiNER for names and legal terms, in place of the capital-letter rule.
