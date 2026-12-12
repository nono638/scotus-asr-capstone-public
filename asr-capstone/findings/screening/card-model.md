# Ranking the website's cards: Noah's ear against Sonnet's answers (18 Nov 2026)

Noah asked (18 Nov) whether the cards on the site are the most interesting and
consequential ones, and whether a model could bring together Sonnet's answers, his
screening ratings, the data set, how many versions the engines wrote, and the meaning
distance and negation scores.

## What was done

- Sonnet's weight answer (prompt 0.7) filled in for the cases inside the spots Noah had
  rated: `findings/judge/stakes-v2.csv`, 335 requests, batch msgbatch_01WhoVuWck8Z5JjsEBKTe8Hc,
  about $0.96, 0 invalid. (60 of the 395 missing cases had been removed by later repairs.)
- Target: Noah rated the spot 4 or 5 (1-5 scale, tools/screen_spots.py), 283 rated spots
  with a number; 40% rated 4-5.
- Scored by AUC, the chance a random 4-5 spot scores above a random 1-3 one, with 5-fold
  cross-validation repeated 20 times for the fitted models. Script:
  the exploratory run of 18 Nov (logistic regression, scikit-learn, standardised inputs).

## Results

| Ranking | AUC |
|---|---|
| The site's order now: 100 x weight + severity | 0.733 |
| Sonnet's weight alone | 0.657 |
| The screening queue's "worth asking" score (build_spots.py) | 0.546 |
| Meaning distance alone (EmbeddingGemma) | 0.541 |
| Number of different versions alone | 0.506 |
| Fitted: Sonnet's weight, severity and verdict | 0.740 |
| Fitted: the same + data set | 0.743 |
| Fitted: spot features (versions, distance, contradiction, ...) + data set | 0.686 |
| Fitted: everything | 0.737 |

A fitted model does no better than the order the site already uses; the distance, the
negation score and the number of versions add nothing on these ratings. EdAcc spots were
rated 4-5 far less often (17%) than Supreme Court (52%) or CORAAL (38%).

## What changed

- The site keeps weight and severity as its order, and Noah's own rating moves a card
  (tools/build_site.py, RATING_SHIFT): 5 up a weight step, 4 half a step, 1-2 below every
  card not rated down; "our bug" or "can't make out the audio" takes it off. The weight
  shown and its floors (1 to show, 2 for the front page) stay Sonnet's.
- 150 card spots go first in Noah's screening queue (`build --rebuild --cards`): the 53
  behind cards shown now, 57 top candidates, 40 at random (with their chance in p_pick),
  so a later fit can learn what the order misses.
- The worth-asking score barely predicts Noah's interest; the rating page's targeted pool
  still uses it (open question for Noah).

## Refit

After Noah has screened the card spots, run the comparison again on card spots only; if a
fitted model then beats the order by a clear margin, use it for the cards he hasn't heard.
