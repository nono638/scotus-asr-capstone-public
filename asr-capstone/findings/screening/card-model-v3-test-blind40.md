# Card model: the held-out test (card-test spots)

37 of 40 card-test spots rated 1-5, 7 of them 4-5. Fitted models were fitted on the other 480 rated spots (5 seeds averaged). AUC within data set, weighted by 1/p_pick; 95% interval from resampling recordings.

| ranking | AUC within data set | 95% interval | AUC overall |
|---|---|---|---|
| site's order: 100 x weight + severity | 0.690 | 0.500 to 0.875 | 0.962 |
| v2 rule: 100 x weight + 10 x engines + severity | 0.756 | 0.519 to 0.975 | 0.970 |
| engines that erred here (alone) | 0.690 | 0.445 to 0.929 | 0.746 |
| tried first: v2 rule + 5 if a language-model engine wrote a non-sound-alike word | 0.714 | 0.453 to 0.950 | 0.965 |
| v3 rule (after the fact): v2 rule, but Parakeet alone counts no engines | 0.768 | 0.527 to 0.976 | 0.971 |
| v2 gradient boosting | 0.821 | 0.571 to 1.000 | 0.940 |
| v3 logistic | 0.810 | 0.567 to 1.000 | 0.926 |
| v3 random forest | 0.952 | 0.825 to 1.000 | 0.994 |
| v3 gradient boosting | 0.833 | 0.612 to 1.000 | 0.942 |
