from appointment_workflow import decide_notification


def test_confirmed_appointment_is_ready_for_patient_notice() -> None:
    record = {"appointment_id": "apt-204", "status": "confirmed", "window": "09:30"}

    decision = decide_notification(record, "confirm")

    assert decision.status == "ready"
    assert decision.message == "Appointment apt-204 is confirmed for 09:30."


def test_unconfirmed_appointment_stays_out_of_patient_channel() -> None:
    decision = decide_notification({"appointment_id": "apt-205", "status": "pending", "window": ""}, "confirm")

    assert decision.status == "needs_review"
