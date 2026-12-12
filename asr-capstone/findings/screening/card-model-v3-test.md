# Card model: the held-out test (card-test spots)

74 of 80 card-test spots rated 1-5, 17 of them 4-5. Fitted models were fitted on the other 441 rated spots (5 seeds averaged). AUC within data set, weighted by 1/p_pick; 95% interval from resampling recordings.

| ranking | AUC within data set | 95% interval | AUC overall |
|---|---|---|---|
| site's order: 100 x weight + severity | 0.469 | 0.304 to 0.746 | 0.765 |
| v2 rule: 100 x weight + 10 x engines + severity | 0.468 | 0.301 to 0.770 | 0.762 |
| engines that erred here (alone) | 0.723 | 0.482 to 0.861 | 0.651 |
| tried first: v2 rule + 5 if a language-model engine wrote a non-sound-alike word | 0.459 | 0.295 to 0.739 | 0.760 |
| v3 rule (after the fact): v2 rule, but Parakeet alone counts no engines | 0.473 | 0.305 to 0.784 | 0.764 |
| v2 gradient boosting | 0.857 | 0.445 to 0.968 | 0.863 |
| v3 logistic | 0.947 | 0.663 to 0.990 | 0.922 |
| v3 random forest | 0.716 | 0.541 to 0.882 | 0.854 |
| v3 gradient boosting | 0.822 | 0.515 to 0.946 | 0.875 |
