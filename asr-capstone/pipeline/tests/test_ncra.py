"""The NCRA normalizer, checked against the examples in the NCRA's own grading guide.

Every pair marked "0 errors" in "What is an Error?" (March 2026) must normalize to
the same text, and every pair marked with errors must still differ - unless the
error is one a normalizer cannot see, which the module says and these tests note.
"""

import pytest

from scotus_asr.scoring.ncra import ncra_normalize


def same(a: str, b: str, **options) -> bool:
    return ncra_normalize(a, **options) == ncra_normalize(b, **options)


# The guide's "0 errors" examples, and its list of things not counted.
NOT_ERRORS = [
    ("May one, nineteen fifty one.", "May 1, 1951"),                     # rule 11
    ("Items one through ten", "Items 1- 10"),                            # rule 12
    ("There are four and a half slices.", "There are 4 and a half slices."),
    ("There are four and a half slices.", "There are 4 1/2 slices."),
    ("five foot six", "5' 6."),
    ("five foot six", "5 foot 6"),
    ("The accident happened at one in the afternoon.", "The accident happened at 1 in the afternoon."),  # rule 16
    ("The accident happened at one in the afternoon.", "The accident happened at 1:00 in the afternoon."),
    ("one o'clock", "1:00"),
    ("one o'clock", "1 o'clock"),
    ("one o'clock", "1:00 o'clock"),
    ("May 1", "May 1st"),                                                # note C
    ("May 22", "May 22nd"),
    ("May first", "May 1"),
    ("Ms. Smith", "Miss Smith"),                                         # note H
    ("the President of the State", "the president of the state"),        # note B
    ("If you read the note, you will see.", "If you read, the note you will see."),  # note A
]

# The guide's error examples.
ERRORS = [
    ("I didn't see the car until we hit.", "I didn't notice any vehicle until we hit."),
    ("Let me check the dates.", "Let me check the date."),
    ("In other words, you acted as a clerk.", "In other words, you act as a clerk."),
    ("I drove and he slept.", "I drove. He slept."),
    ("Yes.", "Yes, sir."),
    ("Then when he started", "When he then started"),
    ("hospital", "hotpital"),
    ("It would come in time.", "It would come time."),
    ("Mr. Smith followed me home.", "Mr. Jones followed me home."),
    ("I don't know.", "I do not know."),                                 # rule 9
    ("May 1, 1951", "May 1, 1815"),                                      # rule 11
    ("One hundred forty three dollars, sixty cents.", "143.60"),         # missing $ sign
    ("One hundred forty three dollars, sixty cents.", "$142.40"),
    ("One hundred forty three dollars, sixty cents.", "$143.06"),
    ("five foot six", "5' 6\""),                                         # rule 12
    ("CIA", "Central Intelligence Agency"),                              # rule 14
    ("I have worked for the FBI", "I have worked for the CIA"),
    ("The high school dropout rate", "The high school drop out rate"),   # rule 15
    ("Ms. Smith", "Mrs. Smith"),                                         # note H
    ("A. Do you mean now?\nQ. Yes.", "A. Do you mean now?\nYes."),       # rule 10
]


@pytest.mark.parametrize("a,b", NOT_ERRORS)
def test_not_errors_normalize_the_same(a, b):
    assert same(a, b), (ncra_normalize(a), ncra_normalize(b))


@pytest.mark.parametrize("a,b", ERRORS)
def test_errors_still_differ(a, b):
    assert not same(a, b), ncra_normalize(a)


def test_money_in_words_matches_the_figure():
    assert same("One hundred forty three dollars, sixty cents.", "$143.60")


@pytest.mark.parametrize("a,b", [
    ("I couldn't; I was asleep.", "I couldn't I was asleep."),
    ("September 20, 1993, will be the first day", "September 20 1993, will be the first day"),
    ("The library has books, magazines, and tapes.", "The library has books magazines, and tapes."),
])
def test_commas_count_only_when_kept(a, b):
    assert same(a, b)
    assert not same(a, b, punctuation="all")


def test_question_marks_count_with_sentence_punctuation():
    a, b = "Q. What is your name?", "Q. What is your name."
    assert same(a, b)
    assert not same(a, b, punctuation="sentence")


def test_known_limit_inconsistent_number_style():
    # Rule 12 counts "one through 10" as one error; a normalizer cannot see style.
    assert same("Items one through ten", "Items one through 10")


# The yes and no sounds, which Whisper's normalizer collapses or deletes.
def test_yes_and_no_stay_apart():
    assert not same("Uh-huh.", "Huh-uh.")
    assert not same("Uh-huh.", "Uh-uh.")
    assert ncra_normalize("Uh-uh, I didn't.") == "uh-uh i didn't"


@pytest.mark.parametrize("a,b", [
    ("Uh-huh.", "uh huh"), ("Mhm.", "mm-hmm"), ("Mm-hm.", "mm-hmm"), ("Unh-unh.", "uh-uh"),
    ("huh uh", "Huh-uh."),
])
def test_spellings_of_one_sound_match(a, b):
    assert same(a, b)


def test_yes_by_meaning():
    assert not same("mm-hmm", "uh-huh")
    assert same("mm-hmm", "uh-huh", yes_no="meaning")
    assert same("huh-uh", "nuh-uh", yes_no="meaning")


def test_hesitations():
    assert ncra_normalize("Uh, um, I mean, er, hmm") == "i mean"
    assert ncra_normalize("Uh, I mean", fillers="keep") == "uh i mean"


@pytest.mark.parametrize("a,b", [
    ("six oh two", "602"),
    ("nineteen eighty-three", "1983"),
    ("nineteen oh five", "1905"),
    ("twenty twenty-six", "2026"),
    ("two thousand five", "2005"),
    ("ten thirty", "10:30"),
    ("two point five percent", "2.5%"),
    ("one point five million dollars", "$1.5 million"),
    ("a hundred", "100"),
    ("twenty-two", "22"),
    ("the first day", "the 1st day"),
    ("the U.S. said", "the US said"),
    ("colour", "color"),
    ("OK", "okay"),
    ("Mr. Jones", "Mister Jones"),
    ("Brown v. Board", "Brown versus Board"),
    ("granted under 3553(e). And", "granted under 3553E and"),
    ("JUSTICE THOMAS: Well, counsel", "Well, counsel"),
    ("(Laughter.) So", "So"),
    ("in Case 11681, Harris v. Quinn.", "in Case 11-681, Harris v. Quinn."),
    ("from 1990-1995", "from 1990 through 1995"),
    ("don’t", "don't"),
])
def test_same(a, b):
    assert same(a, b), (ncra_normalize(a), ncra_normalize(b))


def test_us_the_country_is_not_us_the_pronoun():
    assert not same("the U.S. said", "the us said")


def test_numbers_as_spoken_and_as_written():
    assert ncra_normalize("May one, nineteen fifty one.") == "may 1 1951"
    assert ncra_normalize("May one nineteen fifty one") == "may 1 1951"
    assert ncra_normalize("one hundred forty three dollars and sixty cents") == "$143.60"
