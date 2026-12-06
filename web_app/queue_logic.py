"""Queue rules that do not depend on Flask or the database."""

import re
from datetime import date, timedelta
from urllib.parse import quote

ACTIVE_STATUSES = ("waiting", "serving")
TAGS = ("Setup", "Debugging", "Concepts", "Review", "Other")
SCHEDULE_STATUSES = ("available", "off", "urgent_off")
DEFAULT_SERVICE_MINUTES = 8
MAX_STUDENT_ID_LENGTH = 15
EGYPT_PHONE_RE = re.compile(r"^01[012]\d{8}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ALERT_CHANNELS = ("none", "email", "whatsapp")


class QueueError(Exception):
    pass


class SessionClosed(QueueError):
    pass


class AlreadyInQueue(QueueError):
    pass


class AlreadyServing(QueueError):
    pass


class NobodyWaiting(QueueError):
    pass


def clean_text(value):
    return " ".join((value or "").split())


def name_key(name):
    return clean_text(name).casefold()


def estimated_wait(position, service_minutes):
    """The brief defines the estimate as position x average service time."""
    if position < 1:
        return 0
    return position * service_minutes


def public_name(name, anonymous):
    return "Anonymous" if anonymous else name


def format_day_label(target_day, today=None):
    """Return Today, Yesterday, Tomorrow, or a readable short date."""
    if target_day is None:
        return "Today"
    ref = today or date.today()
    if target_day == ref:
        return "Today"
    if target_day == ref - timedelta(days=1):
        return "Yesterday"
    if target_day == ref + timedelta(days=1):
        return "Tomorrow"
    return target_day.strftime("%a, %d %b")


def normalize_egypt_phone(raw_phone):
    """Validate and normalize an optional Egyptian mobile number (010, 011, 012)."""
    stripped = re.sub(r"[\s\-().]+", "", (raw_phone or "").strip())
    if not stripped:
        return None

    normalized = stripped
    if normalized.startswith("+20"):
        rest = normalized[3:]
        normalized = rest if rest.startswith("0") else f"0{rest}"
    elif normalized.startswith("0020"):
        rest = normalized[4:]
        normalized = rest if rest.startswith("0") else f"0{rest}"
    elif normalized.startswith("20") and len(normalized) == 12:
        normalized = f"0{normalized[2:]}"

    if not EGYPT_PHONE_RE.match(normalized):
        raise QueueError(
            "Phone number must be a standard Egyptian mobile number "
            "starting with 010, 011, or 012 (11 digits)."
        )
    return normalized


def whatsapp_international_number(phone):
    """Convert a normalized Egyptian 01x number into international WhatsApp digits (201x...)."""
    normalized = normalize_egypt_phone(phone)
    if not normalized:
        return None
    return f"20{normalized[1:]}"


def build_whatsapp_url(phone, message):
    """Build a wa.me click-to-chat URL with a pre-filled message."""
    intl = whatsapp_international_number(phone)
    if not intl:
        return None
    return f"https://wa.me/{intl}?text={quote(message)}"


def validate_alert_setting(channel, destination):
    """Validate an instructor's booking-alert channel ('none', 'email', 'whatsapp')."""
    chosen = (channel or "none").strip().lower()
    if chosen not in ALERT_CHANNELS:
        chosen = "none"
    if chosen == "none":
        return "none", None

    dest = clean_text(destination)
    if chosen == "email":
        if not dest or not EMAIL_RE.match(dest):
            raise QueueError("Please enter a valid email address for new-booking alerts.")
        return "email", dest.lower()

    normalized_phone = normalize_egypt_phone(dest)
    if not normalized_phone:
        raise QueueError(
            "Please enter a valid Egyptian mobile number (010, 011, or 012) for WhatsApp alerts."
        )
    return "whatsapp", normalized_phone


def check_can_join(
    is_open,
    active_name_keys,
    name,
    topic,
    student_id=None,
    active_student_ids=None,
    phone=None,
):
    if not is_open:
        raise SessionClosed("This session is closed, so you cannot join.")
    if student_id is not None:
        cleaned_id = clean_text(student_id)
        if not cleaned_id:
            raise QueueError("Please enter your student ID.")
        if len(cleaned_id) > MAX_STUDENT_ID_LENGTH:
            raise QueueError(
                f"Student ID must be at most {MAX_STUDENT_ID_LENGTH} characters."
            )
    if not clean_text(name):
        raise QueueError("Please enter your name.")
    if not clean_text(topic):
        raise QueueError("Please add a short topic so the instructor knows what you need.")
    if phone is not None:
        normalize_egypt_phone(phone)
    if student_id is not None and name_key(student_id) in (active_student_ids or set()):
        raise AlreadyInQueue("You are already in this queue.")
    if name_key(name) in active_name_keys:
        raise AlreadyInQueue("You are already in this queue.")


def check_can_call(is_open, statuses):
    if not is_open:
        raise SessionClosed("This session is closed.")
    if "serving" in statuses:
        raise AlreadyServing("Finish the current student before calling the next one.")
    if "waiting" not in statuses:
        raise NobodyWaiting("Nobody is waiting right now.")
