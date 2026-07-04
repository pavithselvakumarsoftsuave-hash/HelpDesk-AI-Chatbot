import requests

from src.erp.client import ERPClient, TicketPayload

# TODO: not wired in yet. Needs from the ERP admin (erp.softsuave.in):
#   1. An API key + API secret (Frappe: User > API Access > Generate Keys).
#   2. Confirmation of which doctype handles IT support tickets:
#      standard "Issue", the Helpdesk app's "HD Ticket", or a custom doctype.
# Once available, set FRAPPE_API_KEY / FRAPPE_API_SECRET / FRAPPE_TICKET_DOCTYPE
# in .env and switch the app to use FrappeERPClient instead of StubERPClient.


class FrappeERPClient(ERPClient):
    def __init__(self, base_url: str, api_key: str, api_secret: str, doctype: str):
        self.base_url = base_url.rstrip("/")
        self.doctype = doctype
        self._headers = {
            "Authorization": f"token {api_key}:{api_secret}",
            "Content-Type": "application/json",
        }

    def create_ticket(self, payload: TicketPayload) -> str:
        response = requests.post(
            f"{self.base_url}/api/resource/{self.doctype}",
            headers=self._headers,
            json={
                "subject": payload["summary"],
                "description": payload["details"],
                "category": payload["category"],
            },
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["data"]["name"]
