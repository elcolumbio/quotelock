"""Stage 2 must abstain on uncertain evidence. Use the test corpus only."""

from contextlib import closing
from pathlib import Path

import pytest

from quotelock.check import stage1, stage2
from quotelock.corpus import db
from quotelock.corpus.gii import parse_gii_xml


ROWS = "Beispiele: 1. 347 Euro für Pflegegrad 2, 2. 599 Euro für Pflegegrad 3."


def finding(sentence, *texts):
    passages = [
        {
            "index": i,
            "coordinate": f"demo:{i}",
            "text": text,
            "text_fingerprint": db.text_fingerprint(text),
            "link": f"https://example.test/{i}",
            "rank": {"code": "draft", "numeric": None},
        }
        for i, text in enumerate(texts)
    ]
    return {"sentence": sentence, "outcome": "passage_match", "passages": passages}


@pytest.mark.parametrize(
    ("claim", "passage"),
    [
        ("599 Euro für Pflegegrad 2.", ROWS),
        ("347 Euro für Pflegegrad 3.", ROWS),
        ("347 Euro für Pflegegrad 2.", "1.347 Euro für Pflegegrad 2."),
        ("347 Euro für Pflegegrad 2.", "Nicht 347 Euro für Pflegegrad 2."),
        ("Die Regel gilt.", "Die Regel gilt nicht."),
        ("Die Regel gilt nicht.", "Die Regel gilt."),
        ("The rule applies.", "The rule applies only on Fridays."),
        ("The rule applies.", "The rule applies, unless waived."),
        ("The rule applies.", "The rule applies?"),
        ("Glass panels break.", "Glass doors open."),
        ("", ROWS),
    ],
)
def test_overlap_is_not_evidence(claim, passage):
    result = stage2.refute(finding(claim, passage))
    assert result["outcome"] == "not_covered"
    assert "quotation" not in result


@pytest.mark.parametrize(
    ("claim", "passage"),
    [
        ("347 Euro für Pflegegrad 2.", ROWS),
        ("599 Euro für Pflegegrad 3.", ROWS),
        ("Die Regel gilt.", "(1) Die Regel\ngilt. (2) Weitere Angaben folgen."),
        ("Die Regel gilt nicht.", "Präambel. Die Regel gilt nicht."),
    ],
)
def test_unique_match_keeps_the_literal_passage_and_its_rank(claim, passage):
    source = finding(claim, "Andere Angaben.", passage)
    result = stage2.refute(source)
    assert result["outcome"] == "passage_confirmed"
    assert result["chosen_index"] == 1
    assert result["quotation"]["text"] == passage
    assert result["quotation"]["text_fingerprint"] == db.text_fingerprint(passage)
    assert result["rank"] == source["passages"][1]["rank"]


def test_ties_decline_in_both_orders_even_with_identical_text():
    sentence = "The gate is open."
    other = "Preamble. The gate is open."
    for pair in [(sentence, other), (other, sentence), (sentence, sentence)]:
        result = stage2.refute(finding(sentence, *pair))
        assert result["outcome"] == "not_covered"
        assert result["chosen_index"] is None


def test_gii_anchors_anywhere_in_a_list_do_not_prove_a_pair(tmp_path):
    sample = Path(__file__).parent / "fixtures" / "gg_sample.xml"
    parsed = parse_gii_xml(sample, rank_code="draft", doc_id="demo")
    with closing(db.connect(tmp_path / "demo.db")) as conn:
        db.upsert_document(conn, parsed["document"])
        for passage in parsed["passages"]:
            db.upsert_passage(conn, passage)
        crossed = stage1.check_sentence(conn, "599 Euro für Pflegegrad 2.")
        correct = stage1.check_sentence(conn, "599 Euro für Pflegegrad 3.")
    assert crossed["outcome"] == "passage_match"
    assert stage2.refute(crossed)["outcome"] == "not_covered"
    assert stage2.refute(correct)["outcome"] == "passage_confirmed"


def test_decline_clears_previous_quotation_and_selected_rank():
    source = finding("A sentence.", "Other.")
    source.update(quotation={"text": "old quote"}, rank=source["passages"][0]["rank"])
    result = stage2.refute(source)
    assert result["rank"] is None
    assert "quotation" not in result
    assert result["passages"][0]["rank"]["code"] == "draft"


def test_model_cannot_rewrite_the_source_or_its_rank():
    class Rewriter:
        def choose_index(self, sentence, passages):
            passages[0]["text"] = "Replacement."
            passages[0]["rank"]["code"] = "binding_law"
            return 0

    source = finding("A sentence.", "A sentence.")
    result = stage2.refute(source, model=Rewriter())
    assert result["quotation"]["text"] == "A sentence."
    assert result["rank"]["code"] == "draft"
    assert source == finding("A sentence.", "A sentence.")


@pytest.mark.parametrize("reply", [False, True, 2, "0", {"index": 0}])
def test_only_an_integer_index_into_the_original_list_can_select_evidence(reply):
    class Appender:
        def choose_index(self, sentence, passages):
            passages.append(dict(passages[0], text="Injected."))
            return reply

    source = finding("A sentence.", "A sentence.", "Other.")
    result = stage2.refute(source, model=Appender())
    assert result["outcome"] == "not_covered"
    assert "quotation" not in result
    assert len(source["passages"]) == 2


def test_tie_just_past_presentation_limit_is_not_a_unique_match(tmp_path):
    text = "Die Würde des Menschen ist unantastbar."
    sample = Path(__file__).parent / "fixtures/gg_sample.xml"
    doc = parse_gii_xml(sample, rank_code="draft")
    with closing(db.connect(tmp_path / "test.db")) as conn:
        db.upsert_document(conn, doc["document"])
        for i in range(21):
            sentence = text if i in (0, 20) else "Die Würde des Menschen ist geschützt."
            db.upsert_passage(conn, dict(doc["passages"][0], coordinate=f"test:{i:02}",
                                         text=sentence, text_fingerprint=db.text_fingerprint(sentence)))
        result = stage2.refute(stage1.check_sentence(conn, text))
        assert result["outcome"] == "not_covered"
        assert result["rank"] is None
