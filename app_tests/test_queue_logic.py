from datetime import date, timedelta

import pytest

from web_app.queue_logic import (
    MAX_STUDENT_ID_LENGTH,
    AlreadyInQueue,
    AlreadyServing,
    NobodyWaiting,
    QueueError,
    SessionClosed,
    build_whatsapp_url,
    check_can_call,
    check_can_join,
    estimated_wait,
    format_day_label,
    name_key,
    normalize_egypt_phone,
    public_name,
    validate_alert_setting,
)


@pytest.mark.parametrize(
    ("position", "minutes", "expected"),
    [
        (1, 8, 8),
        (2, 8, 16),
        (5, 10, 50),
        (0, 8, 0),
        (-3, 8, 0),
    ],
)
def test_estimated_wait_is_position_times_service_time(position, minutes, expected):
    assert estimated_wait(position, minutes) == expected


def test_name_key_ignores_case_and_extra_spaces():
    assert name_key("  Student A   Name ") == "student a name"
    assert name_key("STUDENT A NAME") == name_key("student a name")


def test_public_name_can_be_hidden():
    assert public_name("Student A", False) == "Student A"
    assert public_name("Student A", True) == "Anonymous"


def test_student_can_join_an_open_queue():
    check_can_join(True, set(), "Student A", "Lab 4 timing")


def test_student_cannot_join_a_closed_queue():
    with pytest.raises(SessionClosed):
        check_can_join(False, set(), "Student A", "Lab 4 timing")


def test_student_cannot_hold_two_places():
    with pytest.raises(AlreadyInQueue):
        check_can_join(True, {"student a"}, "Student A", "Another question")


def test_name_is_required():
    with pytest.raises(QueueError, match="name"):
        check_can_join(True, set(), "   ", "Lab 4 timing")


def test_topic_is_required():
    with pytest.raises(QueueError, match="topic"):
        check_can_join(True, set(), "Student A", "   ")


def test_instructor_can_call_next_when_someone_is_waiting():
    check_can_call(True, ["waiting", "waiting"])


def test_instructor_cannot_call_next_while_someone_is_serving():
    with pytest.raises(AlreadyServing):
        check_can_call(True, ["serving", "waiting"])


def test_instructor_cannot_call_next_on_an_empty_queue():
    with pytest.raises(NobodyWaiting):
        check_can_call(True, [])


def test_a_closed_session_cannot_call_students():
    with pytest.raises(SessionClosed):
        check_can_call(False, ["waiting"])


def test_student_id_is_required_and_blocks_duplicate_id():
    with pytest.raises(QueueError, match="student ID"):
        check_can_join(
            True, set(), "Student A", "Topic", student_id="   ", active_student_ids=set()
        )

    with pytest.raises(AlreadyInQueue):
        check_can_join(
            True,
            set(),
            "Different Name",
            "Topic",
            student_id="2024001",
            active_student_ids={"2024001"},
        )


def test_format_day_label_handles_relative_days():
    ref = date(2026, 12, 2)
    assert format_day_label(ref, today=ref) == "Today"
    assert format_day_label(ref - timedelta(days=1), today=ref) == "Yesterday"
    assert format_day_label(ref + timedelta(days=1), today=ref) == "Tomorrow"
    assert format_day_label(ref + timedelta(days=5), today=ref) == "Mon, 07 Dec"


def test_student_id_max_length_is_15():
    check_can_join(
        True,
        set(),
        "Student A",
        "Topic",
        student_id="1" * MAX_STUDENT_ID_LENGTH,
        active_student_ids=set(),
    )
    with pytest.raises(QueueError, match="at most 15"):
        check_can_join(
            True,
            set(),
            "Student A",
            "Topic",
            student_id="1" * (MAX_STUDENT_ID_LENGTH + 1),
            active_student_ids=set(),
        )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("", None),
        ("   ", None),
        (None, None),
        ("01012345678", "01012345678"),
        ("011-1234-5678", "01112345678"),
        ("012 1234 5678", "01212345678"),
        ("+20 10 1234 5678", "01012345678"),
        ("00201112345678", "01112345678"),
        ("201212345678", "01212345678"),
    ],
)
def test_egyptian_phone_validation_accepts_010_011_012(raw, expected):
    assert normalize_egypt_phone(raw) == expected


@pytest.mark.parametrize(
    "bad_phone",
    ["01512345678", "0101234567", "010123456789", "02123456789", "abc123"],
)
def test_egyptian_phone_validation_rejects_non_standard_numbers(bad_phone):
    with pytest.raises(QueueError, match="010, 011, or 012"):
        normalize_egypt_phone(bad_phone)


def test_build_whatsapp_url_uses_egypt_country_code():
    url = build_whatsapp_url("01012345678", "Sorry cancelled")
    assert url.startswith("https://wa.me/201012345678?text=Sorry")


def test_validate_alert_setting_supports_none_email_and_whatsapp():
    assert validate_alert_setting("none", "anything") == ("none", None)
    assert validate_alert_setting("email", " TA@ECU.EDU.EG ") == ("email", "ta@ecu.edu.eg")
    assert validate_alert_setting("whatsapp", "+20 10 1234 5678") == (
        "whatsapp",
        "01012345678",
    )

    with pytest.raises(QueueError, match="valid email"):
        validate_alert_setting("email", "not-an-email")

    with pytest.raises(QueueError, match="010, 011, or 012"):
        validate_alert_setting("whatsapp", "01512345678")
