import json

from src.erp import stub as stub_module
from src.erp.stub import StubERPClient


def test_create_ticket_writes_to_jsonl_and_returns_id(tmp_path, monkeypatch):
    log_path = tmp_path / "tickets_stub.jsonl"
    monkeypatch.setattr(stub_module, "TICKETS_LOG_PATH", log_path)
    monkeypatch.setattr(stub_module, "DATA_DIR", tmp_path)

    client = StubERPClient()
    ticket_id = client.create_ticket(
        {
            "summary": "Headset mic not detected",
            "details": "USB headset, mic muted at hardware level, unresolved after driver reinstall.",
            "category": "audio",
        }
    )

    assert ticket_id.startswith("STUB-")
    assert log_path.exists()

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1

    record = json.loads(lines[0])
    assert record["ticket_id"] == ticket_id
    assert record["summary"] == "Headset mic not detected"
    assert record["category"] == "audio"
