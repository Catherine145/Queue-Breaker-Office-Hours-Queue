"""Keep interactive demo edits across Vercel serverless containers via the signed cookie."""

from datetime import date, datetime

from flask import current_app, session

from .extensions import db
from .models import (
    BookingAlert,
    CancellationNotification,
    OfficeHoursSession,
    QueueEntry,
    ScheduleEntry,
    SessionAlertSetting,
)

SESSION_KEY = "vercel_demo_sessions"
SCHEDULE_KEY = "vercel_demo_schedule"
NOTIF_KEY = "vercel_demo_notifications"
ALERT_SETTING_KEY = "vercel_demo_alert_settings"
BOOKING_ALERT_KEY = "vercel_demo_booking_alerts"
MAX_STORED_SESSIONS = 4
MAX_STORED_SCHEDULE = 10
MAX_STORED_NOTIFS = 20
MAX_STORED_BOOKING_ALERTS = 20


def is_ephemeral_vercel(app):
    uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    return bool(app.config.get("VERCEL_EPHEMERAL")) and uri.startswith("sqlite")


def _parse_dt(value):
    return datetime.fromisoformat(value) if value else None


def _parse_date(value):
    return date.fromisoformat(value) if value else date.today()


def _dump_dt(value):
    return value.isoformat() if value else None


def save_session_snapshot(office_session):
    """Persist one session and its entries into the signed Flask cookie."""
    if not is_ephemeral_vercel(current_app):
        return

    store = dict(session.get(SESSION_KEY, {}))
    store[str(office_session.id)] = {
        "id": office_session.id,
        "course": office_session.course,
        "instructor": office_session.instructor,
        "location": office_session.location,
        "session_date": _dump_dt(office_session.session_date),
        "start_time": office_session.start_time,
        "end_time": office_session.end_time,
        "avg_minutes": office_session.avg_minutes,
        "passcode": office_session.passcode,
        "is_open": office_session.is_open,
        "created_at": _dump_dt(office_session.created_at),
        "closed_at": _dump_dt(office_session.closed_at),
        "entries": [
            {
                "id": entry.id,
                "student_id": entry.student_id,
                "name": entry.name,
                "phone": entry.phone,
                "topic": entry.topic,
                "tag": entry.tag,
                "answer": entry.answer,
                "anonymous": entry.anonymous,
                "status": entry.status,
                "joined_at": _dump_dt(entry.joined_at),
                "called_at": _dump_dt(entry.called_at),
                "finished_at": _dump_dt(entry.finished_at),
            }
            for entry in office_session.entries
        ],
    }

    while len(store) > MAX_STORED_SESSIONS:
        oldest_key = next(iter(store))
        store.pop(oldest_key)
    session[SESSION_KEY] = store


def save_schedule_snapshot(item):
    """Persist one schedule entry in the signed Flask cookie."""
    if not is_ephemeral_vercel(current_app):
        return

    store = dict(session.get(SCHEDULE_KEY, {}))
    store[str(item.id)] = {
        "id": item.id,
        "instructor": item.instructor,
        "course": item.course,
        "day": _dump_dt(item.day),
        "status": item.status,
        "start_time": item.start_time,
        "end_time": item.end_time,
        "note": item.note,
    }
    while len(store) > MAX_STORED_SCHEDULE:
        oldest_key = next(iter(store))
        store.pop(oldest_key)
    session[SCHEDULE_KEY] = store


def remove_schedule_snapshot(item_id):
    if not is_ephemeral_vercel(current_app):
        return
    store = dict(session.get(SCHEDULE_KEY, {}))
    store.pop(str(item_id), None)
    session[SCHEDULE_KEY] = store


def save_notifications_snapshot(notifications):
    """Persist cancellation notifications in the signed Flask cookie."""
    if not is_ephemeral_vercel(current_app):
        return

    store = dict(session.get(NOTIF_KEY, {}))
    for item in notifications:
        store[str(item.id)] = {
            "id": item.id,
            "session_id": item.session_id,
            "entry_id": item.entry_id,
            "student_id": item.student_id,
            "student_name": item.student_name,
            "phone": item.phone,
            "course": item.course,
            "instructor": item.instructor,
            "channel": item.channel,
            "delivery_status": item.delivery_status,
            "message": item.message,
            "note": item.note,
            "created_at": _dump_dt(item.created_at),
            "acknowledged_at": _dump_dt(item.acknowledged_at),
        }
    while len(store) > MAX_STORED_NOTIFS:
        oldest_key = next(iter(store))
        store.pop(oldest_key)
    session[NOTIF_KEY] = store


def save_alert_setting_snapshot(setting):
    """Persist a session's booking alert setting in the signed Flask cookie."""
    if not is_ephemeral_vercel(current_app) or setting is None:
        return

    store = dict(session.get(ALERT_SETTING_KEY, {}))
    store[str(setting.session_id)] = {
        "id": setting.id,
        "session_id": setting.session_id,
        "channel": setting.channel,
        "destination": setting.destination,
    }
    session[ALERT_SETTING_KEY] = store


def save_booking_alerts_snapshot(alerts):
    """Persist new-booking alerts in the signed Flask cookie."""
    if not is_ephemeral_vercel(current_app):
        return

    store = dict(session.get(BOOKING_ALERT_KEY, {}))
    for alert in alerts:
        if alert is None:
            continue
        store[str(alert.id)] = {
            "id": alert.id,
            "session_id": alert.session_id,
            "entry_id": alert.entry_id,
            "course": alert.course,
            "channel": alert.channel,
            "destination": alert.destination,
            "student_id": alert.student_id,
            "student_name": alert.student_name,
            "topic": alert.topic,
            "delivery_status": alert.delivery_status,
            "message": alert.message,
            "created_at": _dump_dt(alert.created_at),
        }
    while len(store) > MAX_STORED_BOOKING_ALERTS:
        oldest_key = next(iter(store))
        store.pop(oldest_key)
    session[BOOKING_ALERT_KEY] = store


def restore_missing_sessions():
    """Restore user-created or updated sessions and schedule items into a fresh container."""
    if not is_ephemeral_vercel(current_app):
        return

    changed = False
    store = session.get(SESSION_KEY) or {}
    for raw_id, data in store.items():
        sid = int(raw_id)
        existing = db.session.get(OfficeHoursSession, sid)
        if existing is not None:
            current_sig = (
                existing.avg_minutes,
                existing.is_open,
                [(e.id, e.status, e.topic, e.answer) for e in existing.entries],
            )
            saved_sig = (
                data["avg_minutes"],
                data["is_open"],
                [(i["id"], i["status"], i["topic"], i.get("answer")) for i in data["entries"]],
            )
            if current_sig == saved_sig:
                continue
            CancellationNotification.query.filter_by(session_id=sid).delete()
            BookingAlert.query.filter_by(session_id=sid).delete()
            SessionAlertSetting.query.filter_by(session_id=sid).delete()
            db.session.delete(existing)
            db.session.flush()

        restored = OfficeHoursSession(
            id=sid,
            course=data["course"],
            instructor=data["instructor"],
            location=data.get("location"),
            session_date=_parse_date(data.get("session_date")),
            start_time=data.get("start_time"),
            end_time=data.get("end_time"),
            avg_minutes=data["avg_minutes"],
            passcode=data.get("passcode"),
            is_open=data["is_open"],
            created_at=_parse_dt(data.get("created_at")) or datetime.now(),
            closed_at=_parse_dt(data.get("closed_at")),
        )
        db.session.add(restored)
        db.session.flush()

        for item in data["entries"]:
            db.session.add(
                QueueEntry(
                    id=item["id"],
                    session_id=sid,
                    student_id=item.get("student_id", ""),
                    name=item["name"],
                    phone=item.get("phone"),
                    topic=item["topic"],
                    tag=item.get("tag"),
                    answer=item.get("answer"),
                    anonymous=bool(item.get("anonymous")),
                    status=item["status"],
                    joined_at=_parse_dt(item.get("joined_at")) or datetime.now(),
                    called_at=_parse_dt(item.get("called_at")),
                    finished_at=_parse_dt(item.get("finished_at")),
                )
            )
        changed = True

    sched_store = session.get(SCHEDULE_KEY) or {}
    for raw_id, data in sched_store.items():
        item_id = int(raw_id)
        if db.session.get(ScheduleEntry, item_id) is None:
            db.session.add(
                ScheduleEntry(
                    id=item_id,
                    instructor=data["instructor"],
                    course=data.get("course"),
                    day=_parse_date(data.get("day")),
                    status=data["status"],
                    start_time=data.get("start_time"),
                    end_time=data.get("end_time"),
                    note=data.get("note"),
                )
            )
            changed = True

    notif_store = session.get(NOTIF_KEY) or {}
    for raw_id, data in notif_store.items():
        notif_id = int(raw_id)
        existing_notif = db.session.get(CancellationNotification, notif_id)
        if existing_notif is None:
            db.session.add(
                CancellationNotification(
                    id=notif_id,
                    session_id=data["session_id"],
                    entry_id=data["entry_id"],
                    student_id=data.get("student_id", ""),
                    student_name=data["student_name"],
                    phone=data.get("phone"),
                    course=data["course"],
                    instructor=data["instructor"],
                    channel=data["channel"],
                    delivery_status=data["delivery_status"],
                    message=data["message"],
                    note=data.get("note"),
                    created_at=_parse_dt(data.get("created_at")) or datetime.now(),
                    acknowledged_at=_parse_dt(data.get("acknowledged_at")),
                )
            )
            changed = True
        elif existing_notif.delivery_status != data["delivery_status"]:
            existing_notif.delivery_status = data["delivery_status"]
            existing_notif.acknowledged_at = _parse_dt(data.get("acknowledged_at"))
            changed = True

    setting_store = session.get(ALERT_SETTING_KEY) or {}
    for raw_sid, data in setting_store.items():
        sid = int(raw_sid)
        existing_setting = SessionAlertSetting.query.filter_by(session_id=sid).first()
        if existing_setting is None:
            db.session.add(
                SessionAlertSetting(
                    session_id=sid,
                    channel=data["channel"],
                    destination=data.get("destination"),
                )
            )
            changed = True
        elif (
            existing_setting.channel != data["channel"]
            or existing_setting.destination != data.get("destination")
        ):
            existing_setting.channel = data["channel"]
            existing_setting.destination = data.get("destination")
            changed = True

    booking_store = session.get(BOOKING_ALERT_KEY) or {}
    for raw_id, data in booking_store.items():
        alert_id = int(raw_id)
        if db.session.get(BookingAlert, alert_id) is None:
            db.session.add(
                BookingAlert(
                    id=alert_id,
                    session_id=data["session_id"],
                    entry_id=data["entry_id"],
                    course=data["course"],
                    channel=data["channel"],
                    destination=data["destination"],
                    student_id=data.get("student_id", ""),
                    student_name=data["student_name"],
                    topic=data["topic"],
                    delivery_status=data["delivery_status"],
                    message=data["message"],
                    created_at=_parse_dt(data.get("created_at")) or datetime.now(),
                )
            )
            changed = True

    if changed:
        db.session.commit()
