# What a transcript is for, and who reads the audio

Gathered 25 Nov 2026 for the site's Transcription basics page (Noah: "we need to more explicitly say
that the purpose of transcripts is to provide a more streamlined reading material of a proceeding
without sitting through its entirety ... comparing transcripts and audio isn't something most
transcript consumers actually do"). Found by a research agent; each quote was copied from the page it
fetched, and most were checked against the raw page text. Tags as in
`true-and-accurate-transcripts/report.md`: *(type; status)*.

**No official source says that people read transcripts instead of listening.** That point rests on
the items below (the record on appeal is the transcript, not the audio; AI tools summarize the
transcript) and is the author's observation, to be presented as such.

## Federal

- **28 U.S.C. § 753(b)** (statute; verified). "Each session of the court and every other proceeding
  designated by rule or order of the court or by one of the judges shall be recorded verbatim by
  shorthand, mechanical means, electronic sound recording, or any other method ..." and "The transcript
  in any case certified by the reporter or other individual designated to produce the record shall be
  deemed prima facie a correct statement of the testimony taken and proceedings had. No transcripts of
  the proceedings of the court shall be considered as official except those made from the records
  certified by the reporter ..." https://www.law.cornell.edu/uscode/text/28/753
- **uscourts.gov, Federal Court Reporting Program** (official guidance; verified; updated 1 Oct 2024).
  "Federal court reporters record proceedings and produce transcripts of court proceedings." "One of the
  primary responsibilities of the court reporter is to provide a written transcript of court proceedings
  upon the request of a party or order of court." After 90 days a filed transcript is available "for
  download from the court's CM/ECF system through the judiciary's PACER system."
  https://www.uscourts.gov/court-programs/federal-court-reporting-program
- **Guide to Judiciary Policy, Vol. 6** (judiciary policy; verified with pdftotext).
  https://uscourts.gov/file/2854/download
  - § 110: "This volume provides policy guidance on the use of court reporting and electronic sound
    recording (ESR) methods in keeping the record in applicable federal court proceedings."
  - § 460.10: "It is the responsibility of the courts to take the official record of court proceedings,
    and that statutory responsibility cannot be delegated to a party, an attorney, or a court reporting
    service hired by a party or attorney."
  - § 320.50.40(b)(1), on the unedited realtime draft: "The realtime translation may contain errors,
    some of which could change the accuracy or meaning of the testimony."
  - § 320.50.50, sample disclaimer: "The realtime translation may not be relied upon for purposes of
    verbatim citation of the record or used for any purpose that requires a certified transcript of a
    proceeding."
- **Fed. R. App. P. 10(a)** (court rule; verified). "The following items constitute the record on
  appeal: (1) the original papers and exhibits filed in the district court; (2) the transcript of
  proceedings, if any; and (3) a certified copy of the docket entries prepared by the district clerk."
  The audio is not in the list. 10(b)(2): an appellant arguing a finding is unsupported "must include in
  the record a transcript of all evidence relevant to that finding or conclusion."
  https://www.law.cornell.edu/rules/frap/rule_10
- **U.S. Supreme Court** (official guidance; verified).
  - "An audio feed of the argument is live-streamed on the Court's website, and the Court posts the
    audio later in the day. On the afternoon of each argument, the Court posts transcripts of that day's
    arguments." https://www.supremecourt.gov/oral_arguments/oral_arguments.aspx
  - "Heritage Reporting Corporation provides the oral argument transcripts that are posted on this
    website on the same day an argument is heard by the Supreme Court. Same-day transcripts are
    considered official but subject to final review."
    https://www.supremecourt.gov/oral_arguments/argument_transcript/2025
  - "The Court began audio recording oral arguments in 1955." "Prior to the 2010 Term, the recordings
    from one Term of Court were not available until the beginning of the next Term."
    https://www.supremecourt.gov/oral_arguments/argument_audio/2025

## New York

- **22 NYCRR § 108.1(b)** (court rule; verified on the LII copy; nycourts.gov blocked the agent).
  "the term transcript shall mean a transcription of the stenographic minutes taken by one or more court
  reporters, constituting a complete record of all court proceedings in a case."
  https://www.law.cornell.edu/regulations/new-york/22-NYCRR-108.1
- **Judiciary Law §§ 300, 302** (statute; second-hand: seen only through the fetch tool). § 300: the
  stenographer shall "furnish a certified transcript of the whole or any part of his minutes ... to any
  party to the action requiring the same." § 302(2) names the district attorney, the attorney general,
  the trial judge and "any appellate court or judge thereof" as users. About duties and fees, not purpose.
  https://www.nysenate.gov/legislation/laws/JUD/300
- **CPLR 5526** (court rule; second-hand). The record on appeal from a final judgment "shall consist of
  the notice of appeal, the judgment-roll, the corrected transcript of the proceedings ... any relevant
  exhibits ..." https://www.nysenate.gov/legislation/laws/CVP/5526
- **NY UCS Interim Policy on the Use of Artificial Intelligence**, effective October 2025 (official
  guidance; verified on the Ohio Supreme Court's copy, since nycourts.gov blocked the agent). § III.B:
  "Generative AI can also be used to summarize lengthy documents or large datasets ..." and "if such a
  condensed version is to be submitted to and relied upon by other UCS personnel, or released to the
  public, the contents of the AI-generated product must be checked against the original material to
  ensure accuracy." It does not mention transcripts.
  https://www.supremecourt.ohio.gov/docs/JCS/courtSvcs/AI/25-10NYSPolicy.pdf

## AI summaries of transcripts

- **Debevoise & Plimpton, "AI Use Cases for Lawyers, Part 2"**, 22 Sep 2025 (practitioner guidance;
  verified). They "used NotebookLM and Gamma to transcribe a recent 30-minute Second Circuit oral
  argument and then create a two-page written summary, a "podcast"-style audio summary, and a PowerPoint
  presentation—all in under nine minutes." "Many of the courts publish audio recordings of the arguments
  on their websites, but no transcripts." "We haven't thoroughly QC'ed the accuracy of these summaries,
  and we did notice a few typographical errors in the transcript—e.g., "a stoppple" instead of the legal
  term "estoppel"."
  https://www.debevoise.com/insights/publications/2025/09/ai-use-cases-for-lawyers-part-2-from-audio-of-a
- **LexisNexis, CaseMap+ AI**, 3 Apr 2025 (vendor claim; verified). "A 300-page deposition transcript
  that might typically require 3-5 days of manual review can be effectively summarized in as few as five
  minutes, with the most salient points highlighted for attorney consideration."
  https://www.lexisnexis.com/community/insights/legal/b/product-features/posts/new-summarization-features-in-casemap-ai-produces-transcript-and-document-summaries-in-minutes
- **Thomson Reuters, CoCounsel**, 31 Aug 2023 (vendor claim; verified). "For long documents, such as
  voluminous transcripts, CoCounsel prepares reports that provide summaries for specific page ranges ..."
  https://legal.thomsonreuters.com/blog/4-steps-to-acing-your-next-deposition-using-ai/
- **ABA Journal, Nicole Black**, 20 Sep 2024 (press; verified). "Using AI-driven algorithms, this
  technology reduces the time required to review deposition transcripts and extract essential insights."
  https://www.abajournal.com/columns/article/ai-in-litigation-streamlining-deposition-summarization-and-analysis

Not usable: the CoCounsel "Summarize" help page (not found); ABA Formal Opinion 512 (not opened, and no
sign it mentions transcripts).
