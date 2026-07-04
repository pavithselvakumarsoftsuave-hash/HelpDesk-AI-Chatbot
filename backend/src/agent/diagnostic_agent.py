import json
from dataclasses import dataclass

from openai import OpenAI

from src.agent.prompts import SYSTEM_PROMPT
from src.agent.tools import CREATE_TICKET_TOOL, SEARCH_POLICY_HANDBOOK_TOOL, dispatch_tool_call
from src.chat import service as chat_service
from src.config import settings

TOOLS = [CREATE_TICKET_TOOL, SEARCH_POLICY_HANDBOOK_TOOL]

_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=settings.openrouter_api_key,
    timeout=20.0,
)

MODEL = settings.openrouter_model
MAX_DIAGNOSTIC_QUESTIONS = 5
MAX_HISTORY_TURNS = 20


@dataclass
class AgentResult:
    reply: str
    resolved: bool
    ticket_id: str | None = None


def _count_assistant_turns(history: list[dict]) -> int:
    return sum(1 for turn in history if turn["role"] == "assistant")


def _build_system_message(questions_asked: int) -> dict:
    remaining = MAX_DIAGNOSTIC_QUESTIONS - questions_asked

    if remaining <= 0:
        budget_notice = (
            f"\n\nIMPORTANT: You have already asked {questions_asked} questions in this "
            "conversation, which is at or over your budget. You MUST NOT ask another "
            "question. On this turn, give the best solution or guidance you haven't already "
            "offered, based on everything you know about this specific issue. If you have "
            "no further solution left to try, or the issue needs hands-on repair or "
            "admin-level access, say so plainly and ask the user if they'd like you to "
            "create a ticket — do not call create_ticket yet; only call it after the user "
            "confirms on their next message. Do not escalate simply because you're out of "
            "questions to ask."
        )
    elif remaining <= 2:
        budget_notice = (
            f"\n\nNOTE: You have asked {questions_asked} questions so far and have only "
            f"{remaining} left in your budget. Wrap up soon: if you have enough information, "
            "move to offering a solution instead of asking another question."
        )
    else:
        budget_notice = ""

    return {"role": "system", "content": SYSTEM_PROMPT + budget_notice}


def handle_message(session_id: str, message: str) -> AgentResult:
    chat_service.append_turn(session_id, "user", message)
    history = chat_service.get_history(session_id)

    questions_asked = _count_assistant_turns(history)
    windowed_history = history[-MAX_HISTORY_TURNS:]
    messages = [_build_system_message(questions_asked), *windowed_history]

    response = _client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        max_tokens=settings.max_tokens,
    )

    choice_message = response.choices[0].message
    tool_calls = choice_message.tool_calls or []

    if not tool_calls:
        reply_text = choice_message.content or ""
        chat_service.append_turn(session_id, "assistant", reply_text)
        return AgentResult(reply=reply_text, resolved=False)

    tool_call = tool_calls[0]
    args = json.loads(tool_call.function.arguments)
    tool_result = dispatch_tool_call(tool_call.function.name, args)

    if tool_call.function.name == "create_ticket":
        ticket_id = tool_result["ticket_id"]
        reply_text = (
            f"I've created ticket {ticket_id} for this issue so a system engineer can follow up."
        )
        chat_service.append_turn(session_id, "assistant", reply_text)
        return AgentResult(reply=reply_text, resolved=True, ticket_id=ticket_id)

    messages.append(
        {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
            ],
        }
    )
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(tool_result),
        }
    )

    follow_up = _client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        max_tokens=settings.max_tokens,
    )
    follow_up_message = follow_up.choices[0].message

    reply_text = follow_up_message.content or ""
    chat_service.append_turn(session_id, "assistant", reply_text)
    return AgentResult(reply=reply_text, resolved=False)
