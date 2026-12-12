# The clip panel

13 November 2026. Made by `tools/build_clip_panel.py` (processor only, about 5 minutes).

One fixed set of short clips that every engine transcribes, ours and the new ones, so
every engine hears exactly the same audio and no result depends on how we cut a long
recording. The plan and the engines are in `WHERE-I-LEFT-OFF.md` ("New engines to test the
architecture hypothesis") and `findings/models/commercial-architectures.md`.

**1,377 clips, 7.3 hours** (median 16 s, longest 75 s), 16 kHz mono FLAC with 2 s of
silence at the end (Gemini 3.5 Transcribe drops the final words otherwise). Audio:
`D:/scotus-corpus/experiments/clip-panel/audio/` (420 MB, outside git).

| Data set | Clips | Hours | May go to a free tier? |
|---|---|---|---|
| Supreme Court | 510 | 2.75 | yes (public domain) |
| CORAAL | 380 | 1.93 | no: paid, training off |
| Earnings-22 | 247 | 1.33 | no: paid, training off |
| EdAcc | 240 | 1.28 | no: paid, training off |

Clips per pool (a clip can be in several): smoothing 567, flip 258, card 192, skip 155,
restart 119, dialect 116. The pools, the sampling (seed 2026) and the window sizes are in
the script's docstring.

`manifest.csv`: one row per clip. `start`/`end` are seconds in the source recording;
`spots` and `why` list every spot in the clip and why it was picked; `free_tier_ok` is
true only for Supreme Court clips; `reference` is the reference's words in the window
(times borrowed from the engines, so a word at the very edge can be in or out);
`text_<Engine>` is what each of our engines wrote there in its full-recording run.

Cost of one pass at $0.005 a minute: about 484 minutes, so about $2.40 per engine and
setting. Clip P0770 has no reference words on purpose: it is the card where Whisper wrote
"Thank you" into a stretch with no speech.
