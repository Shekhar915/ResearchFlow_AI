from types import SimpleNamespace

from ResearchFlow.services import research_service as svc


class _FakeGraph:
    def __init__(self, events):
        self.events = events

    def stream(self, state, stream_mode=None):
        yield from self.events


def _chunk(text, node="answer"):
    return ("messages", (SimpleNamespace(content=text), {"langgraph_node": node}))


def _update(node, **data):
    return ("updates", {node: data})


def test_tokens_and_status_events_are_yielded(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([
        _update("analyze_question", research_required=False),
        _chunk("Hello "),
        _chunk("world"),
        _update("answer", final_answer="Hello world"),
    ]))
    events = list(svc.stream_research_events("What is LangGraph?"))
    assert events[0] == ("status", "Analyzed the question")
    assert [t for k, t in events if k == "token"] == ["Hello ", "world"]


def test_final_answer_is_used_when_nothing_was_streamed(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([
        _update("answer", final_answer="Whole answer"),
    ]))
    events = list(svc.stream_research_events("What is LangGraph?"))
    assert events[-1] == ("token", "Whole answer")


def test_fallback_is_skipped_when_tokens_were_streamed(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([
        _chunk("Streamed"),
        _update("answer", final_answer="Streamed"),
    ]))
    tokens = [t for k, t in svc.stream_research_events("What is LangGraph?") if k == "token"]
    assert tokens == ["Streamed"]


def test_tokens_from_other_nodes_are_ignored(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([
        _chunk("internal notes", node="research"),
        _chunk("Visible", node="answer"),
    ]))
    tokens = [t for k, t in svc.stream_research_events("What is LangGraph?") if k == "token"]
    assert tokens == ["Visible"]


def test_unknown_node_gets_a_generic_status_label(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([_update("custom_step")]))
    events = list(svc.stream_research_events("What is LangGraph?"))
    assert events == [("status", "Finished custom_step")]


def test_stream_research_yields_only_answer_text(monkeypatch):
    monkeypatch.setattr(svc, "main_graph", _FakeGraph([
        _update("analyze_question", research_required=False),
        _chunk("Only "),
        _chunk("text"),
    ]))
    assert list(svc.stream_research("What is LangGraph?")) == ["Only ", "text"]
