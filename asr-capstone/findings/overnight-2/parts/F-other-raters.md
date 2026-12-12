# F. Other raters on the public site

> **11 December 2026, later:** part F has now been run on Noah's download. Two raters, 51 and 11
> answers, 9 clips in common, which is too few for the script to give an agreement figure. See "Part F run
> on 11 December 2026" in `findings/overnight-2/README.md`. The text below is from before the download.

## Summary

- **Not done: there is no copy of the site's ratings on this laptop.** They live only in the Firestore
  database. No export file is in the repository, in Downloads or on `D:`. So there are no counts, no
  agreement figures and no F tables. I stopped here, as the brief says to.
- **Why I did not read the database.** The audit's rules forbid network requests. The one tool that
  reads answers on its own (`tools/publish_tallies.py`, the robot account) asks on purpose for no rater
  id, so it could not tell one rater from another anyway. Any per-rater read needs Noah's admin sign-in.
- **What Noah needs to do** is below: one download from the admin page, then one command. The script is
  written and tested on made-up data.
- **Holds.** The paper and record make no claim from other raters' answers today, and nothing should be
  added until this is run.
- **Caution to carry into any later text.** The rating queue was not random. Cards were picked for being
  interesting and ordered by a score fitted to Noah's own screening. Agreement on those clips is not
  agreement on errors in general, and no share from them estimates a population rate.

## What exists, and where

- Ratings are saved by the rating page into Firestore, collection `evaluations`, one document per person
  per clip ("spot"), id `<user id>__<spot>` (`hosting/firestore.rules`, `tools/public_page/backend.js`;
  technical record 7.4).
- The documented way out is the admin page's download: `admin.html` writes `answers-all-<date>.csv` (or
  one file per licence). `tools/read_ratings.py` reads that file. Its docstring says the file holds a
  user id per row and no emails or names.
- Looked for an existing download: `git ls-files`, the whole `asr-capstone` tree, `Downloads`, `Desktop`,
  `Documents`, `D:/scotus-corpus`, `D:/Dropbox (Old)`. None found. Downloads holds only Noah's own
  screening file and an overlap file, which are not rating-page answers.
- `findings/whose-error/answers.csv` and `findings/screening/` are Noah's own answers from pages on this
  laptop and the admin page. They hold no other rater.
- Noah's own site id is not written anywhere in the repository (the admin list sits in the database's
  `config` document). There is no documented flag that marks a test account in the download. The robot
  account's id is printed once by `publish_tallies.py --make` and is not stored in the repository. Its
  `--check` tries to write an answer to see that it is refused; I could not confirm that no test rows
  exist.

## What Noah would need to run himself

1. Sign in to the site's admin page and press the download for all answers. It saves
   `answers-all-<date>.csv`. Keep it out of git (it has one row per person per clip).
2. Find his own id: it is the `uid` on his own rows in that file (the first part of their
   `evaluation_id`). I did not check where else the site shows it. Pass it on the command line; the
   script never writes it.
3. From `asr-capstone`:
   `..\.venv\Scripts\python.exe tools\overnight2_raters.py site <path to the csv> --noah-uid <his id>`
   Add `--robot-uid <id>` for any test account he knows of (may be repeated).

It writes `findings/overnight-2/F-rater-counts.csv`, `F-agreement.csv` and `F-crosstab.csv`.

## Method the script uses (tested on made-up data only)

- Rows are read with `read_ratings.load()`, which drops rows whose clip is not in `findings/spots/`.
- Noah's rows are named "Noah" from the id given. Every other rater becomes "rater A", "rater B", ...
  by number of answers. Ids are dropped before anything is written or printed.
- **Counts:** clips answered per rater and data set. A rater with fewer than 10 answers is shown only as
  "under 10", with no split by data set.
- **Agreement, each pair of raters:** the unit is one version of one clip that both marked "Matches the
  audio", "Wrong, same meaning" or "Wrong, meaning changes" (a three-step ordered scale). It reports the
  percent the same, Cohen's kappa and kappa with quadratic weights, each with a 95% range from 2,000
  resamples of whole clips (a clip's versions stay together). A pair with fewer than 10 shared clips is
  shown only as "under 10", with no figures and no cross-tab.
- **Cross-tab:** 3 by 3 counts for each pair that passes that floor.
- It prints the non-random-queue caution with the results.

Denominators and numerators: none yet.

## Could not check

- How many raters there are, how many answers each gave, and whether the friend's clips overlap Noah's
  at all. The queue gives everyone the same front of the list, so overlap is likely, but that is a guess.
- Whether any test account has rows in the database.
- With one friend, a 3 by 3 table of the pair is close to that person's own answers in total. It is
  still counts, not rows, but Noah should decide whether to publish it if the friend has few answers.
- The script's `site` part has run only on a made-up file. Read its first real output with care.
