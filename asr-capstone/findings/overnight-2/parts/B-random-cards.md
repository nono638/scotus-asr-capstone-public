# B. A random set of cards (overnight 2, 11 Dec 2026)

## Summary

- 300 random cards are built: 100 each for the Supreme Court, CORAAL and EdAcc. They are on a new
  local page that uses the site's own card code. Nothing is published and no existing file was changed.
- The card models' "interest" score does **not** cover all the audio. It covers 1,335 spots that the
  searches and the judge had already put forward. So it could not be used to draw the sample.
- One score does cover every error: the frozen severity model's chance that an error is serious. The
  draw uses it. Population: every sentence where one of the four main engines differs from the
  reference (Supreme Court 319,897; CORAAL 482,371; EdAcc 51,831). Five bands of equal size per data
  set, 20 drawn from each, seed 20261211. Each card carries its weight (band size / 20).
- Nothing was left out for being dull, faint, cross-talk or a name. One drawn sentence was skipped as
  stale (its error is gone from today's transcript) and the next in the random order took its place.
- All audio was cut from local files on D:. No remote server was touched. The 300 clips are 115.8 MB
  and sit on D:, outside git.
- Noah must decide: whether to publish, where ratings on random cards are stored, and how CORAAL's
  non-commercial licence is kept on a new page. Details at the end.

## Paths

| What | Where |
|---|---|
| The page (open it in a browser) | `findings/overnight-2/random-cards/index.html` |
| The cards' words, times and waveforms | `findings/overnight-2/random-cards/cards-data.js` (2.3 MB) |
| The sample list | `findings/overnight-2/B-random-cards-sample.csv` (300 rows) |
| The bands: score range, pool, weight | `findings/overnight-2/B-random-cards-bands.csv` |
| Drawn but skipped | `findings/overnight-2/B-random-cards-skipped.csv` (1 row) |
| The script | `tools/overnight2_random_cards.py` (`build`, `page`, `serve`) |
| The clips | `D:/scotus-corpus/experiments/overnight-2/random-cards/<data set>/<card id>.mp3` |

To look at it: open `index.html` directly (the page then reads the clips from D: by file path), or run
`..\.venv\Scripts\python.exe tools\overnight2_random_cards.py serve` and open `http://127.0.0.1:8811/`.
Both were checked in Edge through Playwright: 10 cards draw at once with a "Show more" button, a clip
plays from the middle of the file, words light up, the data set and band buttons work, no console
errors. Port 8795 was already in use by `rate_100.py` on this laptop, so the default is 8811.

## 1. How cards are made today

There are two things a visitor can meet, and they are made differently.

**Cards (the data-set pages, the front page, `card-<data set>-<n>` pages).**

- Where spots come from: the failure searches (`find_meaning_changes.py`, `find_edits.py`,
  `find_skips.py`, `find_breakdowns.py`, `find_invented_words.py`) write candidates under
  `findings/failures/`. `update_cases.py` turns them into the judges' case list
  (`findings/judge/full-v1.csv`). Sonnet and Qwen label each case.
- How they are scored: `build_spots.py` merges overlapping cases into spots and adds a "worth asking"
  score from signals already computed (dialect edit, negation, all engines against the record, and so
  on). `card_model.py` and `card_model_v3.py` are two tries at a model of Noah's 1-5 ratings.
  `card_scores.py` is the one the site uses: the mean of four fitted models' percentile ranks within
  the data set (`findings/screening/card-scores.csv`). `build_site.py` then orders the cards by that
  score, moved by Noah's own rating, and filters them: fact-checked, backed by the record
  (`record_backed()`), loud enough and mostly about one error (`card_quality()`), not a pipeline fault,
  no deletion cards, no Earnings-22.
- How a clip is cut: `make_card()` in `tools/build_site.py` with `tools/clips.py`. It reads the stretch
  from the recording on D: (`D:/scotus-corpus/cases/.../*_audio.mp3`, `D:/asr-corpora/coraal|edacc/...wav`),
  about 30 seconds, with edges moved up to 5 seconds to land between sentences (`snap_window()`), and a
  shorter 15-second view inside it. `normalize_clip()` brings the speech to -20 dBFS and writes a mono
  MP3 at about 96 kbps.
- Where it is hosted: the clip is a file under `site/clips/failures/<data set>/`. `build_public.py`
  copies the clips the pages use into `public/clips/` (323 MB now, all kinds of clip). The public site is
  on Cloudflare Pages; a small worker (`tools/public_page/_worker.js`) answers byte ranges for the audio.
  So the audio is served by the project's own site. Nothing is played from the Court's site or Oyez.
- The card UI: `web/widget/cards.js` (`Cards.failure`), with `web/widget/listen.js` (the player and the
  word highlighting), `web/widget/compare.js` (the reference and engine lines, the red proof ring),
  `web/widget/tokens.css`, and `tools/site_page/site.css` and `site.js`. Templates:
  `tools/site_page/dataset.html` and `card.html`. `build_site.fill()` copies the widget files into each page.

**The raters' queue (the rating page, `tools/public_page/rate.js`).** Visitors do not rate cards. They
rate "spots" from `findings/spots/spots.json`, blind, five sources per spot.

- `rate.js` picks about 80% targeted, 10% ordinary, 10% checks (there are no check clips now).
  Targeted spots are walked in one fixed order, each offered until 3 raters have it, then 5.
  Coverage is read from the Firestore document `stats/coverage`, which changes once a day
  (`publish_tallies.py`).
- The "ordinary" pool is 200 spots drawn once (24 Nov) from the lower half of the scores and kept
  (`findings/spots/ordinary.csv`). They are random among judge cases, not among all errors.
- Spot audio is not a cut clip: the page plays a stretch of the whole recording's file on the site
  (`recordings/<data set>/...`), by from/to times.
- Answers go to Firestore `evaluations/<uid>__<spot>`; who wrote each line is in `reveals/`.
- Noah's own screening queue (`findings/screening/queue.csv`, admin page) is drawn 7 top, 2 random
  "explore", 1 suspect per ten, with `p_pick` recorded. That random part is also random only within
  the spots.

## 2. Is there an interest score for all the audio?

No, not an interest score.

- `findings/screening/card-scores.csv`: 1,335 spots. Its own docstring says it covers "the pool the
  random draws came from, rated or not, plus any spot behind a card on the site now".
- `findings/spots/spots.csv`: 14,676 spots, with the "worth asking" score. Every one comes from a judge
  case, and every judge case comes from a search. A plain misheard word that no search flagged has no
  spot and no score.

What does cover everything is the **severity model** (`tools/severity.py`, frozen 5 Dec,
`findings/severity/model.joblib`). Its tables on D: hold every reference sentence as each engine wrote
it. For each sentence with an error it gives a chance of each severity level 0 to 4. I used the chance
of level 3 or 4 ("serious"). This is a severity score, not Noah's interest; the two are related but
not the same. It is the only score whose population is all errors.

Exact population of the draw: one row is one reference sentence as one engine wrote it, where the two
differ under the scoring rule, in the severity tables of 5 Dec. Engines: Qwen3, Whisper, Parakeet,
Nemotron (EdAcc's Canary and Granite rows are left out, to keep the three data sets alike). Recordings:
all 258 Supreme Court arguments of the four terms in the study, all 271 CORAAL recordings, all 76 EdAcc
conversations. The held-out terms (2016, 2018) are not in those tables.

What the population does not hold: sentences every engine got right, and audio with no reference
sentence (pauses). An insertion in a pause is counted in the sentence the alignment attaches it to.

## 3. The draw

- Within each data set the rows are sorted by score and cut into five bands of equal size. Ties at a
  band edge are split by a fixed order (recording, engine, sentence), so the bands are exactly equal.
- 20 are drawn from each band without replacement. Seed 20261211; each band has its own generator
  seeded with (seed, data set number, band), so one band's draw does not depend on another's.
- Weight = band pool / 20: Supreme Court about 3,199, CORAAL about 4,824, EdAcc about 518. Within one
  data set the weights are equal across bands, because the bands are equal in size. So within a data set
  the 100 cards are, in effect, a plain random sample spread evenly over the score. The weights matter
  when pooling the three data sets.

| Data set | Band | Score range | Pool | Drawn |
|---|---|---|---|---|
| Supreme Court | 1 | 0.000 to 0.001 | 63,980 | 20 |
| | 2 | 0.001 to 0.002 | 63,979 | 20 |
| | 3 | 0.002 to 0.005 | 63,980 | 20 |
| | 4 | 0.005 to 0.013 | 63,979 | 20 |
| | 5 | 0.013 to 0.999 | 63,979 | 20 |
| CORAAL | 1 | 0.000 to 0.000 | 96,475 | 20 |
| | 2 | 0.000 to 0.002 | 96,474 | 20 |
| | 3 | 0.002 to 0.007 | 96,474 | 20 (21 looked at) |
| | 4 | 0.007 to 0.023 | 96,474 | 20 |
| | 5 | 0.023 to 0.987 | 96,474 | 20 |
| EdAcc | 1 | 0.000 to 0.001 | 10,367 | 20 |
| | 2 | 0.001 to 0.003 | 10,366 | 20 |
| | 3 | 0.003 to 0.007 | 10,366 | 20 |
| | 4 | 0.007 to 0.023 | 10,366 | 20 |
| | 5 | 0.023 to 0.979 | 10,366 | 20 |

A caution on the bands. The score is very skewed: four fifths of all error sentences have under about a
2% chance of being serious. So equal bands barely enrich for serious errors; only band 5 holds them.
If Noah wants more serious errors in the set (still weighted back), the bands should be unequal, for
example the top 1%, 1 to 5%, 5 to 20% and the rest. That is a one-line change and a re-run.

What was excluded:

- Nothing for being dull. No filter for loudness, cross-talk, names, pipeline joins, record-backing or
  deletions. 8 CORAAL clips measure below the site's -42 dBFS floor for a card; they are in.
  48 of the 300 are sentences the engine left out entirely (CORAAL 24, EdAcc 13, Supreme Court 11).
- One stale sentence: `coraal-b3-009` (Qwen3, DCA_se3_ag1_m_04_1). Today's alignment has no error there.
  The test is the one `severity.py sample-more` uses, plus "an error still exists". The next sentence in
  the band's random order replaced it.
- Existing cards were **not** excluded. None of the 300 falls on a card ever published (checked
  against `findings/site/card-ids.csv`: same recording and engine, start inside the sentence). I did not
  check against the rating page's spots; with 14,676 spots some overlap is likely and does no harm.
- No two cards are the same reference sentence.
- Engines came out as drawn: Supreme Court Parakeet 31, Nemotron 27, Whisper 23, Qwen3 19; CORAAL
  Whisper 32, Qwen3 24, Nemotron 23, Parakeet 21; EdAcc Qwen3 29, Whisper 26, Parakeet 25, Nemotron 20.
  The draw is not balanced by engine. An engine with more error sentences gets more cards.

The CSV's columns: id, corpus, part, recording, engine, sentence, start, end (the sentence, seconds),
clip_start, clip_end, score, band, band_pool, band_drawn, weight, seed, order_in_band, status, n_sub,
n_del, n_ins, speech_dbfs_before, gain_db, clip_bytes, existing_card, clip_file.

## 4. The cards and the page

- Each card is laid out as `build_site.make_card()` does it: the same clip window (`clips.snap_window`),
  the same loudness step (`clips.normalize_clip`), the same reference line (`reference_by`), the same
  waveform, the same "Show normalized text" data. Clips run 19 to 38 seconds, 32 on average.
- The highlighted reference words and the yellow band on the waveform are the whole drawn sentence.
  The proof ring falls on the engine's differences inside it. A second engine sits behind "For
  comparison", one that wrote the sentence with no error when there is one.
- The top line reads "Randomly drawn error", not an error type: nobody has classed these. The title
  gives the engine and the count of words substituted, left out and added. The fold gives the band,
  the score and where it is. The foot says "Not checked by ear."
- The page copies the site's current `listen.js`, `compare.js`, `cards.js`, `menu.js`, `site.js`,
  `tokens.css` and `site.css` at build time, as `build_site.fill()` does. If those change, run
  `python tools/overnight2_random_cards.py page` to refresh the copies; that does not cut audio again.
- The page has no rating questions. It only shows the cards.
- `build` took about 25 minutes, mostly seeking inside the hour-long Supreme Court MP3s. No GPU.
- In git terms: `cards-data.js` is 2.3 MB and `index.html` 110 KB. Neither is ignored. The lead may
  prefer to leave `cards-data.js` out of the commit, since `build` remakes it exactly.
- The script reads the line-ups' cache and never writes it. Its only imports that touch other tools are
  read-only uses of `severity`, `lineup`, `clips`, `build_site`, `reference_by`, `semantic_distance`.

## 5. What Noah must decide

1. **Publish or not.** The 11 Nov rule "blame the engine only when the engine is to blame", the 14 Nov
   quality check, the 14 Nov "no deletion cards" and the 20 Nov "no card where most engines agree
   against the record" all exist because unfiltered cards mislead. A random set breaks every one of
   them on purpose. If it goes public it needs its own page and wording that says so, and an entry in
   `site-decisions.md`. It should not be mixed into the data-set pages.
2. **Rate the sentence, or the spot?** The rating page shows five blind versions of a few seconds. These
   cards show one named engine against the reference over a whole sentence. For ratings that compare
   with the existing ones, the random sentences would have to be turned into blind spots
   (`build_spots.py` format). For "how serious is a typical error", a card with one severity question is
   closer to `rate_100.py`. This choice comes before any storage design.
3. **Where ratings are stored.** Today every answer is `evaluations/<uid>__<spot>` and `rate.js` tags
   where the spot came from (targeted, ordinary, check). Options: a new pool name ("random") with ids
   that cannot collide (these ids start `scotus-b1-`, `coraal-b…`, `edacc-b…`), or a separate collection.
   Either way the stored row needs the card id, so the weight can be joined from the sample CSV. A new
   collection means new Firestore rules, which Noah's 15 Nov permission covers but which I did not touch.
   `publish_tallies.py` and `read_ratings.py` would need to keep the pools apart.
4. **Who rates.** If only Noah rates them, the local page is enough and nothing needs publishing. If
   outsiders rate them, the CUNY HRPP review noted on 23 Nov still stands.
5. **Licences.** What the project's notes already say (`site-decisions.md` "Licences", `going-public.md`):
   - Supreme Court audio: public domain. No issue.
   - EdAcc: CC BY-SA 4.0. May be shown with credit and a note of changes. The site's credits block
     (`CREDITS` in `build_site.py`) has the wording.
   - CORAAL: CC BY-NC-SA 4.0. May be shown with credit on a non-commercial page; no ads or paid tier;
     the page must not forbid copying the clips; each clip needs the credit, the licence link and
     "clipped, re-encoded". `going-public.md` also says CORAAL material should not be merged with EdAcc
     material into one adapted work, and advises a separate CORAAL page and file. My local page shows the
     three data sets behind buttons on one page and has **no credits block**. That is fine on this
     laptop. Before publishing, it needs the credits and probably one page per data set.
   - CORAAL bleeps names in the audio. Random clips will include bleeps; the rating page leaves bleeped
     spots out, a random set should not, so the page should say what a bleep is.
   - Hosting 116 MB more audio on Cloudflare Pages is within what the site already does (323 MB of clips).
6. **The bands.** Keep five equal bands (close to a plain random sample), or switch to unequal bands
   that hold more serious errors. See the caution in section 3.
7. **The score's meaning.** If Noah wants bands by *interest* and not severity, a card model would have
   to be fitted on inputs that exist for every sentence. The present card models use judge answers and
   search flags, which exist only for the spots.

## Could not do

- I did not listen to any clip. The check was by browser automation: the clip loads, seeks and plays,
  and the words light up. Whether each clip's window sits well on its sentence by ear is unchecked.
- I did not add rating questions or any storage. That waits on decisions 2 and 3.
- I did not check the 300 against the rating page's spots or the judged severity samples for overlap.
- The sentence tables are from 5 Dec. Sentences whose words changed since then are caught by the stale
  test, but a sentence that became an error only after 5 Dec is not in the pool at all. After the
  Nemotron repair of 8 Dec this is a small number of Nemotron sentences.
- Sentence times in the tables come from the engines' word times. For a sentence an engine left out
  with no time of its own (start equal to end in 13% to 31% of rows), the clip is centred on a borrowed
  time and may sit a little off the speech.
- No entry was added to `tools/README.md`, `findings/README.md` or the map (no existing file was to be
  edited), so `test_repo_map.py` will fail on the new tool until the lead adds the lines.
