# Verbatim vs. readable: what the transcript standards say

Dec 6, 2026 · @Noah Collin

## Bottom line

Every written court standard that addresses it says misstatements, wrong dates and bad grammar are transcribed as spoken. The only cleanup those standards allow is disfluency: fillers and false starts may go, unless dropping them changes meaning.

- **Readability is sanctioned only at the disfluency level.** Correcting what a witness said ("1922" to "2022") is the specific thing NCRA's attorney guide, the federal Guide and California's reporter board say not to do.
- **ASR is not purely literal either.** Deepgram and most AssemblyAI models drop "uh" and "um" by default, and Rev's engine can output text "lightly edited for readability." Both sides clean at the same tier.
- **Across industries, clean is the default.** Rev, GoTranscript and 3Play sell clean by default and verbatim as an option; courts and broadcast captions are the main verbatim buyers. Rev's clean tier still forbids typing what the speaker meant.
- **Your "unspoken reality" view is half supported.** Reporters do polish grammar, mostly of judges and lawyers (Walker, 1990). But filler removal is written policy, and no study shows readers are unaware.
- **The real gap is content judgment.** Reporters sometimes fix substance; the standards forbid it. That makes the official transcript an edited reference, not ground truth.
- **For scoring:** sort each reporter-vs-ASR disagreement into allowed style, a reporter content edit, or a real error, and settle the bin against the audio.

## NCRA

NCRA's clearest statement on misstatements is in its guide for attorneys, not its ethics code. The code and practice guidelines say "verbatim" but never address grammar, false starts, fillers or \[sic\].

- [Making the Record: A Guide for Attorneys](https://www.ncra.org/docs/default-source/uploadedfiles/ncrf/making-the-record-booklet.pdf) (NCRA, revised July 2022): "the reporter is only the mirror that reflects what was actually said, not what was intended." The reporter "must record the false starts, the mistaken references to plaintiff instead of defendant," "inaccurate exhibit numbers and dates, and, often, the unfortunate grammatical errors." Also: "The reporter's duty is to prepare a full and accurate record of proceedings."
- [COPE Guidelines for Professional Practice](https://ncra.org/home/the-profession/NCRA-Code-of-Professional-Ethics/cope---guidelines-for-professional-practice), Section I (undated page): the reporter is "the official reporter/officer creating the verbatim record of a proceeding" and should "Prepare the record in accordance with the transcript-preparation guidelines." The page never says which guidelines, and says nothing on editing, grammar, \[sic\] or false starts.
- [Code of Professional Ethics](https://ncra.org/home/the-profession/NCRA-Code-of-Professional-Ethics) (undated): no canon uses "verbatim." The relevant ones are impartiality (1), "the appearance of impropriety" (3) and the profession's integrity (9).
- [COPE Advisory Opinion 4, Altering the Official Record](<https://www.ncra.org/home/the-profession/NCRA-Code-of-Professional-Ethics/COPE-Advisory-Opinions/group-page-(advisory-opinions)/Advisory-Opinion-4>) (1987, revised 2013): "the reporter should not make a change even if requested by the court." "If the Court wishes to make any changes, even those of a grammatical nature, it should confer with all counsel." This covers changes requested after the fact, not the reporter's own editing pass.
- [Position statements](https://www.ncra.org/home/about-ncra/leadership-and-governance/NCRA-Policies-and-Procedures/policies-and-procedures-manual---section-11---position-statements) (undated): AI "cannot replace a trained, certified, impartial human court reporter"; "Human oversight is essential to ensure accuracy, context, reliability, and ethical stewardship of the record."
- [STRONG Committee white paper on AI and ASR](https://ncra.org/docs/white-paper-ai-asr) (November 2023): "Court reporters then prepare verbatim transcripts of proceedings." It argues ASR omits misheard words, but never discusses clean verbatim, disfluencies or misstatements.
- [RPR certification](https://ncra.org/certification/registered-professional-reporter): three five-minute legs at 180, 200 and 225 wpm, "95 percent accuracy on each leg." The linked "What is an error?" sheet was not readable.

## Federal courts and the Supreme Court

The federal rule is the most explicit text anywhere: misstatements stay, fillers usually go. It governs district courts, not the Supreme Court transcripts in your data set.

- [Guide to Judiciary Policy, Vol. 6, Ch. 5, § 520.40.10](https://www.mtd.uscourts.gov/sites/mtd/files/Transcript%20Format%202020.pdf) (copy hosted by the District of Montana, no revision date): the transcript "must contain all words and other verbal expressions uttered during the course of the proceeding." Under (b)(1), "All grammatical errors, changes of thought, contractions, misstatements, and poorly constructed sentences" are "transcribed as spoken." Under (b)(2), "false starts, stutters, uhms and ahs, and other verbal tics are not normally included in transcripts," but must be transcribed "whenever their exclusion could change a statement's meaning."
- [28 U.S.C. § 753(b)](https://www.law.cornell.edu/uscode/text/28/753): proceedings "shall be recorded verbatim by shorthand, mechanical means, electronic sound recording, or any other method." The certified transcript "shall be deemed prima facie a correct statement of the testimony taken and proceedings had."
- [Supreme Court argument transcripts page](https://supremecourt.gov/oral_arguments/argument_transcript.aspx): "Heritage Reporting Corporation provides the oral argument transcripts." "Same-day transcripts are considered official but subject to final review." No published style rules for these transcripts were found.

## New York

New York has no published rule on fillers, misstatements or \[sic\]. Its statutes demand a full record, and its case law sends corrections to the parties and the judge, not the reporter.

- [Judiciary Law § 295](https://nysenate.gov/legislation/laws/JUD/295), "Complete stenographic notes to be taken" (revision 2014-09-22): the stenographer "must take full stenographic notes of the testimony and of all other proceedings in each cause tried or heard."
- [22 NYCRR Part 108](https://ww2.nycourts.gov/rules/chiefadmin/108.shtml), format and rates: sets 25 lines a page and similar layout rules. Its only content language is a transcript "constituting a complete record of all court proceedings in a case" (108.1(b)).
- [CPLR 5525(c)](https://www.nysenate.gov/legislation/laws/CVP/5525), settlement of transcript: the appellant "shall make any proposed amendments," and if "the parties cannot agree on the amendments to the transcript" it is "submitted for settlement to the judge or referee before whom the proceedings were had."
- [CPLR 3116(a)](https://www.nysenate.gov/legislation/laws/CVP/3116), depositions: "any changes in form or substance which the witness desires to make shall be entered at the end of the deposition" "with a statement of the reasons given by the witness." The witness corrects the record, with reasons on file.
- [Matter of Shannel P.](https://www.nycourts.gov/reporter/3dseries/2014/2014_50154.htm) (Fam. Ct., Queens County, Feb. 10, 2014): a verbatim record "must accurately state what was said"; "official court reporters are obligated to ensure that the notes and any transcript of the court proceedings are accurate."
- [People v Doxey](https://www.nycourts.gov/reporter/3dseries/2013/2013_23266.htm) (Muttontown Just. Ct., Aug. 6, 2013): "The Reporter's notes control," and nothing should be "added which is not in the Reporter's notes."
- [People v Bethune](https://law.justia.com/cases/new-york/court-of-appeals/2017/61.html) (Court of Appeals, June 8, 2017): parties "are entitled to have that record show the facts as they really happened at trial" and "should not be prejudiced by an error or omission of the stenographer." The trial judge is "the 'final arbiter of the record.'"
- [People v Moss](https://www.nycourts.gov/reporter/current/3dseries/2026/2026_03827.shtml) (2d Dept., June 17, 2026): the transcript was resettled to read "robber" instead of "robbery," toward the word actually spoken.
- [OCA Court Reporter Examination Orientation Guide](https://stenonymous.com/wp-content/uploads/2023/03/2023-CR_OrientationGuide.pdf) (code OCA/EDG/1/17/23; copy hosted on stenonymous.com, not nycourts.gov): the job is "reporting and preserving word-for-word accounts." Exam scoring: "No errors are counted for wrong punctuation or capitalization"; "Contractions such as: "it's" written as "it is," or "can't" written as "cannot" are not counted as errors." New York's own reporter exam already normalizes style the way ASR scoring does.

## Misstatements, \[sic\] and reporter judgment

The one source that rules on a wrong year says to write it as spoken. Reporter discretion is real, but every source that grants it limits it to form, not substance.

**Against correcting a misstated date or word**

- [Court Reporters Board of California, Procedural FAQ](https://www.courtreportersboard.ca.gov/licensees/pro_faq.pdf) (undated), p. 9: if questioning "has consistently been regarding a letter from 2008 and the attorney or the witness misspeaks and refers to it as 2009, even though you have been following and know it should be 2008, you are required to write exactly what was said, including all misspoken words or phrases." Presuming meaning means "you have crossed the line and are now interpreting the witness' answer, which is prohibited." Also p. 8: "um" "is not a word and as such does not need to be reported" unless omitting it "would create confusion."
- [Arizona Manual of Transcript Procedures](https://www.azcourts.gov/Portals/0/AZ%20TR%20Manual%20for%20Distibution_Clean.pdf) (effective July 1, 2026): misstatements are "transcribed as spoken" (§ D.1.b). Type SIC in parentheses for an "incorrect or non-existent word or phrase" (§ D.8.b). Wrong "dates, days, years, times, or exhibit numbers" against the record count as major verbatim errors (§ F.2.e).
- [Literal v Readable, A Primer on Transcribing What We Hear](https://stenonymous.com/2021/05/10/literal-v-readable-a-primer-on-transcribing-what-we-hear/) (Christopher Day, Stenonymous, May 10, 2021): names two schools, "literal verbatim and readability." On false starts: "removing most false starts will not actually change context." On a wrong word: "we must resist the urge to correct, because that actually can alter context." And: "the laws in your jurisdiction supersede my advice or opinion."

**For reporter discretion, within limits**

- [New Mexico CCR Board, Advisory Opinion 2001-1](https://ccrboard.com/page-1813861): "the court reporter should have final editing discretion before certifying the transcript." On changing "uh-huh" to "yes," "the Board does not endorse either position." It warns that "joining multiple questions for ease of reading can often have the effect of misrepresenting" the deposition.
- [Take It Out or Verbatim?](https://stenonymous.com/2017/08/31/take-it-out-or-verbatim/) (Christopher Day, Aug. 31, 2017): some customers and agencies "will demand that you take out every false start"; his own default is "Very often, my gut tells me to let it be verbatim."
- [Making the Verbatim Court Record: Mini Guide](https://nacmnet.org/wp-content/uploads/NACM_2007_VerbatimRecord_final.pdf) (National Association for Court Management, about 2007), § 6.2.3: "Should transcribers change what they hear to what the speaker believes he said but did not"? "Answers to these questions vary from one court's procedures manual to another, and, if not standardized, from one reporter/transcriber to another."

**Against the reporter as gold standard**

- [Jones, Kalbfeld, Hancock and Clark, "Testifying While Black"](https://www.cambridge.org/core/journals/language/article/abs/testifying-while-black-an-experimental-study-of-court-reporter-accuracy-in-transcription-of-african-american-english/BF02EDFAE96A5E3EB26DDF5260CC187C), *Language* 95(2), 2019. Per the [LSA release](https://www.eurekalert.org/news-releases/795002) (May 21, 2019): 27 Philadelphia reporters transcribed "82.9% of the words accurately" in everyday African American English, against a 95% certification bar. "Thirty-one percent of the transcriptions inaccurately altered the record."
- [Alger, "More Than What Meets the Ear"](https://www.law.georgetown.edu/mcrp-journal/wp-content/uploads/sites/22/2024/06/GT-GCRP210005.pdf), *Georgetown J. L. & Mod. Critical Race Persp.* 13 (2021): reporters are "expected by their audiences to "clean up" any speech that is considered ungrammatical," and "These modifications can inadvertently change AAVE speaker testimony."
- [Federal Judicial Center, A Comparative Evaluation of Stenographic and Audiotape Methods](https://www.fjc.gov/sites/default/files/2012/StenAudio.pdf) (1983): where the two transcripts differed, "the audio-based transcript matched the audiotape in 58 percent of the discrepancies" and the steno-based one in 42 percent. It also notes "Official court reporters differ about questions such as the appropriateness of correcting obvious grammatical errors."

## ASR: verbatim and clean modes

Commercial ASR defaults to the same cleanup the federal Guide allows: fillers out, words kept. No engine documents a mode that corrects what a speaker said.

| Engine or source | Default | What it says |
| --- | --- | --- |
| [Deepgram, filler words post](https://deepgram.com/learn/filler-words-speech-to-text-verbatim-vs-clean-output) (Sept. 3, 2026) | `filler_words` off on Nova models | "uh" and "um" come out "for readability"; cites the federal Guide for legal use |
| [AssemblyAI docs](https://www.assemblyai.com/docs/pre-recorded-audio/filler-words) (undated) | Universal-2, 3 and 3.5 remove; STT-3.7 keeps | `disfluencies` keeps fillers, repetitions, stutters, false starts |
| [Reverb (Rev), arXiv 2410.03930](https://arxiv.org/pdf/2410.03930) (v3, Feb. 24, 2025) | User sets "verbatimicity" 0 to 1 | Verbatim includes "false starts, filler words, and laughter"; non-verbatim is "lightly edited for readability" |

- [Radford et al., Whisper](https://ar5iv.labs.arxiv.org/html/2212.04356) (2022), § 3.2: WER "penalizes all differences between the model's output and the reference transcript," including "innocuous differences in transcript style." The authors normalize before scoring, and warn this risks "overfitting to the transcription style of Whisper models."
- [McNamara et al., Style-agnostic evaluation of ASR using multiple reference transcripts](https://arxiv.org/html/2412.07937v1) (Rev, about 2024): "existing WER reports are likely significantly over-estimating the number of contentful errors." On Rev16, one engine scored 11.21 WER against a verbatim reference, 9.62 against a non-verbatim one and 5.45 with both references combined.

Whether an engine's language model would itself turn "1922" into "2022" is untested here. It is worth checking in your data, because that would be a content edit on the ASR side.

## Verbatim vs. tidied across industries

Clean is the commercial default almost everywhere; verbatim is an upcharge or a legal requirement. Rev's and 3Play's clean tiers still require keeping the speaker's meaning. Only Verbit describes clean as "correcting grammar, and sometimes paraphrasing," and none sanctions fixing what a speaker got wrong.

**Vendor tiers**

| Vendor | Default | Verbatim option | Source |
| --- | --- | --- | --- |
| Rev | Non-verbatim, "lightly edited for readability" | Add-on, "an additional $0.50 per audio minute" | [Add-ons](https://support.rev.com/hc/en-us/articles/18896072561805-Transcription-Add-Ons), [Style Guide v5](https://cf-public.rev.com/styleguide/transcription/Transcription+Style+Guide+v5.pdf) |
| GoTranscript | "Always use clean verbatim unless the client instructed to use full verbatim" | Full verbatim on request | [Training module](https://gotranscript.com/public/mastering-transcription-clean-vs-full-verbatim-and-essential-guidelines) |
| TranscribeMe | Not stated | Clean, verbatim and full verbatim tiers | [Tiers page](https://www.transcribeme.com/?p=11859) |
| 3Play Media | "Clean read" (Nov. 20, 2018) | Verbatim for scripted content | [On accuracy](https://www.3playmedia.com/blog/on-accuracy-part-i/) |
| Verbit | Clean for "general business meetings" | Full verbatim for legal (Oct. 8, 2026) | [Legal transcription](https://verbit.ai/why-verbatim-transcription-is-required-in-the-legal-industry) |

- Rev's own advice: "Unless you *need* a word-for-word transcription, you should probably use clean verbatim transcription." It places verbatim with "legal documents" and "closed captioning," and clean with "meeting notes, conferences, focus groups and classes" ([Rev](https://www.rev.com/resources/what-does-clean-verbatim-transcription-mean)).
- Rev's clean tier still says "Do not type what you think the speaker meant to say" and "You should not change the structure or meaning of the speech" ([Style Guide v5](https://cf-public.rev.com/styleguide/transcription/Transcription+Style+Guide+v5.pdf)).
- "Intelligent verbatim" is a common industry label, but Rev's pages call the tier "clean verbatim" or "non-verbatim."
- **Your claim that clean is Rev's biggest demand:** not verifiable. No Rev page found gives a sales mix. What is documented is consistent with it: clean is the standard product and verbatim costs extra.
- Verbit says legal work needs "filler words like "um," "uh," "like," and "you know."" That is stricter than the federal Guide, which leaves fillers out unless meaning depends on them.

**What each field asks for**

| Field | Typical requirement | Source |
| --- | --- | --- |
| Courts | Words and misstatements as spoken; fillers and false starts usually dropped | [Federal Guide § 520.40.10](https://www.mtd.uscourts.gov/sites/mtd/files/Transcript%20Format%202020.pdf) |
| Digital court reporting | "The verbatim record"; same content and format as steno; certification at "98 percent accurate" | [AAERT white paper](https://aaert.org/wp-content/uploads/2023/02/white_paper_nov_2016.pdf) (Nov. 2016) |
| Medical | AHDI does not endorse verbatim; edit for "accuracy and clarity" and flag gaps | [AHDI Book of Style, 4th ed.](https://ahdionline.org/wp-content/uploads/2024/04/boss4e-sampler.pdf) (2020) |
| Qualitative research | Naturalized vs. denaturalized, chosen by research question | [Oliver, Serovich and Mason](https://pmc.ncbi.nlm.nih.gov/articles/PMC1400594), *Social Forces* 84(2), 2005 |
| Broadcast captions | Match spoken words, "without paraphrasing" except for time | [47 CFR 79.1(j)(2)(i)](https://www.law.cornell.edu/cfr/text/47/79.1) |
| Educational captions | "Editing is often essential" for reading speed | [DCMP Captioning Key](https://dcmp.org/learn/captioningkey/601) |
| Business | Clean or non-verbatim | Rev and Verbit, above |

- AHDI defines medical verbatim as "exactly as dictated," "including dictation errors and syntax errors, but without superfluous artifacts and fillers such as uh and um." Medical is the one field whose standard openly prefers edited text.
- The FCC rule keeps errors: "If slang or grammatical errors are intentionally used in a program's dialogue, they shall be mirrored in the captions."
- DCMP says quoted persons, well-known speakers, published works and lyrics "must be captioned verbatim."
- Oliver and colleagues define naturalism as "every utterance is transcribed in as much detail as possible" and denaturalism as removing "idiosyncratic elements of speech (e.g., stutters, pauses, nonverbals, involuntary vocalizations)." They warn denaturalized data can be "white-washed."

## Do readers know court transcripts are tidied?

The evidence that reporters tidy is solid but old; the evidence that readers don't realize it is indirect. At the filler level the tidying is written policy, so it isn't unspoken.

**Supports your view**

- Walker's study of reporters, as summarized by [Moore, Brodsky and Sams, "The Hidden Lives of Court Reporters"](https://thejuryexpert.com/2016/12/the-hidden-lives-of-court-reporters/) (*The Jury Expert*, Dec. 16, 2016): reporters reported "polishing judges' and lawyers' grammatical usage approximately 82% of the time." "expert witnesses' grammar was usually corrected 36% of the time," lay witnesses' 18%. Original: [Walker, "Language at Work in the Law"](https://link.springer.com/doi/10.1007/978-1-4899-3719-3_7), in Levi and Walker (eds.), *Language in the Judicial Process* (Springer, 1990).
- [Bucholtz, "The politics of transcription"](https://escholarship.org/content/qt6581373n/qt6581373n.pdf), *Journal of Pragmatics* 32(10), 2000, summarizing Walker: "court reporter transcripts standardize the speech of judges and attorneys, but not that of lay witnesses and others lacking institutional prestige."
- The same book's summary calls reporters and interpreters "two essential yet virtually invisible participants" ([NCJRS abstract](https://www.ncjrs.gov/App/Publications/abstract.aspx?ID=134967)).
- [Haworth, "Tapes, transcripts and trials"](https://journals.sagepub.com/doi/10.1177/1365712718798656), *Int'l J. of Evidence & Proof* 22(4), 2018: the legal system "treats all the different versions as unproblematic 'copies' of the original," with "no recognition within the criminal justice system that this process causes the data to be transformed." This is about UK police interview records, not court reporters.
- NCRA's guide tells attorneys the reporter records "the unfortunate grammatical errors" ([Making the Record](https://www.ncra.org/docs/default-source/uploadedfiles/ncrf/making-the-record-booklet.pdf)). If reporters polish grammar, readers are told the opposite of what happens.

**Cuts against it**

- Filler and false-start removal is published in the federal Guide, California's FAQ and Arizona's manual. Any reader who looks can find it.
- Walker's figures appear to be reporters' own survey answers from the 1980s (her dissertation was 1985). They show grammar polishing, mostly of judges and lawyers, not silent fixes to witness facts. Polishing the powerful more than witnesses is a fairness problem, not a readability benefit.
- Readers have correction channels: deposition witnesses review and change transcripts with stated reasons ([CPLR 3116(a)](https://www.nysenate.gov/legislation/laws/CVP/3116)), and parties settle trial transcripts ([CPLR 5525(c)](https://www.nysenate.gov/legislation/laws/CVP/5525)).
- The profession debates editing openly (Stenonymous, the New Mexico board, NACM), so inside the field it is not unspoken.
- No survey of judges, lawyers or appellate readers on whether they know transcripts are edited was found. That is the missing evidence for your claim.

## What it means for scoring reporter vs. ASR disagreements

The official transcript is a reference with a known style and some unknown edits, not ground truth. Score disagreements against the audio, in three bins.

1. **Style the standards allow.** Fillers, false starts, stutters, contractions, punctuation, number format. Don't count these as errors on either side. New York's own reporter exam and California's grading already ignore contractions, and Whisper's normalizer does the same.
2. **Reporter content edits.** A misstatement silently corrected, grammar fixed, a wrong date made right. By the written standard the reporter deviated, so an engine that wrote what was said is correct. Log these as "reference edits," not ASR errors.
3. **Real errors on either side.** A changed word, number, negation or speaker. These are what the severity scale should rank.

- You can't sort bins 2 and 3 from text alone; it takes listening. That matches the midterm's stated limit that flagged cases haven't been heard yet.
- Rev's multireference method (a verbatim and a clean reference, scoring only spans both agree on) is a published way to separate bin 1 from the rest.
- A fairer framing for the paper than "reporters aim for readability, ASR doesn't": both produce a cleaned record at the filler level. Reporters may also make content judgments the standards prohibit, and engines may make substitutions from language-model priors. Judge both against the audio, not against each other.
- Your "1922" example is a bin 2 case. Under every written standard found, the faithful transcript reads "1922," with (sic) where a manual calls for it.

## Gaps

These were not verified and should not be cited as checked.

- No New York rule, UCS manual or New York association guidance on fillers, misstatements or \[sic\] was found. The OCA exam guide came from a copy on stenonymous.com, not nycourts.gov.
- NCRA's "transcript-preparation guidelines" (named in the COPE guidelines) and its "RPR - What is an error?" sheet were not located or read. No *Journal of Court Reporting* article on misstatements or \[sic\] turned up.
- The federal Guide was read from a district court's hosted copy with no revision date.
- No style rules for Supreme Court transcripts (Heritage Reporting) were found. Your SCOTUS references may follow conventions not covered here.
- Jones et al.'s 82.9% figure comes from the LSA press release; the full article was paywalled. Walker's 82%, 36% and 18% figures are from a 2016 secondary summary, not the 1990 chapter itself.
- No published sales mix for Rev's clean vs. verbatim orders exists that I could find.
- No survey of judges or lawyers on whether they know transcripts are edited was found.
- Morson's English Guide for Court Reporters was not checked.

Pages were read on Dec. 6, 2026, some from cached copies made between September and December 2026. Each source is linked where it is quoted.
