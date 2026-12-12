# Parakeet writes a speaker's name nobody said: "Trevor Burrus" (6 Dec 2026)

Noah asked, on seeing two Parakeet insertion cards on the Supreme Court page, whether they are
the engine's doing or ours: "I'm kind of wondering if this has something to do with where we
chopped up the audio ... I just want to make sure that these errors are not the result of our
code." The two cards: "Trevor Burrus" in Shoop v. Twyford (21-511, 20:14) and "the United
States." in American Hospital Assn v. Becerra (20-1114, 38:41).

**In short:** the words come from the model. Our seams, our re-reading of blank stretches and
our patched decoder are not the cause, and an independent implementation writes the same words.
Which moments get them depends on where a piece of audio starts, but how often they come does
not much. "Trevor Burrus" is no one-off: Parakeet wrote it 724 times in 202 of the 258 Supreme
Court recordings.

Everything here was run by Claude on 6 Dec 2026. The scripts are in this folder as they were
run (they began as scratch files, so their paths are this laptop's). **Nothing was checked by
ear** except that Noah has heard the "United States" card.

## What was checked

| Question | Check | Result |
|---|---|---|
| Is it at a seam between pieces? | Distance to the nearest seam (pieces of 300 s, 8 s shared) | 18 s and 42 s away. Over all recordings 28 of 724 names (4%) are within 4 s of a seam; about 3% would be by chance |
| Did our re-reading of blank stretches add it? | The first run, before either re-read existed (`run-scotus250-parakeet`) | Both insertions are already there, word for word |
| Is it our decoder patch, half precision or the graphics card? | transformers' own `ParakeetForTDT`, float32, on the processor, on the exact 300 s piece the run used | Both insertions, word for word (809 words) |
| Is it the transformers port of the model? | `onnx-asr` 0.12.0 (an ONNX export of NVIDIA's NeMo checkpoint, with its own TDT decoder), same piece | The same 809 words, the name twice in the same places; "the United States." too |
| Does it depend on where the piece starts? | The same moments in other pieces: 300 s shifted, 180, 120, 60 s, and short cuts of 10 to 100 s | **Yes.** Neither insertion appears at those two moments in any other piece tried, in either implementation |
| Does a different cut or a shorter piece change how often? | One whole recording (20-1029, 97 minutes) at four settings, transformers' own class, float32, no re-reads | "Burrus" 18 times as the project ran it (the saved run also has 18); 16 with every seam moved 100 s; 8 at 120 s; 13 at 60 s |

NVIDIA's own NeMo toolkit was not run (it does not install on Python 3.14).

## How often, and where

Counted in the transcripts the site uses (`burrus_count.py`):

| Run | Recordings | Hours | "Burrus" | Recordings with it | An hour |
|---|---|---|---|---|---|
| Supreme Court, the 258 (`run-scotus250-parakeet-guarded`) | 258 | 310 | 724 | 202 | 2.3 |
| October Term 2016 | 64 | 63 | 161 | 53 | 2.5 |
| October Term 2018 | 71 | 71 | 190 | 52 | 2.7 |
| CORAAL, EdAcc, Earnings-22 (every Parakeet file under `D:/asr-corpora`) | | | 0 | 0 | 0 |

- 63% come right after a word ending in a full stop, question mark or exclamation mark.
- 99% of the "Burrus" words are stamped with no length: the decoder wrote them without moving
  on in the audio.
- The forms: "Trevor Burrus, Jr." (330), "Trevor Burrus, Jr.:" with a colon (73), "Trevor
  Burrus." (74), and others.
- "Aaron Powell" is written the same way: 31 times in 23 recordings.

## What it probably is

A speaker label: a name printed the way a transcript prints who is talking, written where one
speaker hands over to the next. The project already found Whisper doing this ("JUSTICE KAGAN.",
"CHAIRMAN BERNANKE.", `../README.md`). **The likely source is transcripts with speaker labels
in Parakeet's training data. Nothing here proves that.** Claude recalls Trevor Burrus and
Aaron Powell as co-hosts of a podcast on law and politics; that was not looked up.

"The United States." is a different thing: the speaker broke off ("given to a hospital in --
in the price") and Parakeet finished the phrase with likely words. A transducer can do both. Its
decoder remembers the words written so far and predicts the next, and it may write several word
pieces on one frame of audio.

## Other people's transcripts have the same stray names (6 Dec, evening)

Noah asked whether this is "a training defect that really no one else has encountered, or ... an
implementation defect on our part". Claude searched the web for the exact forms Parakeet writes.
**The same names turn up in automatic transcripts of podcasts that have nothing to do with either
man**, in the same forms and the same places (the end of one speaker's turn, the start of the
next). So it is not our code. Other people have met it; as far as five searches can tell, nobody
has written it up.

Read by a helper that fetched each page (counts are its reading, some approximate):

| Page (show) | Real speakers | Stray names |
|---|---|---|
| learn.mit.edu, "Decarbonizing energy: The government's role" (MIT energy podcast, Oct 2024) | Rob Stoner, Kara Miller, Ernest Moniz | "Trevor Burrus, Jr." about 20 to 25 times; "Aaron Powell" about 4; "Aaron Ross Powell" about 2 |
| learn.mit.edu, "Making the case for climate optimism" (same show) | Rob Stoner, Kara Miller | "Trevor Burrus, Jr." more than 10; "Aaron Powell", "Aaron Ross Powell" several |
| talkingrealmoney.com, "Older and More Aggressive?" (Jun 2026) | Don McDonald, Tom Cock | "Trevor Burrus, Jr." 9; "Aaron Powell" 1 |
| ironwoodregistrations.com, "Compliance Risks of Online Fundraising Platforms" (Jun 2026) | two unnamed speakers | "Trevor Burrus, Jr." 3; "Aaron Powell" 9 |
| buzzsprout.com/1293578/19031876 (Until All Have Heard) | Wayne Shepherd, Ed Cannon and two guests | "Trevor Burrus, Jr." 7; "Aaron Powell, Jr.", "Aaron Ross Powell" 1 each |
| breakinggreen.buzzsprout.com, "Armageddon Briefings" (Mar 2026) | Steve Taylor, Jonathan Larsen | "Trevor Burrus, Jr." 6; "Aaron Powell" and "Aaron Ross Powell" about 16 |
| uplinkpod.com, "Reinventing the Internet" (Nov 2025) | Michael Reid, Martin Bosshardt | "Trevor Burrus, Jr." 4 |
| buzzsprout.com/2211992/18042012 (Founders Forum) | Marc Bernstein, Malcolm Allison Hairston | "Trevor Burrus, Jr." 1 |
| starkeysoundbites.buzzsprout.com, episode 73 (Aug 2024) | Dave Fabry, Doug Beck | "Trevor Burrus, Jr." 1 |
| audioscrape.com, Freakonomics Radio "Is a Museum Just a Trophy Case? (Update)" | Stephen Dubner and guests | "Trevor Burrus, Jr.:" 1 in the four minutes shown without signing in |

A search for both names with "SPEAKER_00" listed more pages of the same kind (other Buzzsprout
shows, two iHeart pages, a third MIT episode). Those were not opened.

**None of these pages names the engine that made its transcript.** Most are hosted by Buzzsprout,
whose help pages say only "an advanced transcription engine". So this shows the defect is out in
the world, not that those transcripts were made with Parakeet. It could be Parakeet, an older
Parakeet, or another model taught on the same recordings.

Only Parakeet does it among the project's engines (`names_by_engine.py`, the 258 Supreme Court
recordings): "Burrus" 724 times, "Aaron Powell" or "Aaron Ross Powell" 37 times in 28 recordings
(16 of them "Aaron Ross Powell"); Whisper, Qwen3 and Nemotron 0 of each. (The 31 above counted
only the two-word form.)

Where the names come from: Trevor Burrus and Aaron Ross Powell hosted *Free Thoughts*, a podcast
from libertarianism.org (the Cato Institute) for about eight years and 400 episodes, and its
pages carry transcripts (search results; the site refused the one page Claude tried to read, so
how its transcripts label a speaker was not seen). NVIDIA's model card says Parakeet v3 was
taught on Granary (about 660,000 hours whose transcripts were written by other models) and on
NeMo ASR Set 3.0, with YouTube-Commons and YODAS, two collections of YouTube audio, named in it.
That a labelled copy of the podcast is in there is a guess that fits; nobody has shown it.
Burrus edited the Cato Supreme Court Review and the show often talked about the Court, which
may be why Supreme Court audio draws the name out and the other three data sets do not. Also a
guess.

Sources: the pages above;
[Parakeet v3 model card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3);
[NVIDIA's report on Canary-1B-v2 and Parakeet-TDT-0.6B-v3](https://arxiv.org/abs/2509.14128);
[Free Thoughts episode list](https://www.libertarianism.org/podcasts/free-thoughts);
[Buzzsprout on Cohost AI](https://www.buzzsprout.com/help/189-cohost-ai).

## What this does not show

- That nobody has reported it. Five web searches by Claude and one by Noah found no report, no
  forum thread and no issue; NeMo's issue list and the model's discussion pages were not read
  one by one.
- Which engine made the other people's transcripts.
- That shorter pieces would cure it. One recording, four settings: 18, 16, 8, 13.
- Anything about NeMo itself.
- Why the Supreme Court and not the other three data sets.

## What follows for the project (none of it done)

1. The rule that spots speaker labels (`LABEL` in `tools/find_invented_words.py`: capitals, or
   a trailing colon) misses "Trevor Burrus" and "Aaron Powell". Parakeet's insertions on the
   Supreme Court include about 2.3 of them an hour, counted as invented words.
   (Checked on 8 Dec against `../candidates.csv`: only 2 of the "Burrus" names sit on a quiet
   stretch, so only those 2 are in the quiet list and 1, 21-511, among the real cases in
   `findings/failures/invented/`. The rest are in neither list, so "counted as invented
   words" holds only for those 2.)
2. The "Trevor Burrus" card is typed "insertion" with the caption "a man who has no part in
   this argument". It could say it is a speaker label the model learned.
3. Any count should say "Parakeet as we ran it, in pieces of 300 seconds".
4. NVIDIA could be told. Only as a draft for Noah to post.

## Files

| File | What |
|---|---|
| `parakeet_spots.py` | the two moments in each version of the run, and the seams |
| `burrus_count.py` | the counts above |
| `parakeet_alone.py`, `parakeet_lengths.py` | transformers' own class on cuts and pieces of several lengths |
| `parakeet_onnx.py` | the same pieces through `onnx-asr` |
| `parakeet_chunk_test.py`, `chunk-test-20-1029.json` | one whole recording at four settings, and every name it wrote |
| `names_by_engine.py`, `names-by-engine.csv` | the two names in every engine's Supreme Court transcripts and in Parakeet's transcripts of the other three data sets. Since 7 Dec the script saves its counts in the CSV, which the site's note on the engines page reads (`stray-name-*` in `tools/site_stats.py`) |

Versions: transformers 5.17.0, onnx-asr 0.12.0, onnxruntime 1.30.0, torch 2.11.0+cu128;
`nvidia/parakeet-tdt-0.6b-v3` and `istupakov/parakeet-tdt-0.6b-v3-onnx` as cached on the 5090
laptop.
