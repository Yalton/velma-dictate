import pytest

from velma_dictate.config import DictateConfig
from velma_dictate.replacements import compile_replacements

SEED = {"4.io": "Forgejo", "ForJO": "Forgejo", "Vicuña": "Vikunja",
        "Scylla": "Ancilla", "Papula": "Vapula", "Belly": "Beli"}


def test_seed_names_are_corrected():
    fix = compile_replacements(SEED)
    assert fix("push it to 4.io and file a card in vicuña") == \
        "push it to Forgejo and file a card in Vikunja"
    assert fix("ask SCYLLA, then papula, then forjo.") == \
        "ask Ancilla, then Vapula, then Forgejo."


def test_only_whole_words_match():
    fix = compile_replacements({"Belly": "Beli", "4.io": "Forgejo"})
    assert fix("bellyache and 14.io and 4.iox") == "bellyache and 14.io and 4.iox"
    assert fix("Belly's done") == "Beli's done"


def test_phrases_match_across_whitespace_and_longest_wins():
    fix = compile_replacements({"for jo": "Forgejo", "jo": "Joe"})
    assert fix("open For   JO now, jo") == "open Forgejo now, Joe"


def test_empty_map_leaves_text_alone():
    assert compile_replacements({})("Scylla") == "Scylla"


@pytest.mark.parametrize("bad", [{"": "x"}, {"a": 1}, ["a", "b"]])
def test_bad_maps_are_rejected(bad):
    with pytest.raises((TypeError, ValueError)):
        compile_replacements(bad)


def test_replacements_survive_a_config_save(tmp_path):
    path = tmp_path / "config.json"
    cfg = DictateConfig()
    cfg.replacements = dict(SEED)
    cfg.save(path)
    assert DictateConfig.load(path).replacements == SEED
    assert DictateConfig().replacements == {}
