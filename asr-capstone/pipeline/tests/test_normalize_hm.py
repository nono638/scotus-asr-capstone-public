"""Every spelling of the "hm" sound is a filler on the benchmark rule (13 Nov 2026)."""

from scotus_asr.scoring.normalize import NORMALIZERS, normalize_tokens


def test_hm_spellings_are_fillers():
    std = NORMALIZERS["standard"]
    for word in ["hm", "Hm.", "hmm", "hmmm", "Mm", "mm", "mmmm", "mhm"]:
        assert std(word) == "", word


def test_words_that_only_look_close_stay():
    std = NORMALIZERS["standard"]
    assert std("hmm, I'm home") == "i am home"
    assert std("m") == "m"
    assert std("ham hymn mum") == "ham hymn mum"


def test_tokens_keep_their_places():
    got = normalize_tokens(["Hm,", "that", "is", "hmmm", "right"], "standard")
    assert got.tokens == ["that", "is", "right"]
