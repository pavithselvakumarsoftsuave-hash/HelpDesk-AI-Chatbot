import json
import logging
import uuid
from pathlib import Path

from src.erp.client import ERPClient, TicketPayload

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
TICKETS_LOG_PATH = DATA_DIR / "tickets_stub.jsonl"


class StubERPClient(ERPClient):
    def create_ticket(self, payload: TicketPayload) -> str:
        ticket_id = f"STUB-{uuid.uuid4().hex[:8]}"

        logger.info("Stub ticket created: %s -> %s", ticket_id, payload)

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        record = {"ticket_id": ticket_id, **payload}
        with TICKETS_LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

        return ticket_id
