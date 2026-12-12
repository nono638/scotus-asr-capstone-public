# Slide charts

The same 36 charts as `../final-visualizations/`, with few words, for the presentation
(asked for by Noah on 12 December 2026). The long versions stay as they are and are the
ones the site uses.

Each PNG here has the same file name and the same drawing as its long version: the same
bars, dots, lines and figures from the same files under `findings/`. What differs:

- **One short headline**, on one line, in larger type.
- **One line under it** saying what is drawn.
- **No small print and no source line.** The plot is taller in the room that frees.

On average a chart here carries about 26 words above the plot, against about 117 on the
long version.

## Use the small print when speaking

The small print on the long charts says what was counted, by what, and what the chart does
not show: for instance that a "serious" error is an AI judge's rating and the author rated
many more as serious, or that a finding was looked at after the results were known. It is
left off the slide, not out of the talk. `../final-visualizations/README.md` lists, chart by
chart, how each one could be misread.

## Remaking them

From `asr-capstone`, about a minute, no GPU:

    ..\.venv\Scripts\python.exe tools\slide_visualizations.py
    ..\.venv\Scripts\python.exe tools\slide_visualizations.py 07 12     # only these

The short words are in `WORDS` in `tools/slide_visualizations.py`. No number is typed in:
a short headline takes its numbers from the long headline of the same chart, which computes
them from the files. If a long headline is reworded so that it holds a different count of
numbers, the script stops and names the chart, so a stale figure cannot reach a slide.
