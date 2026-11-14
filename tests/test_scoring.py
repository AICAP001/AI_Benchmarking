import pytest

from ai_benchmarking.scoring import rank_scores, needs_human_review
from ai_benchmarking.taxonomy import CATEGORIES


def test_all_categories_have_unique_keys_and_prompts():
    assert len(CATEGORIES) == 15
    assert len({cat.key for cat in CATEGORIES}) == len(CATEGORIES)
    assert all(cat.label_zh and cat.prompts and all(cat.prompts) for cat in CATEGORIES)


def test_rank_scores_and_normalize():
    raw = [0.0] * len(CATEGORIES)
    raw[2] = 3.0
    raw[0] = 1.0
    results = rank_scores(raw, top_k=3)
    assert results[0]["key"] == "connector"
    assert results[0]["score"] == 0.75
    assert results[1]["key"] == "busbar"
    assert not needs_human_review(results)


def test_review_flags_ambiguous_result():
    scores = [0.0] * len(CATEGORIES)
    scores[0] = 0.51
    scores[1] = 0.49
    assert needs_human_review(rank_scores(scores))


@pytest.mark.parametrize("scores", [[], [0.0] * 15, [-1.0] * 15, [float('nan')] * 15])
def test_reject_invalid_scores(scores):
    with pytest.raises(ValueError):
        rank_scores(scores)


def test_reject_invalid_topk():
    with pytest.raises(ValueError):
        rank_scores([1.0] * len(CATEGORIES), top_k=0)
