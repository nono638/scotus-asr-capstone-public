# CUNY SPS, Fall 2026: the ASR capstone

Noah Collin's coursework for the Fall 2026 semester of the MS in Data Science at CUNY SPS.
Nearly all of it is one project, the DATA 698 capstone, in [`asr-capstone/`](asr-capstone/).

## The capstone in one paragraph

**Is machine transcription ready to replace a certified verbatim record?** Automatic speech
recognition (ASR) is being sold into courtrooms on the strength of benchmark scores. This
project runs current open speech recognition engines over Supreme Court oral argument, the
one large public body of hard, real speech that comes with a certified reporter's
transcript, and over three other public data sets. It compares what the engines wrote with
the human transcript, and asks not only how many words differ but what kinds of error they
are and how much they change what was said. The author has worked as a court reporter for
fifteen years; `asr-capstone/project-overview.md` says how that shapes the work and how its
risk of bias is handled.

## Where to start

| If you want | Go to |
|---|---|
| The findings, with audio, in a browser | https://asrproject2026.pages.dev |
| The question, the data and the scope | [`asr-capstone/project-overview.md`](asr-capstone/project-overview.md) |
| A map of the code, the results and the notes, with a reading order for a first visit | [`asr-capstone/README.md`](asr-capstone/README.md) |
| The write-ups with their tables and charts | [`asr-capstone/notebooks/`](asr-capstone/notebooks/README.md) |
| The plan of each hypothesis test, written before the data were counted | [`asr-capstone/hypothesis-tests.md`](asr-capstone/hypothesis-tests.md) |
| Where the work stands today | [`asr-capstone/WHERE-I-LEFT-OFF.md`](asr-capstone/WHERE-I-LEFT-OFF.md) |
| To run it yourself | [`README-setup.md`](README-setup.md), then [`asr-capstone/pipeline/README.md`](asr-capstone/pipeline/README.md) |

## What is at this level

| File or folder | What it is |
|---|---|
| `asr-capstone/` | The project. |
| `README-setup.md`, `setup.ps1`, `freeze.ps1` | How to build the Python environment on a laptop, and the two scripts that do it. |
| `requirements.txt`, `requirements.lock.txt` | The packages, and the exact versions both laptops install. |
| `CLAUDE.md`, `.claude/` | Standing instructions and settings for Claude Code, the AI coding assistant used in this project. |
| `LICENSE`, `DATA-LICENSE.md` | The code is under the MIT licence. `DATA-LICENSE.md` says what covers the text, the tables and each data set. |
| `entropy_scratch.ipynb` | A small scratch notebook on entropy, from September. Not part of the capstone. |
| `MOVING-OFF-DROPBOX.md` | A pointer to a finished housekeeping plan that now lives elsewhere. |

The audio, the model weights and the full transcription runs are not in the repository:
they are large and can be downloaded or made again. `.gitignore` says what is left out and
why.

## AI help

Much of the code and many of the notes here were written with Claude Code, an AI coding
assistant, under the author's direction. That is disclosed, not hidden: the capstone paper
carries a statement of what AI tools did.
