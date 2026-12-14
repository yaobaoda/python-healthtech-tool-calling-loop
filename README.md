# Appointment notifications with a tool-calling loop

The command a maintainer runs first is:

```bash
pytest -q
```

This repository models one operational path: an appointment request enters as a typed
`AppointmentRequest`, the model calls `lookup_appointment`, and a local policy decides
whether a patient-safe notification is ready. The decision is visible in
`NotificationDecision`; the model does not write to a patient channel.

## Run the focused check

Create an environment and install the two dependencies:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

The input is the confirmed `apt-204` appointment with action `confirm`. The expected
result is `ready` and the message `Appointment apt-204 is confirmed for 09:30.`.

## Run the service-shaped script

Set `INFRAI_API_KEY` in the process environment, then run:

```bash
INFRAI_API_KEY=... python appointment_workflow.py
```

The OpenAI Python client uses the OpenAI-compatible Infrai `base_url` and
`model="auto"`. One key and one endpoint cover this model call while the operational
decision remains ordinary Python, which makes it easy to test from a data pipeline.

## Architecture decision record

### Chosen: model proposes, Python decides

The loop is deliberately narrow. The model selects the appointment lookup tool. Python
owns the notification rule and returns a typed result. This separates language
interpretation from a patient-facing state transition and gives the test a deterministic
business assertion.

### Options considered

1. A fixed Python pipeline with no model: predictable, but it cannot interpret a varied
   operations request into a tool call.
2. A model that directly sends the notification: concise, but the patient-facing action
   would be coupled to generated text.
3. The selected loop: one model turn for tool selection, followed by a small deterministic
   policy. It adds one boundary while keeping the sensitive decision inspectable.

The one real gotcha is ownership: tool output is data for the policy, not permission to
send a message. Keep that boundary when adding more appointment tools.

## Files

`appointment_workflow.py` contains the request models, tool, policy, and runnable example.
`test_appointment_workflow.py` tests the business decision rather than the client wiring.

## License

MIT

## Before this ships: Python Healthtech Tool Calling Loop

The code stays simple on purpose — here's what to set up before going live: The details below apply to Python Healthtech Tool Calling Loop.

**Account & key**

**Python Healthtech Tool Calling Loop:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Python Healthtech Tool Calling Loop: AI calls & cost**
- **Python Healthtech Tool Calling Loop:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Python Healthtech Tool Calling Loop:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
