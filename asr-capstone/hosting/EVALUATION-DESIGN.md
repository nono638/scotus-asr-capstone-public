# The evaluation page: design (proposed 10 November 2026, decisions the same day)

What Noah asked for (10 November): a page where a signed-in person listens to a short
clip and says which transcript, human or machine, matches the audio best. They can say
all are wrong, several are right, or several are right but one is a little better, and
mark each wrong one as harmless or harmful. Every answer is stored with the account,
for analysis, and the account carries a hidden "verified by Noah" mark.

This replaces the one-engine-against-the-record questions on `tools/public_page/rate.html`.
The sign-in, account, admin pages and Firebase set-up (`hosting/SETUP.md`,
`hosting/AUTH-REVIEW.md`) are kept.

## Decided (Noah, 10 November)

- **Blind.** Who wrote each version is hidden while rating.
- **No feedback at the time.** Nothing is revealed on saving. The rater is told to come
  back after 24 hours, when their profile page shows a small dashboard: what they chose,
  who wrote each version, what other raters chose, and what the AI judges said.
- **Five sources:** the official record, Nemotron, Qwen3, Whisper and Parakeet.
- **No demographics.** The profile asks only: are you a court reporter? If not, are you
  a transcriptionist? (Plus the hidden "verified by Noah" mark.)
- **Targeted clips**, not random ones: spots where the transcripts or the AI judges
  disagree, or where Sonnet doubted the record.
- **Punctuation:** Noah leans against a "show punctuation" switch, for fear raters pick
  the best-punctuated version. Agreed; see below.

## Hosting: unchanged, checked again today

Cloudflare (static pages and audio, free) plus Firebase Authentication and Firestore on
the free Spark plan. Re-checked online on 10 November:

- Firebase stores passwords as salted scrypt hashes; the site never sees or stores a
  password, and everything goes over HTTPS.
- Spark needs no card and cannot charge: past a daily quota that feature just stops until
  the next day. No pausing when idle. 50,000 users a month, 1 GiB of data, 50,000 reads
  and 20,000 writes a day, 1,000 confirmation emails a day.
- Runner-up Supabase still pauses free projects after a quiet week and needs its own
  email sender. Appwrite pauses too; Clerk only does logins. Nothing newer beats Firebase.
- Cloudflare now suggests "Workers static assets" over "Pages" for new sites. Same free
  terms; either works for this site.
- The real risk is not the provider but database rules left open (the 2026 leaks of other
  apps were all that). The rules here are closed by default and get tested before
  anyone is invited.

Cost: $0, plus about $11-12 a year for a domain of your own.

## What a rater sees

**Changed 24 November 2026 (guidelines 1.3; `site-decisions.md`).** "Can't tell" is no longer an
answer for each version. "How clearly can you hear each and every word?" is asked once above the
versions, and "Could the audio fit more than one version?" once below them. The three answers for
a version are Matches the audio / Wrong, but the meaning is the same / Wrong, and the meaning
changes. The sketch and the notes below are the first design.

One "spot": a few seconds of audio where the transcripts disagree.

```
 ▶ Play (8 s)    ▶ Longer (20 s)                       Clip 14 of your set

 Judge the words against what you hear. Capitals and punctuation are hidden on purpose.

 A  so the petitioner didn't have notice of the hearing
     (✓ Right) (≈ Small slip, harmless) (✗ Wrong, changes meaning) (? Can't tell)   ☆ Best

 B  so the petitioner did have notice of the hearing
     (✓ Right) (≈ Small slip, harmless) (✗ Wrong, changes meaning) (? Can't tell)   ☆ Best

 C  so the petitioner didn't have notice of hearing
     (✓ Right) (≈ Small slip, harmless) (✗ Wrong, changes meaning) (? Can't tell)   ☆ Best

 □ The meaning here depends on punctuation (a question or a statement, where a
   sentence ends, a cut-off)      Note (optional): [______________]
 None of them is right? Type what you hear (optional): [______________________]

                         [ Save and next ]   [ Skip ]
 Saved answers are revealed on your profile 24 hours after you give them.
```

- **One row per distinct version.** Up to five sources; versions that are the same
  under the NCRA normaliser (`pipeline/scotus_asr/scoring/ncra.py`) are shown once, so a
  rater compares two to four lines. Rating identical words twice wastes time and adds
  noise. How many sources wrote each line is not shown until the reveal.
- **Each row gets one tap:** right / small harmless slip / wrong in a way that changes
  the meaning / can't tell. That covers "all wrong" (no row right), "several right"
  (more than one right) and "harmless or harmful" (the two wrong kinds).
- **"Best" star:** one tap on the row closest to the audio, or none. It is how "several
  are right but one is a little more right" is said, without a ranking screen.
- **Rows are A, B, C in a shuffled order**, different for each rater.
- **The words that differ are underlined**, so the eye finds the disagreement fast.

## Punctuation and capitals: hidden, with one tick

Every version is shown lower case, without punctuation, with hesitations ("uh", "um")
dropped and numbers written one way. No switch.

Why no switch: the record is the only version punctuated by a professional, so showing
punctuation tells the rater which line is the record. That is a give-away, as well as a
pull toward it. The question being asked is about hearing.

What is lost without it: whether something was a question, where a sentence ended, and
the record's "--" for a cut-off. Those can change meaning. The tick, "the meaning here
depends on punctuation", lets a rater say so without being shown anyone's punctuation.
Spots that collect those ticks can go into a later punctuation round, where punctuation
is shown on purpose and the give-away doesn't matter because punctuation is the question.

Other things every version is evened out on, or the record gives itself away: speaker
labels, "Mr./Mister", numbers as figures or words, CORAAL's bleep marks. The NCRA
normaliser decides which lines are the same. A readable display form (numbers as
figures, but "10:30" not the normaliser's "1030") still needs writing.

## Which spots go in: a "worth asking" score

Random clips would mostly be easy ones. Each candidate spot gets points from signals
already computed:

| Signal | Where it comes from |
|--|--|
| Sonnet doubted the record (`reference_doubt` yes: 3,437 spots; maybe: 4,545) | Sonnet meaning answers |
| Sonnet's "repair" pass said the record looks wrong (1,288 yes, 940 maybe) | Sonnet repair answers |
| Sonnet called it changed / opposite / garbled, with severity | Sonnet meaning answers |
| Sonnet and Qwen disagree on the label | Qwen answers, when its run ends |
| The engines disagree among themselves (number of distinct versions) | the line-up |
| All four engines agree with each other against the record | `findings/crowd/against-the-record.csv` |
| A big meaning distance at a low word error rate | semantic check, if built |

Then three kinds of clip in each rater's set:

- **About 80% targeted**, highest score first, each until it has three to five ratings
  (so raters can be compared with each other on the same clips).
- **About 10% ordinary** disagreements, so raters don't learn that every clip hides
  something and so the results aren't only about hard cases.
- **About 10% checks** with a known answer (spots you have verified yourself). These
  measure how careful each rater is. The rater-weighting methods in
  `literature/analysis-methods.md` (Dawid-Skene, GLAD) use exactly this.

Audio we may play: Supreme Court, EdAcc, CORAAL (not Earnings-22: its audio has no
licence).

## The 24-hour reveal and the profile dashboard

Free Firebase has no server code, so the timing is enforced by the database rules:

- An answer can be changed for 24 hours after it is first saved, then it locks.
- `reveals/<spot>` (who wrote each version, Sonnet's and Qwen's labels) and
  `tallies/<spot>` (how many raters picked each answer) can be read only by a rater
  whose own answer on that spot is more than 24 hours old. The rules check this by
  reading the rater's own answer, so it needs no server.
- Each save adds one to that spot's tally. The tally is only for the dashboard; the
  analysis uses the answers themselves.
- Other raters' choices are shown only as counts, and only once at least three others
  have answered that spot, so nobody can work out one person's answers.
- You upload the reveals once, from a script on your laptop.

The blind keeps out casual bias, not a determined cheat: the public site's recording
pages show which engine wrote what. Clips are shown without the case name or time.

## Profile

| Field | Required? | Choices |
|--|--|--|
| Display name | yes | free text, not their real name |
| Are you a court reporter? | yes | yes / no |
| If not, are you a transcriptionist? | yes, if not a court reporter | yes / no |
| Verified by Noah | hidden | set only by you, on the admin page |

"Verified by Noah" lives in its own admin-only collection, not in the profile, so a user
cannot see or set it. Email stays inside Firebase Authentication and is never copied
into the ratings data.

## What is stored for each answer

`evaluations/<user id>__<spot id>`: the spot, the order the versions were shown in,
each version's answer, the best star, the punctuation tick and note, the typed text if
any, which clip lengths were played, seconds spent, the page's guideline version, and
created/updated times. The admin page exports one CSV joining answers, profiles and the
verified mark, which pandas reads directly.

## Before anyone outside is invited

- **CUNY's HRPP.** Collecting and analysing other people's ratings is probably still
  human-subjects research, even without age and race. Dropping them makes it simpler
  and lower-risk. Building and testing it yourself is fine; ratings from other people
  wait for CUNY's answer (draft email in `midterm/drafts/email-hrpp-ratings.md`, updated
  to the two-question profile). The allowlist gate in the rules stays closed until then.
- The fixes from `hosting/AUTH-REVIEW.md` (token refresh, password length, no live
  counter, admin page reading on demand).

## Still open

1. Is the four-way answer per row (right / harmless slip / changes meaning / can't tell)
   the right set?
2. The split of targeted, ordinary and check clips (80/10/10 suggested).
