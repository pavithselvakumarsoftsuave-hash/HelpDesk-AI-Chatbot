from src.erp.stub import StubERPClient
from src.rag.retriever import retrieve

_erp_client = StubERPClient()

CREATE_TICKET_TOOL = {
    "type": "function",
    "function": {
        "name": "create_ticket",
        "description": (
            "Escalate to a support ticket when the issue needs hands-on repair, "
            "hardware replacement, admin access, or stays unclear after diagnosis."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {"type": "string", "description": "One-line issue summary."},
                "details": {
                    "type": "string",
                    "description": "Symptoms, Q&A so far, and steps already tried.",
                },
                "category": {"type": "string", "description": "e.g. audio, network, printer, login."},
            },
            "required": ["summary", "details", "category"],
        },
    },
}

SEARCH_POLICY_HANDBOOK_TOOL = {
    "type": "function",
    "function": {
        "name": "search_policy_handbook",
        "description": "Search the Soft Suave Employee Handbook for company policy/HR content.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Policy question or topic."},
            },
            "required": ["query"],
        },
    },
}


def dispatch_tool_call(name: str, args: dict) -> dict:
    if name == "create_ticket":
        ticket_id = _erp_client.create_ticket(
            {
                "summary": args.get("summary") or "Unspecified issue",
                "details": args.get("details") or "No further detail provided by the agent.",
                "category": args.get("category") or "general",
            }
        )
        return {"ticket_id": ticket_id}

    if name == "search_policy_handbook":
        query = args.get("query") or ""
        results = retrieve(query, top_k=3)
        return {
            "results": [
                {"section": r["title"], "text": r["text"]} for r in results
            ]
        }

    raise ValueError(f"Unknown tool call: {name}")
