from src.chat import service


def test_new_session_starts_empty():
    history = service.get_history("session-a")
    assert history == []


def test_append_turn_persists_to_same_session():
    service.append_turn("session-b", "user", "my headset mic isn't working")
    service.append_turn("session-b", "assistant", "Is it a USB or wireless headset?")
    service.append_turn("session-b", "user", "USB")

    history = service.get_history("session-b")

    assert len(history) == 3
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "my headset mic isn't working"
    assert history[2]["content"] == "USB"


def test_sessions_are_isolated_from_each_other():
    service.append_turn("session-c", "user", "hello from c")
    service.append_turn("session-d", "user", "hello from d")

    assert service.get_history("session-c")[0]["content"] == "hello from c"
    assert service.get_history("session-d")[0]["content"] == "hello from d"
