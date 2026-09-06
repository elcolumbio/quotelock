"""Stage 2: out-of-list index → not covered."""

from quotelock.check import stage2


def test_out_of_list_index_becomes_not_covered():
    stage1 = {
        "sentence": "Die Würde des Menschen ist unantastbar.",
        "outcome": "passage_match",
        "passages": [
            {
                "index": 0,
                "coordinate": "GG:Art 1",
                "text": "Die Würde des Menschen ist unantastbar.",
                "text_fingerprint": "abc",
                "link": "https://example.test/gg/__1.html",
                "rank": {
                    "code": "binding_law",
                    "label": "binding law",
                    "numeric": 100,
                    "binds": "binds everyone",
                },
            }
        ],
        "rank": {
            "code": "binding_law",
            "label": "binding law",
            "numeric": 100,
            "binds": "binds everyone",
        },
    }
    model = stage2.ForcedIndexModel(99)  # outside list of length 1
    result = stage2.refute(stage1, model=model)
    assert result["outcome"] == stage2.OUTCOME_NOT_COVERED
    assert "outside presented list" in result["note"]


def test_negative_index_not_covered():
    stage1 = {
        "sentence": "x",
        "outcome": "passage_match",
        "passages": [
            {
                "index": 0,
                "coordinate": "A:1",
                "text": "hello",
                "text_fingerprint": "x",
                "link": None,
                "rank": {"code": "own_paper", "label": "own", "numeric": 10, "binds": "us"},
            }
        ],
        "rank": {"code": "own_paper", "label": "own", "numeric": 10, "binds": "us"},
    }
    result = stage2.refute(stage1, model=stage2.ForcedIndexModel(-1))
    assert result["outcome"] == stage2.OUTCOME_NOT_COVERED


def test_model_may_not_change_rank():
    stage1 = {
        "sentence": "Die Würde des Menschen ist unantastbar und Verpflichtung.",
        "outcome": "passage_match",
        "passages": [
            {
                "index": 0,
                "coordinate": "GG:Art 1",
                "text": "Die Würde des Menschen ist unantastbar. Sie zu achten und zu schützen ist Verpflichtung aller staatlichen Gewalt.",
                "text_fingerprint": "abc",
                "link": "https://example.test/",
                "rank": {
                    "code": "binding_law",
                    "label": "binding law",
                    "numeric": 100,
                    "binds": "binds everyone",
                },
            }
        ],
        "rank": {
            "code": "binding_law",
            "label": "binding law",
            "numeric": 100,
            "binds": "binds everyone",
        },
    }
    result = stage2.refute(stage1, model=stage2.ForcedIndexModel(0))
    assert result["outcome"] == stage2.OUTCOME_CONFIRMED
    assert result["rank"]["code"] == "binding_law"
    assert result["rank"]["numeric"] == 100
