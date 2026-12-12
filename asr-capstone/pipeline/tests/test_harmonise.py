"""The fixes that stop the comparison inventing differences.

Every case here is a real spot from the hand review of 157 flagged rows
(`flagged-spots-review.md`).
"""

import pytest

from scotus_asr.scoring.align import align_words


def errors(reference: str, hypothesis: str, rule: str, harmonise: bool = True) -> int:
    a = align_words(reference.split(), hypothesis.split(), rule, harmonise=harmonise)
    return a.substitutions + a.deletions + a.insertions


SAME_WORDS = [
    ("granted under 3553(e). And that", "granted under 3553E. And that"),
    ("One is 1252(b)(9), which", "One is 1252 B9, which"),
    ("28 U.S.C. 2254(d)", "28 USC 2254 d"),
    ("their e-mails in storage", "their emails in storage"),
    ("adopted Respondents' view", "adopted respondent's view"),
    ("there's been no change", "there has been no change"),
    ("All right. Suppose", "Alright. Suppose"),
    ("non-Article III judge", "non-Article 3 judge"),
    ("So $10 times 200", "So 10 dollars times 200"),
    ("the Mt. Healthy framework", "the Mount Healthy framework"),
    ("Uh-huh. So", "Mm-hmm. So"),
    # The engines' word timings split some words at punctuation.
    ("while U.S. Government officials", "while U .S. government officials"),
    ("paid $5,000 for", "paid $5 ,000 for"),
    ("Justice O'Connor, says", "Justice O 'Connor, says"),
]


def test_a_stammer_is_not_joined_into_a_roman_numeral():
    # "ii" is in the vocabulary (Title II), but "I -- I" is two words.
    a = align_words("Now, I -- I think".split(), "now i think".split(), "standard",
                    harmonise=True, vocabulary={"ii", "now", "i", "think"})
    assert a.reference.tokens == ["now", "i", "i", "think"]
    assert a.deletions == 1


def test_a_leading_space_on_a_machine_word_does_not_hide_it():
    # Whisper stores " arm's" with a space in front.
    a = align_words(["the", "arm's", "length"], ["the", " arm's", "length"], "standard", harmonise=True)
    assert a.substitutions + a.deletions + a.insertions == 0


@pytest.mark.parametrize("rule", ["standard", "lowercase_nopunct"])
@pytest.mark.parametrize("reference,hypothesis", SAME_WORDS)
def test_differences_nobody_could_hear_are_not_counted(reference, hypothesis, rule):
    assert errors(reference, hypothesis, rule) == 0


@pytest.mark.parametrize("rule", ["standard", "lowercase_nopunct", "verbatim"])
def test_real_differences_still_count(rule):
    # Words really left out. The benchmark rule expands "it's" to "it is", so
    # there it is three words, not two.
    assert errors("it's a basic question", "basic question", rule) == (3 if rule == "standard" else 2)
    # A real mishearing.
    assert errors("the breadth or", "the breath or", rule) == 1


def test_verbatim_forgives_only_how_a_compound_is_written():
    assert errors("in rule-making, of course", "in rule making, of course", "verbatim") == 0
    assert errors("their e-mails in storage", "their emails in storage", "verbatim") == 0
    # Style is part of a record, so these still count under verbatim.
    assert errors("non-Article III judge", "non-Article 3 judge", "verbatim") == 1
    assert errors("adopted Respondents' view", "adopted respondent's view", "verbatim") == 1


def test_off_by_default_so_old_figures_reproduce():
    assert errors("granted under 3553(e). And that", "granted under 3553E. And that",
                  "standard", harmonise=False) == 1


# Noah's common-sense rules, 21 Nov 2026: citations, case names, numbers, spacing.
NOAH_SAME = [
    ("at page 170.70 of the", "at page 17070 of the"),
    ("at page 170.70 of the", "at page 170 70 of the"),
    ("under section 375(a) the", "under section 3 75 A the"),
    ("under section 375(a) the", "under section 375 subsection A the"),
    ("under section 375(a) the", "under section 375, sub A, the"),
    ("in Phillips v. Jones the", "in Phillips versus Jones the"),
    ("in Phillips v. Jones the", "in Phillips vs. Jones the"),
    ("in Phillips versus Jones the", "in Phillips vs Jones the"),
    ("Rudolph the red-nosed reindeer", "Rudolph the red nosed reindeer"),
    ("Rudolph the rednosed reindeer", "Rudolph the red-nosed reindeer"),
    ("open 24/7 now", "open 247 now"),
    ("at 8:30 then", "at 8.30 then"),
    ("the U S C says", "the USC says"),
]


@pytest.mark.parametrize("rule", ["standard", "lowercase_nopunct"])
@pytest.mark.parametrize("reference,hypothesis", NOAH_SAME)
def test_writing_choices_in_citations_and_numbers_are_not_counted(reference, hypothesis, rule):
    assert errors(reference, hypothesis, rule) == 0


@pytest.mark.parametrize("reference,hypothesis,count", [
    ("there are a lot of", "there area lot of", 2),       # two words that spell one
    ("and so on today", "and soon today", 2),
    ("under the Re test", "under there test", 2),
    ("it grew 2.3 percent", "it grew 23 percent", 1),     # a decimal point is heard
    ("as set out in subsection (a) the", "as set out in (a) the", 1),  # not in a citation
    ("our cash flow was", "our cashflow was", 2),        # counted unless the list says same
])
def test_different_words_that_spell_the_same_still_count(reference, hypothesis, count, monkeypatch):
    from scotus_asr.scoring import harmonise
    monkeypatch.setattr(harmonise, "_pairs", set())   # as if the pair list were empty
    assert errors(reference, hypothesis, "standard") == count


def test_the_pair_list_follows_noahs_verdict_then_the_suggestion(tmp_path, monkeypatch):
    from scotus_asr.scoring import harmonise
    f = tmp_path / "pairs.csv"
    f.write_text("\n".join([
        "split,closed,verdict,suggested",
        "cash flow,cashflow,,same",            # unmarked: follows the suggestion
        "every day,everyday,,your call",       # unmarked grammar pair: forgiven
        "on to,onto,,different",               # unmarked: counted
        "in so far,insofar,same,different",    # Noah's mark wins
        "may be,maybe,different,same",
    ]) + "\n", encoding="utf-8")
    monkeypatch.setattr(harmonise, "PAIRS_FILE", f)
    monkeypatch.setattr(harmonise, "_pairs", None)
    assert harmonise.same_pairs() == {("cash flow", "cashflow"), ("every day", "everyday"),
                                      ("in so far", "insofar")}


def test_a_pair_marked_same_is_not_counted(monkeypatch):
    from scotus_asr.scoring import harmonise
    monkeypatch.setattr(harmonise, "_pairs", {("cash flow", "cashflow")})
    assert errors("our cash flow was", "our cashflow was", "standard") == 0
    assert errors("our cashflow was", "our cash flow was", "standard") == 0


def test_verbatim_forgives_spacing_but_not_style():
    assert errors("at page 170.70 of the", "at page 170 70 of the", "verbatim") == 0
    assert errors("the red-nosed reindeer", "the red nosed reindeer", "verbatim") == 0
    # Style is part of a record.
    assert errors("in Phillips v. Jones the", "in Phillips versus Jones the", "verbatim") == 1
    assert errors("the Red-nosed reindeer", "the red nosed reindeer", "verbatim") >= 1


def test_the_record_is_never_reshaped():
    # Only the engine's side changes, so every engine is scored on the same record words.
    a = align_words("our cash flow and red-nosed".split(), "our cashflow and rednosed".split(),
                    "standard", harmonise=True)
    assert a.reference.tokens == ["our", "cash", "flow", "and", "red", "nosed"]


def test_a_negation_stays_one_word_swapped():
    # The site's negation cards: the record's "can't" against an engine's "can".
    a = align_words("I can't see it".split(), "I can see it".split(), "standard", harmonise=True)
    assert a.reference.tokens == ["i", "cannot", "see", "it"]
    assert (a.substitutions, a.deletions, a.insertions) == (1, 0, 0)
    assert errors("I cannot see it", "I can not see it", "standard") == 0


@pytest.mark.parametrize("reference,hypothesis", [
    ("I'd gone home", "I had gone home"),
    ("I had gone home", "I'd gone home"),
    ("I'd go home", "I would go home"),
    ("I'd better go", "I had better go"),
    ("he's gone home", "he has gone home"),
    ("it's had effects", "it has had effects"),
    ("it has had effects", "it's had effects"),
    ("we shan't go", "we shall not go"),
    ("at 3 o'clock now", "at 3 o'clock now"),
    ("at five o'clock now", "at 5 o’clock now"),
])
def test_a_contraction_matches_either_word_it_can_stand_for(reference, hypothesis):
    assert errors(reference, hypothesis, "standard") == 0


@pytest.mark.parametrize("reference,hypothesis,count", [
    ("I had gone home", "I would gone home", 1),   # both spelled out: a real difference
    ("it is done", "it has done", 1),
    ("I'd gone home", "I did gone home", 1),        # not a word 'd can stand for
    ("he didn't see it", "he did see it", 1),       # the "not" is left out
])
def test_spelled_out_differences_still_count(reference, hypothesis, count):
    assert errors(reference, hypothesis, "standard") == count
