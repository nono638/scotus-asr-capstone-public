# The math behind the hypothesis tests (26 Nov 2026)

The tests planned in `hypothesis-tests.md`, as formulas. Each ends in a p-value. All three
hypotheses predict a direction, so every test is **one-sided**, chosen before the data are
looked at, at $\alpha = 0.05$.

**Why one-sided.** Each hypothesis says which way the difference goes (people make *fewer*
negation errors; engines' errors are *more* often the likely word; engines' errors are *more*
often hidden). A one-sided test spends all of $\alpha$ on that direction. A result in the other
direction is reported, but it is not "significant".

**Four data sets, four tests.** Within each hypothesis, the Supreme Court is the main test and
the other three are replications. Across the four, the p-values are corrected with **Holm's
method**: sort them, $p_{(1)} \le p_{(2)} \le \dots \le p_{(m)}$, and reject the $i$-th only if

$$p_{(j)} \le \frac{\alpha}{m - j + 1} \quad \text{for every } j \le i.$$

Holm keeps the chance of any false "significant" among the four at or below $\alpha$, and
it rejects more than the plain Bonferroni rule ($\alpha/m$ for all).

---

## Hypothesis 1: fewer negation errors

### What is counted

From the meaning study, on the same audio (so the hours cancel):

- $N_R$: spots where the record alone has or lacks a clause negation that the NLI model says
  contradicts the majority. $N_R = 347$.
- $M_e$: the same, but engine $e$ alone. For the four engines on every data set: Nemotron
  217, Parakeet 279, Qwen3 232, Whisper 222. (Canary 41 and Granite 32 ran on EdAcc only and
  are reported there.)
- $S_e$: record spots where engine $e$ sided with the majority against the record. Summed over
  engines this is the sum of each spot's backers, so for the average engine
  $\bar S = \frac{1}{K}\sum_{\text{spots}} \text{backers}$, with $K = 4$ engines.

From the listening (each stratum a simple random sample from its pool):

- Record stratum, $n_R = 40$ drawn from $N_R$: $x_R$ answers say the record was wrong and $y_R$
  say it was right. $\hat p_R = x_R/n_R$, $\hat r_R = y_R/n_R$.
- Engine stratum, $n_E = 40$ drawn from $\sum_e M_e = 1{,}023$: $x_E$ answers say the engine was
  wrong. $\hat q = x_E/n_E$.

"Ambiguous", "both right", "can't make out" and "our bug" count as neither. The second run drops
them from $n$.

### The estimates

Real negation errors in the record, and in the average engine:

$$\hat R = N_R\,\hat p_R, \qquad \hat E = \bar M\,\hat q + \bar S\,\hat r_R, \qquad \bar M = \tfrac{1}{K}\textstyle\sum_e M_e.$$

The second term of $\hat E$ adds the shared errors: where most engines dropped a "not" and the
record was right, each engine in that majority made an error. Without it, $\hat E$ would count
only an engine's lone errors and undercount it.

### The statistic

The log of the ratio, so that "the same" is 0 and the spread is close to normal:

$$\hat\theta = \ln \hat E - \ln \hat R. \qquad H_0: \theta \le 0 \qquad H_1: \theta > 0.$$

### Its variance (the delta method)

Each share is from a sample drawn without replacement, so each binomial variance gets the
finite-population factor $f = \frac{N-n}{N-1}$:

$$\operatorname{Var}(\hat p_R) = \frac{p_R(1-p_R)}{n_R} f_R, \quad
\operatorname{Var}(\hat r_R) = \frac{r_R(1-r_R)}{n_R} f_R, \quad
\operatorname{Var}(\hat q) = \frac{q(1-q)}{n_E} f_E.$$

$\hat p_R$ and $\hat r_R$ come from the same 40 answers, so they move against each other
(one answer can't be both):

$$\operatorname{Cov}(\hat p_R, \hat r_R) = -\frac{p_R\, r_R}{n_R} f_R.$$

A first-order Taylor expansion of the two logs gives

$$\operatorname{Var}(\ln \hat R) \approx \frac{\operatorname{Var}(\hat p_R)}{p_R^2}, \qquad
\operatorname{Var}(\ln \hat E) \approx \frac{\bar M^2 \operatorname{Var}(\hat q) + \bar S^2 \operatorname{Var}(\hat r_R)}{E^2},$$

$$\operatorname{Cov}(\ln \hat E, \ln \hat R) \approx \frac{\bar S}{E\,p_R}\operatorname{Cov}(\hat r_R, \hat p_R),$$

$$\operatorname{SE}(\hat\theta) = \sqrt{\operatorname{Var}(\ln \hat E) + \operatorname{Var}(\ln \hat R) - 2\operatorname{Cov}(\ln \hat E, \ln \hat R)}.$$

### The p-value

$$z = \frac{\hat\theta}{\operatorname{SE}(\hat\theta)}, \qquad p = 1 - \Phi(z),$$

where $\Phi$ is the standard normal's cumulative distribution. The 95% range for the ratio is
$\exp(\hat\theta \pm 1.96\,\operatorname{SE})$.

**A check, because 40 is small.** The delta method assumes the shares are roughly normal. As a
check, resample the 40 answers of each stratum with replacement 20,000 times, recompute
$\hat\theta$, and report the share of resamples with $\hat\theta^* \le 0$ beside $p$. If the two
disagree by much, both are reported and the bootstrap is trusted.

**What it can detect.** With $n = 40$ and shares near one half, $\operatorname{SE}(\ln\hat p)
\approx \sqrt{(1-p)/(np)} \approx 0.16$ per side, so $\operatorname{SE}(\hat\theta) \approx 0.2$
to $0.25$. To reach $z = 1.645$ (one-sided 5%), $\hat\theta$ must be about $0.35$ to $0.4$:
engines making about 1.4 to 1.5 times the record's negation errors.

---

## Hypothesis 2: errors differ in kind

### The table

Every cleaned spot gets one kind $k$ (not a word, one letter off, one steno key off, word form,
real-word swap, omitted, added) and one side $s \in \{\text{record}, \text{engine}\}$. Count
$O_{sk}$; with row totals $O_{s\cdot}$, column totals $O_{\cdot k}$ and $n$ spots in all, the
counts expected if kind didn't depend on side are

$$E_{sk} = \frac{O_{s\cdot}\,O_{\cdot k}}{n}, \qquad X^2 = \sum_{s,k} \frac{(O_{sk}-E_{sk})^2}{E_{sk}}.$$

### The p-value: a permutation test within recordings

The textbook p-value compares $X^2$ with a chi-square distribution on $(2-1)(7-1) = 6$ degrees of
freedom. That assumes every spot is independent, but spots in one recording share a speaker,
a topic and a transcriber. So the p-value comes from permutations instead:

1. In each recording, shuffle the side labels among that recording's spots. This keeps each
   recording's mix of kinds and its number of record and engine spots, and breaks only the
   link between side and kind.
2. Recompute $X^2$. Repeat $B = 10{,}000$ times.
3. $$p = \frac{1 + \#\{b : X^2_b \ge X^2_{\text{obs}}\}}{1 + B}.$$

The $+1$s count the observed table as one of the arrangements, so $p$ is never exactly 0.

### Size, not just significance

There are tens of thousands of spots, so even a trivial difference will give a tiny $p$.
**Cramér's V** says how big it is, from 0 (no link) to 1 (side fixes kind):

$$V = \sqrt{\frac{X^2}{n\,(\min(2, 7) - 1)}} = \sqrt{\frac{X^2}{n}}.$$

Rough guide for two rows: 0.1 small, 0.3 medium, 0.5 large.

### The direction: slips

The predicted direction is tested on one number, the share of slips (not a word, one letter
off, one key off):

$$D = \hat s_R - \hat s_E, \qquad H_0: D \le 0.$$

Its one-sided p-value comes from the same permutations: the share of $D_b \ge D_{\text{obs}}$,
with the same $+1$s.

### The language model's pull

For a swap, with the passage $c$ around it, the lone side's word $w$ and the majority's word
$r$, a small language model scores the whole passage with each word:

$$\ell = \log P(c \text{ with } w) - \log P(c \text{ with } r).$$

Using the whole passage handles words that split into different numbers of pieces. $\ell > 0$
means the wrong word made the text *more* likely. With $m_s$ the share of side $s$'s swaps
where $\ell > 0$:

$$D_\ell = \hat m_E - \hat m_R, \qquad H_0: D_\ell \le 0,$$

with a one-sided permutation p-value as above, and the mean of $\ell$ by side reported beside it.

---

## Hypothesis 3: engines hide their errors better

Each sampled error (record or engine) is read once with the error in it and once corrected,
the control. Claude is asked whether any word looks like a mistake, and which.

- Hit: Claude points at the error. Hidden $= 1 - $ hit.
- False alarm: in the control, Claude points at the same place.

$$\hat h_s = \frac{\#\text{hidden}_s}{n_s}, \qquad D_h = \hat h_E - \hat h_R, \qquad H_0: D_h \le 0.$$

$$z = \frac{D_h}{\sqrt{\bar h(1-\bar h)\left(\frac{1}{n_R} + \frac{1}{n_E}\right)}}, \qquad
\bar h = \frac{\#\text{hidden}_R + \#\text{hidden}_E}{n_R + n_E}, \qquad p = 1 - \Phi(z).$$

This is the two-proportion z-test with the pooled share. The pilot's 400 spots come from about
as many recordings, so treating them as independent is close enough there. In the full run,
the same within-recording permutation as hypothesis 2 replaces it.

**Telling an error from noise (signal detection).** A reader who flags everything has a high
hit rate and a high false-alarm rate. The sensitivity

$$d' = \Phi^{-1}(\text{hit rate}) - \Phi^{-1}(\text{false-alarm rate})$$

separates the two: 0 means the reader can't tell an error from correct text at all, and about
2 means they usually can. Reported per side. "Machines hide their errors better" predicts a
lower $d'$ for engine errors.

The pilot's p-value is exploratory. The full run is the test.

### Small samples: Fisher's exact test

When the errors are only those the listening confirmed (26 Nov: 35 record, 14 engine), the
normal approximation behind $z$ is poor. The 2×2 table

| | hidden | noticed |
|---|---|---|
| engine | $a$ | $b$ |
| record | $c$ | $d$ |

is tested exactly instead. With the row and column totals fixed, $a$ follows a hypergeometric
distribution under $H_0$ (side makes no difference):

$$P(a) = \frac{\binom{a+b}{a}\binom{c+d}{c}}{\binom{n}{a+c}}, \qquad n = a+b+c+d,$$

and the one-sided p-value is the chance of an $a$ at least as large as the one seen:

$$p = \sum_{a' \ge a} P(a').$$

No approximation is involved, so it holds for any sample size.

---

## Hypotheses 4 to 6 (1 Dec 2026)

Written before the confirm half was extracted. The plan is in `hypothesis-tests.md`,
"Hypotheses 4 to 7". Each of the three has one main test, on the confirm half of the Supreme
Court, and Holm's correction is applied across the three ($m = 3$). Hypothesis 7 is an
estimate with ranges and has no p-value.

### Hypotheses 4 and 5: a paired test, recording by recording

Both compare a rate per 100,000 record words on the same audio. In recording $i$, with $w_i$
record words, let $c_{iR}$ be the record's count (wrong sound-alike picks, or long runs) and
$c_{ie}$ engine $e$'s, with $E$ engines:

$$r_{iR} = 10^5\,\frac{c_{iR}}{w_i}, \qquad
\bar r_{iE} = \frac{1}{E}\sum_{e} 10^5\,\frac{c_{ie}}{w_i}, \qquad
d_i = \bar r_{iE} - r_{iR}.$$

The statistic is the mean difference over the $n$ recordings, $\bar d = \frac{1}{n}\sum_i d_i$,
and

$$H_0: \text{the record's rate is the same as or higher than the average engine's}, \qquad
H_1: \text{it is lower } (\bar d > 0).$$

**The p-value, by sign flips.** If which transcript is "the record" made no difference inside a
recording, then $d_i$ and $-d_i$ would be equally likely. So each of $B = 10{,}000$ rounds
multiplies every $d_i$ by $+1$ or $-1$ at random and takes the mean, $\bar d^{*}$:

$$p = \frac{1 + \#\{\bar d^{*} \ge \bar d\}}{1 + B}.$$

The recordings are the units, so words inside one recording need not be independent.

**The range.** Recordings are resampled with replacement 2,000 times; the 2.5th and 97.5th
percentiles of $\bar d$ are the 95% range. The same is done for the ratio of the pooled rates,
$\sum_i \bar c_{iE} / \sum_i c_{iR}$.

**Hypothesis 4, when the judge reads a sample.** If spot $s$ was drawn with probability
$\pi_s$, each judged spot counts $1/\pi_s$ times in $c_{iR}$ and $c_{ie}$.

### Hypothesis 6: how much speakers differ, beyond chance

A unit $u$ is one speaker in one recording, with $w_u \ge 500$ record words. For one side, with
$c_u$ error runs:

$$r_u = \frac{c_u}{w_u}, \qquad \bar r = \frac{1}{U}\sum_u r_u, \qquad
s^2 = \frac{1}{U-1}\sum_u (r_u - \bar r)^2.$$

Even if every speaker had the same true rate, the $r_u$ would differ, because $c_u$ is a
count. A Poisson count with mean $\lambda_u w_u$ has variance $\lambda_u w_u$, so $r_u$ has
variance $\lambda_u / w_u$, estimated by $c_u / w_u^2$. Taking the average of that out of
$s^2$ leaves the part that comes from the speakers:

$$\hat\tau^2 = \max\!\left(0,\; s^2 - \frac{1}{U}\sum_u \frac{c_u}{w_u^2}\right), \qquad
\text{spread} = \frac{\hat\tau}{\bar r}.$$

The spread is a coefficient of variation: 0.3 means speakers' true rates typically sit 30%
above or below the average. Dividing by $\bar r$ lets a side with more errors be compared with
a side with fewer.

$$D = \frac{1}{E}\sum_e \text{spread}_e - \text{spread}_R, \qquad H_0: D \le 0, \qquad H_1: D > 0.$$

**The range and the p-value.** Whole recordings are resampled 2,000 times (all of a recording's
speakers come with it) and $D$ is worked out again each time. The 95% range is the 2.5th to
97.5th percentile, and

$$p = \frac{1 + \#\{D^{*} \le 0\}}{1 + 2000}.$$

This is a bootstrap p-value, not a permutation one: swapping the record's and an engine's labels
would not be fair here, because the two sides have different average rates.

### Hypothesis 7: what chance alone would give

For engine $e$ in recording $i$, with $x_{e}$ the share of record words where it differs from
the record, the chance that at least one other engine also differs at a given word, if they
erred independently, is

$$1 - \prod_{o \ne e} (1 - x_{o}).$$

Multiplied by engine $e$'s number of differing words and summed over recordings, that is the
count to set beside the observed number of its differing words where another engine differs
too.

## Hypotheses 8 to 13 (2 Dec 2026)

Written before anything was counted. The plan is in `hypothesis-tests.md`, "Hypotheses 8 to
13". Hypotheses 8 and 9 each have one main test, on the confirm half of the Supreme Court,
and Holm's correction is applied across the two ($m = 2$). The rest are estimates with
ranges.

### Hypothesis 8: the combined transcript against the best engine

In recording $i$ with $w_i$ record words, a transcript's errors are the wrong, left-out and
added words when it is lined up against the record, $e_i = S_i + D_i + I_i$. With $Q$ for
Qwen3 and $C$ for the combination:

$$d_i = 100\,\frac{e_{iQ} - e_{iC}}{w_i}, \qquad \bar d = \frac{1}{n}\sum_i d_i,$$

$$H_0: \bar d \le 0 \ (\text{the combination is no better}), \qquad H_1: \bar d > 0.$$

The p-value is by sign flips over recordings, as for hypotheses 4 and 5, with $B = 10{,}000$:

$$p = \frac{1 + \#\{\bar d^{*} \ge \bar d\}}{1 + B}.$$

**The size.** The relative gain is taken from the pooled counts,

$$g = 1 - \frac{\sum_i e_{iC}}{\sum_i e_{iQ}},$$

with a 95% range from resampling recordings 2,000 times. The smallest gain worth four
engines was set beforehand at $g = 0.05$.

**The table's rule for overruling Qwen3.** For one pattern, let $a_i$ be the number of its
slots in explore-half recording $i$ where the other group was right, and $q_i$ the number
where Qwen3's group was right. The pattern overrules Qwen3 only if it has at least 500 slots
from at least 20 recordings and

$$\frac{\#\{\textstyle\sum_i a_i^{*} > \sum_i q_i^{*}\}}{2000} \ge 0.975,$$

where the starred sums are over recordings resampled with replacement.

**The ceiling (8a).** The same error rate for a transcript that takes, at every slot, the
group that matches the record whenever one does, and Qwen3's otherwise.

### Hypothesis 9: is the line closer than the average?

For recording $i$, $x_i$ is the share of Qwen3's slots another engine disputes and $y_i$ is
Qwen3's error rate in percent. The line $\hat y = a + b x$ is fitted by least squares on the
explore half, where the mean error rate is $\bar y_E$. On the confirm half:

$$d_i = |y_i - \bar y_E| - |y_i - (a + b x_i)|, \qquad H_0: \bar d \le 0, \qquad H_1: \bar d > 0,$$

with the same sign-flip p-value. Reported with it: Spearman's rank correlation of $x$ and
$y$ on the confirm half, the share of variation explained there,
$1 - \sum_i (y_i - a - b x_i)^2 / \sum_i (y_i - \bar y_E)^2$, and the share of the worst
tenth of recordings by $y$ that are in the top fifth by $x$. Ranges by resampling recordings.

### Hypothesis 10: the flag's work and its catch

Over the recordings of one data set, with $n$ Qwen3 words, $f$ of them flagged, $E$ error
words of Qwen3's against the record (each wrong, added or left-out word counts one) and
$E_f$ of those on flagged slots:

$$\text{work} = \frac{f}{n}, \qquad \text{catch} = \frac{E_f}{E}, \qquad
\text{left over} = \frac{E - E_f}{n - f}.$$

Left-out words sit in a gap. They count as caught only if another engine wrote something in
that gap. Ranges by resampling recordings.

### Hypotheses 11 to 13

- **11.** The logistic regression of `findings/error-model/`, unchanged: one observation per
  record word per engine, a term per recording, standard errors clustered by recording. The
  odds ratio for a condition is $e^{\beta}$ and its 95% interval is
  $e^{\beta \pm 1.96\,\mathrm{se}}$.
- **12.** With $s$ one-for-one wrong words and $s_3$ of them belonging to a pair (record
  word, written word) that occurs at least three times in the same recording, the share is
  $s_3 / s$, pooled over recordings, with a range from resampling recordings.
- **13.** In each speed band, errors over record words for each engine, pooled, with a range
  from resampling recordings.

## Hypothesis 14: a learned model in place of the table (plan, 4 Dec 2026)

At a slot $s$ where the engines do not all agree, let $C_s$ be the different things written
there and $q_s \in C_s$ Qwen3's own (at a gap, "nothing"). A classifier gives each candidate
$c \in C_s$ a score $\hat p(c) \approx P(c = \text{the record's words at } s)$ from features
that do not use the record. With a margin $m \ge 0$ the combined transcript takes

$$\hat c_s = \begin{cases} c^* & \text{if } \hat p(c^*) > \hat p(q_s) + m \\ q_s & \text{otherwise} \end{cases}
\qquad c^* = \arg\max_{c \in C_s} \hat p(c).$$

Cross-validation: the 130 explore-half recordings are cut into 5 folds of whole recordings.
For each setting, each fold's recordings are combined by a model fitted on the other four, and
the score is the pooled error rate $100 \cdot \sum_r (S_r + D_r + I_r) / \sum_r N_r$ over all 130.

Test, on the 64 recordings of October Term 2016: $d_r = e_r^{\text{table}} - e_r^{\text{model}}$,
with $e_r = 100 (S_r + D_r + I_r)/N_r$. The statistic is $\bar d$, and the one-sided p-value is
the share of 10,000 random sign flips of the $d_r$ whose mean is at least $\bar d$ (as for
hypothesis 8). The relative gain reported is $1 - \sum_r E_r^{\text{model}} / \sum_r E_r^{\text{table}}$,
with a 95% range from resampling recordings.

## Severity measures (plan, 4 Dec 2026)

A sentence pair $i$ is sentence $s$ of the reference as engine $e$ wrote it. Let $d_i$ be its
embedding distance (1 - cosine), $c_i$ the NLI model's chance of a contradiction (worked out
only where a negation word is on one side only, $g_i = 1$), and $\varnothing_i = 1$ if the
engine wrote nothing.

**Measure 1.** With $\tau = 0.0917$:

$$m_i = \mathbb{1}\left[\varnothing_i = 1 \ \text{ or } \ d_i > \tau \ \text{ or } \ (g_i = 1 \text{ and } c_i > 0.5)\right].$$

For engine $e$ on a data set with recordings $r$, sentences $S_r$ and audio hours $H_r$:

$$M_e^{100} = 100 \cdot \frac{\sum_r \sum_{i \in S_r} m_i}{\sum_r |S_r|}, \qquad
M_e^{\text{hour}} = \frac{\sum_r \sum_{i \in S_r} m_i}{\sum_r H_r}.$$

**Measure 2.** For a sentence pair with at least one error, a classifier gives
$\hat p_i(k) \approx P(\text{severity}_i = k)$ for $k = 0, \dots, 4$ from factors $x_i$ that use
no judge. With $E_r$ the error sentences of recording $r$:

$$\text{profile}_e(k) = \frac{\sum_r \sum_{i \in E_r} \hat p_i(k)}{\sum_r |E_r|}, \qquad
\text{serious}_e^{\text{hour}} = \frac{\sum_r \sum_{i \in E_r} \left(\hat p_i(3) + \hat p_i(4)\right)}{\sum_r H_r}.$$

**The sample.** Sentence pair $i$ in group $h$ of a cell and half is drawn with chance
$\pi_i = n_h / N_h$ ($n_h$ drawn of $N_h$ there), and has weight $w_i = 1/\pi_i$. The judged
profile of all error sentences is

$$\widehat{\text{profile}}(k) = \frac{\sum_{i \in \text{sample}} w_i \, \mathbb{1}[y_i = k]}{\sum_{i \in \text{sample}} w_i},$$

with $y_i$ the judge's severity. The model is fitted by minimising the weighted log loss
$-\sum_i w_i \log \hat p_i(y_i)$ on the explore half, with the setting chosen by 5-fold
cross-validation over whole recordings.

**The check, on the confirm part.** Within one level:
$\sum_i w_i \mathbb{1}[|\hat k_i - y_i| \le 1] / \sum_i w_i$ with $\hat k_i = \arg\max_k \hat p_i(k)$.
Serious or not: the area under the curve of $\hat p_i(3) + \hat p_i(4)$ against
$\mathbb{1}[y_i \ge 3]$, weighted. The two judges' agreement on the same sentences, by the same
two figures, is the bar.

**Ranges.** All 95% ranges come from resampling whole recordings 2,000 times (for the sample,
within data set and half), as elsewhere.

**Against word error rate.** Per data set, Spearman's rank correlation across recordings
between an engine's word error rate and each measure; and the ratio of the worst engine to the
best on each.
