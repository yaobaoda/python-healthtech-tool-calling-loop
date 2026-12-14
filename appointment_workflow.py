"""A small tool-calling workflow for appointment operations."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from typing import Any, Callable

from openai import OpenAI


@dataclass(frozen=True)
class AppointmentRequest:
    patient_id: str
    appointment_id: str
    requested_action: str


@dataclass(frozen=True)
class NotificationDecision:
    status: str
    message: str


def lookup_appointment(appointment_id: str) -> dict[str, str]:
    """Return the operational record that the agent is allowed to inspect."""
    records = {
        "apt-204": {"appointment_id": "apt-204", "status": "confirmed", "window": "09:30"},
    }
    return records.get(appointment_id, {"appointment_id": appointment_id, "status": "unknown", "window": ""})


def decide_notification(record: dict[str, str], requested_action: str) -> NotificationDecision:
    """Make the patient-safe business decision outside the model."""
    if requested_action != "confirm":
        return NotificationDecision("needs_review", "The requested action needs an operations review.")
    if record.get("status") != "confirmed":
        return NotificationDecision("needs_review", "The appointment is not confirmed, so no patient notice was sent.")
    return NotificationDecision("ready", f"Appointment {record['appointment_id']} is confirmed for {record['window']}.")


def run_workflow(request: AppointmentRequest, client: OpenAI | None = None) -> NotificationDecision:
    """Run one model/tool turn, then apply the deterministic notification policy."""
    ai = client or OpenAI(base_url="https://api.infrai.cc/v1", api_key=os.environ["INFRAI_API_KEY"])
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": "Use lookup_appointment before proposing a patient notification."},
        {"role": "user", "content": json.dumps(asdict(request))},
    ]
    tools = [{
        "type": "function",
        "function": {
            "name": "lookup_appointment",
            "description": "Read one appointment operational record.",
            "parameters": {
                "type": "object",
                "properties": {"appointment_id": {"type": "string"}},
                "required": ["appointment_id"],
                "additionalProperties": False,
            },
        },
    }]
    response = ai.chat.completions.create(model="auto", messages=messages, tools=tools)
    choice = response.choices[0].message
    if not choice.tool_calls:
        return NotificationDecision("needs_review", "The workflow did not receive an appointment lookup.")
    call = choice.tool_calls[0]
    arguments = json.loads(call.function.arguments)
    record = lookup_appointment(arguments["appointment_id"])
    return decide_notification(record, request.requested_action)


def main() -> None:
    request = AppointmentRequest("patient-17", "apt-204", "confirm")
    print(run_workflow(request))


if __name__ == "__main__":
    main()
