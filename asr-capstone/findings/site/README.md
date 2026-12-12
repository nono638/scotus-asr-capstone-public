# The site's lasting addresses

`card-ids.csv` lists every card ever published on the site, with the number in its page's
address: card `scotus-002` is at `/card-scotus-002`. `tools/build_site.py` (`assign_card_ids()`,
`card_pages()`) reads it before each build and writes it after, so a shared link keeps
working from build to build.

- A card keeps its number while it matches an entry of the same data set, recording and
  engine starting within 1 second (the timing repairs move a start a little). A card that
  matches none gets the next number for its data set.
- A card no longer shown keeps its entry and its page, which says it is no longer shown and
  links to the cards shown now.
- `first_shown` and `last_shown` are build dates; `title` is the card's title when last shown.

Don't renumber or delete rows: the numbers are in links people may have shared.
