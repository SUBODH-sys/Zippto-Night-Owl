"""Run from the project root with python tests/test_dashboard_chat.py."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_chat():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py")).run(timeout=30)
    assert not app.exception and len(app.tabs) == 3
    cases = [
        ("Show my KPI summary", "29,343"),
        ("What was Bengaluru’s night margin?", "−₹1.77"),
        ("Did free delivery work?", "14.85%"),
        ("Do night users order more during the day?", "3.439"),
        ("Forecast the next four weeks", "14,152"),
        ("Repeat rate for SBEN01", "33.43%"),
        ("How many orders in Hyderabad in week 8 for free delivery?", "298"),
        ("Day orders", "144,383"),
        ("Delhi night orders", "couldn't match"),
        ("How many orders in weeks 2 and 3?", "Select one week"),
        ("What is the forecast for Mumbai?", "Only the four-week forecast"),
        ("Margin for control and free delivery", "Choose one group"),
        ("Orders in week 9", "Historical weeks"),
        ("What is the refund rate?", "outside this chat"),
    ]
    for question, expected in cases:
        app.chat_input[0].set_value(question).run(timeout=20)
        assert not app.exception
        reply = app.session_state["owl_history"][-1][1]
        assert expected in reply, (question, reply)
    assert len(app.session_state["owl_history"]) == 10
    app.selectbox[0].select("Hyderabad").run(timeout=20)
    app.button[0].click().run(timeout=20)
    assert "5,061" in app.session_state["owl_history"][-1][1]
    app.button[-1].click().run(timeout=20)
    assert not app.exception and not app.session_state["owl_history"]
    print(f"{len(cases)} prompts, history limit, sidebar selection and reset passed")


if __name__ == "__main__":
    test_chat()
