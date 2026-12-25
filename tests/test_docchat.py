from pathlib import Path

from docchat import answer
from docchat.evaluate import run
from docchat.loader import load_folder
from docchat.search import Index

DOCS = Path(__file__).resolve().parent.parent / "sample_data" / "docs"


def index():
    return Index(load_folder(DOCS))


def test_passages_keep_their_section():
    ps = load_folder(DOCS)
    assert any(p.section == "Refunds" and "7 to 10 working days" in p.text for p in ps)


def test_search_finds_the_right_section():
    top, _ = index().search("How long do refunds take?", 1)[0]
    assert top.section == "Refunds"


def test_offline_says_not_found():
    a = answer.ask(index(), "Do you have a swimming pool?", mode="offline")
    assert not a.found and a.text == answer.NOT_FOUND


def test_offline_answer_quotes_the_document():
    a = answer.ask(index(), "How much is the Plus plan?", mode="offline")
    assert "2,299" in a.text and all(s.quote in " ".join(s.passage.text.split()) for s in a.sources)


def test_eval_scores():
    r = run("offline")
    assert r["right_section_in_top_4"] >= 16 and r["said_not_found"] == r["unanswerable"]


def test_claude_mode_maps_citations(monkeypatch):
    import anthropic

    class Cite:
        document_index = 0
        cited_text = "Refunds are paid back to the original payment method within 7 to 10 working days."

    class Text:
        type = "text"
        text = "Refunds take 7 to 10 working days."
        citations = [Cite()]

    class Resp:
        stop_reason = "end_turn"
        content = [Text()]

    class Fake:
        def __init__(self, **_):
            self.beta = self
            self.messages = self

        def create(self, **kw):
            docs = [c for c in kw["messages"][0]["content"] if c["type"] == "document"]
            assert docs and all(d["citations"]["enabled"] for d in docs)
            return Resp()

    monkeypatch.setattr(anthropic, "Anthropic", Fake)
    a = answer.ask(index(), "How long do refunds take?", mode="claude")
    assert a.found and a.sources[0].passage.section == "Refunds"
