import calendar
import csv
import io
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import (
    BookingAlert,
    CancellationNotification,
    OfficeHoursSession,
    QueueEntry,
    ScheduleEntry,
    SessionAlertSetting,
    StaffAccount,
)
from .notifications import (
    delivery_capabilities,
    notify_cancelled_waiting_entries,
    notify_instructor_new_booking,
)
from .queue_logic import (
    ACTIVE_STATUSES,
    DEFAULT_SERVICE_MINUTES,
    TAGS,
    QueueError,
    check_can_call,
    check_can_join,
    clean_text,
    estimated_wait,
    name_key,
    normalize_egypt_phone,
    validate_alert_setting,
)
from .vercel_demo_sync import (
    remove_schedule_snapshot,
    save_alert_setting_snapshot,
    save_booking_alerts_snapshot,
    save_notifications_snapshot,
    save_schedule_snapshot,
    save_session_snapshot,
)

bp = Blueprint("main", __name__)


def _session_or_404(session_id):
    return db.get_or_404(OfficeHoursSession, session_id)


def _active_name_keys(office_session):
    return {
        name_key(entry.name)
        for entry in office_session.entries
        if entry.status in ACTIVE_STATUSES
    }


def _active_student_ids(office_session):
    return {
        name_key(entry.student_id)
        for entry in office_session.entries
        if entry.status in ACTIVE_STATUSES and entry.student_id
    }


def _my_entry(office_session):
    entry_id = session.get("joined", {}).get(str(office_session.id))
    if not entry_id:
        return None
    entry = db.session.get(QueueEntry, entry_id)
    if entry is None or entry.session_id != office_session.id:
        return None
    return entry


def _remember_entry(entry):
    joined = session.get("joined", {})
    joined[str(entry.session_id)] = entry.id
    session["joined"] = joined


STAFF_AUTH_VERSION = "v2"


def _clear_staff_session():
    session.pop("instructor_authed", None)
    session.pop("staff_role", None)
    session.pop("staff_name", None)
    session.pop("staff_email", None)
    session.pop("staff_phone", None)
    session.pop("staff_authed_at", None)
    session.pop("staff_auth_version", None)
    session.pop("unlocked_sessions", None)


def _is_instructor_authed():
    if not current_app.config.get("INSTRUCTOR_AUTH_ENABLED", True):
        return True
    if (
        not session.get("instructor_authed")
        or session.get("staff_auth_version") != STAFF_AUTH_VERSION
    ):
        if session.get("instructor_authed"):
            _clear_staff_session()
        return False
    authed_at = session.get("staff_authed_at")
    if not authed_at:
        _clear_staff_session()
        return False
    try:
        elapsed = (datetime.now() - datetime.fromisoformat(authed_at)).total_seconds()
        if elapsed > 1800:  # 30 minutes staff session timeout
            _clear_staff_session()
            return False
    except ValueError:
        _clear_staff_session()
        return False
    return True


@bp.app_context_processor
def _inject_nav_context():
    return {
        "staff_signed_in": bool(
            current_app.config.get("INSTRUCTOR_AUTH_ENABLED", True)
            and _is_instructor_authed()
        ),
        "instructor_authed": _is_instructor_authed(),
        "asset_version": "20261207-crimson",
    }


def _is_instructor_unlocked(office_session):
    if not _is_instructor_authed():
        return False
    if not office_session.passcode:
        return True
    unlocked = session.get("unlocked_sessions", [])
    return office_session.id in unlocked


def _unlock_instructor(office_session):
    unlocked = list(session.get("unlocked_sessions", []))
    if office_session.id not in unlocked:
        unlocked.append(office_session.id)
    session["unlocked_sessions"] = unlocked


def _safe_next_url(raw_next):
    if raw_next and raw_next.startswith("/") and not raw_next.startswith("//"):
        return raw_next
    return url_for("main.instructor_dashboard")


def _parse_iso_date(raw_value, fallback=None):
    try:
        return date.fromisoformat((raw_value or "").strip())
    except ValueError:
        return fallback


def _today_off_notices():
    return (
        ScheduleEntry.query.filter(
            ScheduleEntry.day == date.today(),
            ScheduleEntry.status.in_(("off", "urgent_off")),
        )
        .order_by(ScheduleEntry.id.desc())
        .all()
    )


def _my_active_entries():
    joined = session.get("joined", {})
    entry_ids = [eid for eid in joined.values() if isinstance(eid, int)]
    if not entry_ids:
        return []
    active = []
    entries = QueueEntry.query.filter(
        QueueEntry.id.in_(entry_ids),
        QueueEntry.status.in_(ACTIVE_STATUSES),
    ).all()
    for entry in entries:
        if not entry.session.is_open:
            continue
        pos = entry.session.positions.get(entry.id)
        active.append(
            {
                "entry": entry,
                "session": entry.session,
                "position": pos,
                "wait": estimated_wait(pos, entry.session.avg_minutes) if pos else 0,
            }
        )
    return active


def _student_pending_cancellations():
    joined = session.get("joined", {})
    entry_ids = [eid for eid in joined.values() if isinstance(eid, int)]
    if not entry_ids:
        return []
    return (
        CancellationNotification.query.filter(
            CancellationNotification.entry_id.in_(entry_ids),
            CancellationNotification.delivery_status != "acknowledged",
        )
        .order_by(CancellationNotification.id.desc())
        .all()
    )


def _today_cancellation_notifications(limit=20):
    start_of_day = datetime.combine(date.today(), datetime.min.time())
    return (
        CancellationNotification.query.filter(
            CancellationNotification.created_at >= start_of_day
        )
        .order_by(CancellationNotification.id.desc())
        .limit(limit)
        .all()
    )


def _today_booking_alerts(limit=20):
    start_of_day = datetime.combine(date.today(), datetime.min.time())
    return (
        BookingAlert.query.filter(BookingAlert.created_at >= start_of_day)
        .order_by(BookingAlert.id.desc())
        .limit(limit)
        .all()
    )


def _cancel_sessions_for_instructor(instructor, target_day, note=None, session_ids=None):
    """Close matching open sessions (by IDs or instructor name) and notify waiting students."""
    closed_count = 0
    notifications = []
    now = datetime.now()
    if session_ids:
        candidates = OfficeHoursSession.query.filter(
            OfficeHoursSession.id.in_(session_ids),
            OfficeHoursSession.is_open.is_(True),
        ).all()
    else:
        candidates = [
            s
            for s in OfficeHoursSession.query.filter_by(
                is_open=True, session_date=target_day
            ).all()
            if name_key(s.instructor) == name_key(instructor)
        ]

    for s in candidates:
        waiting_entries = [entry for entry in s.entries if entry.status == "waiting"]
        for entry in s.entries:
            if entry.status == "waiting":
                entry.status = "cancelled"
                entry.finished_at = now
            elif entry.status == "serving":
                entry.status = "done"
                entry.finished_at = now
        s.is_open = False
        s.closed_at = now
        db.session.flush()
        notifications.extend(
            notify_cancelled_waiting_entries(waiting_entries, s, note=note)
        )
        save_session_snapshot(s)
        closed_count += 1
    return closed_count, notifications


def _lookup_student_by_id(student_id):
    """Look up a student's active queue spots and today's cancellation notices by Student ID."""
    target = name_key(student_id)
    if not target:
        return None

    today_start = datetime.combine(date.today(), datetime.min.time())
    all_entries = QueueEntry.query.order_by(QueueEntry.id.desc()).all()
    matching = [e for e in all_entries if e.student_id and name_key(e.student_id) == target]

    active = []
    done_today = []
    for entry in matching:
        if entry.status in ACTIVE_STATUSES and entry.session.is_open:
            pos = entry.session.positions.get(entry.id)
            active.append(
                {
                    "entry": entry,
                    "session": entry.session,
                    "position": pos,
                    "wait": estimated_wait(pos, entry.session.avg_minutes) if pos else 0,
                }
            )
        elif entry.status == "done" and entry.finished_at and entry.finished_at >= today_start:
            done_today.append({"entry": entry, "session": entry.session})

    all_notifs = CancellationNotification.query.filter(
        CancellationNotification.created_at >= today_start
    ).order_by(CancellationNotification.id.desc()).all()
    cancelled = [n for n in all_notifs if n.student_id and name_key(n.student_id) == target]

    # Fallback if a session was closed/cancelled before CancellationNotification existed.
    notif_entry_ids = {n.entry_id for n in cancelled}
    for entry in matching:
        if (
            entry.id not in notif_entry_ids
            and entry.status == "cancelled"
            and not entry.session.is_open
            and entry.session.session_date == date.today()
        ):
            cancelled.append(
                {
                    "course": entry.session.course,
                    "instructor": entry.session.instructor,
                    "message": (
                        f"Sorry, today's {entry.session.course} office hours with "
                        f"{entry.session.instructor} were cancelled. "
                        "Please check the schedule to register for another slot."
                    ),
                }
            )

    return {"sid": student_id, "active": active, "cancelled": cancelled, "done": done_today}


def _entry_json(entry, position):
    return {
        "id": entry.id,
        "name": entry.public_name,
        "topic": entry.topic,
        "tag": entry.tag,
        "position": position,
        "wait": estimated_wait(position, entry.session.avg_minutes) if position else 0,
    }


@bp.get("/")
def index():
    open_sessions = (
        OfficeHoursSession.query.filter_by(is_open=True)
        .order_by(OfficeHoursSession.created_at.desc())
        .all()
    )
    closed_sessions = (
        OfficeHoursSession.query.filter_by(is_open=False)
        .order_by(OfficeHoursSession.closed_at.desc())
        .limit(5)
        .all()
    )
    upcoming_schedule = (
        ScheduleEntry.query.filter(ScheduleEntry.day >= date.today())
        .order_by(ScheduleEntry.day.asc(), ScheduleEntry.id.desc())
        .limit(6)
        .all()
    )
    return render_template(
        "index.html",
        open_sessions=open_sessions,
        closed_sessions=closed_sessions,
        upcoming_schedule=upcoming_schedule,
        off_today=_today_off_notices(),
        my_cancellations=_student_pending_cancellations(),
        my_active_entries=_my_active_entries(),
        instructor_authed=_is_instructor_authed(),
    )


@bp.get("/student")
def student_dashboard():
    if session.get("instructor_authed"):
        _clear_staff_session()
    query = clean_text(request.args.get("q"))
    sid = clean_text(request.args.get("sid"))
    open_sessions = (
        OfficeHoursSession.query.filter_by(is_open=True)
        .order_by(OfficeHoursSession.created_at.desc())
        .all()
    )
    if query:
        needle = query.casefold()
        open_sessions = [
            s
            for s in open_sessions
            if needle in s.course.casefold()
            or needle in s.instructor.casefold()
            or (s.location and needle in s.location.casefold())
        ]
    upcoming_off = (
        ScheduleEntry.query.filter(
            ScheduleEntry.day >= date.today(),
            ScheduleEntry.status.in_(("off", "urgent_off")),
        )
        .order_by(ScheduleEntry.day.asc())
        .limit(5)
        .all()
    )
    return render_template(
        "student_dashboard.html",
        open_sessions=open_sessions,
        off_today=_today_off_notices(),
        my_cancellations=_student_pending_cancellations(),
        my_active_entries=_my_active_entries(),
        sid_lookup=_lookup_student_by_id(sid) if sid else None,
        sid=sid,
        upcoming_off=upcoming_off,
        query=query,
    )


@bp.get("/schedule")
def schedule():
    today = date.today()
    month_param = (request.args.get("month") or "").strip()
    try:
        year_str, month_str = month_param.split("-")
        view_year, view_month = int(year_str), int(month_str)
        first_of_month = date(view_year, view_month, 1)
    except ValueError:
        view_year, view_month = today.year, today.month
        first_of_month = date(view_year, view_month, 1)

    prev_month = (first_of_month - timedelta(days=1)).strftime("%Y-%m")
    days_in_month = calendar.monthrange(view_year, view_month)[1]
    next_month = (first_of_month + timedelta(days=days_in_month)).strftime("%Y-%m")

    selected_day = _parse_iso_date(request.args.get("day"))
    day_filter = (request.args.get("filter") or "all").strip().lower()

    all_schedule = ScheduleEntry.query.order_by(
        ScheduleEntry.day.asc(), ScheduleEntry.id.desc()
    ).all()
    all_sessions = OfficeHoursSession.query.order_by(
        OfficeHoursSession.session_date.desc()
    ).all()

    by_day = defaultdict(
        lambda: {"schedule": [], "sessions": [], "has_off": False, "has_open": False}
    )
    for item in all_schedule:
        bucket = by_day[item.day]
        bucket["schedule"].append(item)
        if item.is_off:
            bucket["has_off"] = True
        else:
            bucket["has_open"] = True

    for s in all_sessions:
        bucket = by_day[s.session_date]
        bucket["sessions"].append(s)
        if s.is_open:
            bucket["has_open"] = True

    cal = calendar.Calendar(firstweekday=6)
    weeks = []
    for week in cal.monthdatescalendar(view_year, view_month):
        row = []
        for day_obj in week:
            info = by_day[day_obj]
            row.append(
                {
                    "date": day_obj,
                    "iso": day_obj.isoformat(),
                    "in_month": day_obj.month == view_month,
                    "is_today": day_obj == today,
                    "is_selected": selected_day == day_obj,
                    "has_off": info["has_off"],
                    "has_open": info["has_open"],
                    "count": len(info["schedule"]) + len(info["sessions"]),
                }
            )
        weeks.append(row)

    filtered_schedule = all_schedule
    filtered_sessions = all_sessions
    if selected_day:
        filtered_schedule = [x for x in all_schedule if x.day == selected_day]
        filtered_sessions = [s for s in all_sessions if s.session_date == selected_day]
    elif day_filter == "today":
        filtered_schedule = [x for x in all_schedule if x.day == today]
        filtered_sessions = [s for s in all_sessions if s.session_date == today]
    elif day_filter == "yesterday":
        yday = today - timedelta(days=1)
        filtered_schedule = [x for x in all_schedule if x.day == yday]
        filtered_sessions = [s for s in all_sessions if s.session_date == yday]
    elif day_filter == "tomorrow":
        tmr = today + timedelta(days=1)
        filtered_schedule = [x for x in all_schedule if x.day == tmr]
        filtered_sessions = [s for s in all_sessions if s.session_date == tmr]
    elif day_filter == "off":
        filtered_schedule = [x for x in all_schedule if x.is_off]
        filtered_sessions = []

    return render_template(
        "schedule.html",
        weeks=weeks,
        month_label=first_of_month.strftime("%B %Y"),
        month_param=f"{view_year:04d}-{view_month:02d}",
        prev_month=prev_month,
        next_month=next_month,
        selected_day=selected_day,
        day_filter=day_filter,
        schedule_items=filtered_schedule,
        sessions=filtered_sessions,
        off_today=_today_off_notices(),
        today_iso=today.isoformat(),
    )


@bp.route("/instructor-login", methods=["GET", "POST"])
def instructor_login():
    next_url = _safe_next_url(request.values.get("next"))
    if _is_instructor_authed():
        return redirect(next_url)

    if request.method == "POST":
        staff_name = clean_text(request.form.get("staff_name"))
        password = request.form.get("password", "").strip()
        inst_pass = current_app.config.get("INSTRUCTOR_PASSWORD", "INST2026")
        ta_pass = current_app.config.get("TA_PASSWORD", "TA2026")

        if staff_name:
            account = next(
                (a for a in StaffAccount.query.all() if name_key(a.name) == name_key(staff_name)),
                None,
            )
            if account and check_password_hash(account.password_hash, password):
                session["instructor_authed"] = True
                session["staff_role"] = account.role
                session["staff_name"] = account.name
                session["staff_email"] = account.email or ""
                session["staff_phone"] = account.phone or ""
                session["staff_authed_at"] = datetime.now().isoformat()
                session["staff_auth_version"] = STAFF_AUTH_VERSION
                flash(f"Signed in as {account.name} ({account.role}).", "success")
                return redirect(next_url)

        if password == inst_pass:
            session["instructor_authed"] = True
            session["staff_role"] = "Instructor"
            session["staff_name"] = staff_name or "Course Instructor"
            session["staff_authed_at"] = datetime.now().isoformat()
            session["staff_auth_version"] = STAFF_AUTH_VERSION
            flash("Signed in as Instructor.", "success")
            return redirect(next_url)
        if password == ta_pass:
            session["instructor_authed"] = True
            session["staff_role"] = "TA"
            session["staff_name"] = staff_name or "Course TA"
            session["staff_authed_at"] = datetime.now().isoformat()
            session["staff_auth_version"] = STAFF_AUTH_VERSION
            flash("Signed in as TA.", "success")
            return redirect(next_url)
        flash("Incorrect instructor / TA name or password.", "error")
        return render_template("instructor_login.html", next_url=next_url), 403

    return render_template("instructor_login.html", next_url=next_url)


@bp.post("/instructor/logout")
def instructor_logout():
    _clear_staff_session()
    flash("Instructor / TA access locked.", "info")
    next_url = request.form.get("next")
    if next_url and next_url.startswith("/") and not next_url.startswith("//"):
        return redirect(next_url)
    return redirect(url_for("main.index"))


@bp.get("/instructor")
def instructor_dashboard():
    if not _is_instructor_authed():
        return redirect(url_for("main.instructor_login", next=request.path))

    open_sessions = (
        OfficeHoursSession.query.filter_by(is_open=True)
        .order_by(OfficeHoursSession.created_at.desc())
        .all()
    )
    closed_sessions = (
        OfficeHoursSession.query.filter_by(is_open=False)
        .order_by(OfficeHoursSession.closed_at.desc())
        .limit(6)
        .all()
    )
    schedule_items = ScheduleEntry.query.order_by(
        ScheduleEntry.day.asc(), ScheduleEntry.id.desc()
    ).all()
    alert_settings = {
        s.session_id: s for s in SessionAlertSetting.query.all()
    }
    today_open_sessions = [
        s for s in open_sessions if s.session_date == date.today()
    ]
    staff_accounts = StaffAccount.query.order_by(StaffAccount.name.asc()).all()
    return render_template(
        "instructor_dashboard.html",
        open_sessions=open_sessions,
        today_open_sessions=today_open_sessions,
        closed_sessions=closed_sessions,
        schedule_items=schedule_items,
        off_today=_today_off_notices(),
        notifications=_today_cancellation_notifications(),
        booking_alerts=_today_booking_alerts(),
        alert_settings=alert_settings,
        staff_accounts=staff_accounts,
        delivery_caps=delivery_capabilities(),
        today_iso=date.today().isoformat(),
        form={"avg_minutes": DEFAULT_SERVICE_MINUTES},
    )


@bp.post("/instructor/accounts")
def create_staff_account():
    if not _is_instructor_authed():
        abort(403)

    name = clean_text(request.form.get("name"))
    role = (request.form.get("role") or "TA").strip()
    if role not in ("Instructor", "TA"):
        role = "TA"
    password = request.form.get("password", "").strip()
    raw_email = clean_text(request.form.get("email"))
    raw_phone = request.form.get("phone")

    if not name or not password:
        flash("Account name and password are required.", "error")
        return redirect(url_for("main.instructor_dashboard"))

    if any(name_key(a.name) == name_key(name) for a in StaffAccount.query.all()):
        flash(f"A staff account named '{name}' already exists.", "error")
        return redirect(url_for("main.instructor_dashboard"))

    try:
        email = None
        if raw_email:
            _, email = validate_alert_setting("email", raw_email)
        phone = normalize_egypt_phone(raw_phone)
    except QueueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("main.instructor_dashboard"))

    account = StaffAccount(
        name=name,
        role=role,
        password_hash=generate_password_hash(password),
        email=email,
        phone=phone,
    )
    db.session.add(account)
    db.session.commit()
    flash(f"Created {role} account for {name}.", "success")
    return redirect(url_for("main.instructor_dashboard"))


@bp.post("/instructor/accounts/<int:account_id>/delete")
def delete_staff_account(account_id):
    if not _is_instructor_authed():
        abort(403)
    account = db.get_or_404(StaffAccount, account_id)
    db.session.delete(account)
    db.session.commit()
    flash(f"Removed staff account {account.name}.", "info")
    return redirect(url_for("main.instructor_dashboard"))


@bp.post("/instructor/schedule")
def add_schedule_entry():
    if not _is_instructor_authed():
        abort(403)

    instructor = clean_text(request.form.get("instructor"))
    course = clean_text(request.form.get("course")) or None
    day = _parse_iso_date(request.form.get("day"))
    status = (request.form.get("status") or "available").strip()
    start_time = clean_text(request.form.get("start_time")) or None
    end_time = clean_text(request.form.get("end_time")) or None
    note = clean_text(request.form.get("note")) or None

    if not instructor or day is None:
        flash("Instructor / TA name and date are required.", "error")
        return redirect(url_for("main.instructor_dashboard"))

    if status not in ("available", "off"):
        status = "available"

    item = ScheduleEntry(
        instructor=instructor,
        course=course,
        day=day,
        status=status,
        start_time=None if status == "off" else start_time,
        end_time=None if status == "off" else end_time,
        note=note,
    )
    db.session.add(item)

    closed_count = 0
    notifications = []
    if status == "off" and day == date.today():
        closed_count, notifications = _cancel_sessions_for_instructor(
            instructor, day, note=note or "Day off today"
        )

    db.session.commit()
    save_schedule_snapshot(item)
    if notifications:
        save_notifications_snapshot(notifications)
    msg = f"Saved {item.status_label} for {item.day_label} ({item.instructor})."
    if closed_count:
        wa_count = sum(1 for n in notifications if n.channel == "whatsapp")
        app_count = sum(1 for n in notifications if n.channel == "in_app")
        msg += (
            f" Closed {closed_count} open session(s) for today"
            f" ({wa_count} WhatsApp, {app_count} in-app notice(s))."
        )
    flash(msg, "success")
    return redirect(url_for("main.instructor_dashboard"))


@bp.post("/instructor/urgent-off")
def mark_urgent_off_today():
    if not _is_instructor_authed():
        abort(403)

    instructor = clean_text(request.form.get("instructor")) or "Course Instructor"
    note = clean_text(request.form.get("note")) or "Urgent absence — off today"
    today = date.today()
    selected_ids = [
        int(raw_id)
        for raw_id in request.form.getlist("close_session_ids")
        if raw_id.isdigit()
    ]

    item = ScheduleEntry(
        instructor=instructor,
        day=today,
        status="urgent_off",
        note=note,
    )
    db.session.add(item)

    # Close selected open sessions (or matching instructor sessions) and notify students.
    closed_count, notifications = _cancel_sessions_for_instructor(
        instructor, today, note=note, session_ids=selected_ids or None
    )

    db.session.commit()
    save_schedule_snapshot(item)
    if notifications:
        save_notifications_snapshot(notifications)

    msg = f"{instructor} marked Urgent Off Today."
    if closed_count:
        msg += f" Closed {closed_count} open session(s) for today."
    if notifications:
        wa_count = sum(1 for n in notifications if n.channel == "whatsapp")
        app_count = sum(1 for n in notifications if n.channel == "in_app")
        msg += f" Notifications: {wa_count} WhatsApp, {app_count} in-app."
    flash(msg, "info")
    return redirect(url_for("main.instructor_dashboard"))


@bp.post("/instructor/schedule/<int:entry_id>/delete")
def delete_schedule_entry(entry_id):
    if not _is_instructor_authed():
        abort(403)
    item = db.get_or_404(ScheduleEntry, entry_id)
    db.session.delete(item)
    db.session.commit()
    remove_schedule_snapshot(entry_id)
    flash("Schedule entry removed.", "info")
    return redirect(url_for("main.instructor_dashboard"))


@bp.route("/sessions/new", methods=["GET", "POST"])
def new_session():
    if not _is_instructor_authed():
        if request.method == "POST":
            abort(403)
        return redirect(url_for("main.instructor_login", next=request.path))

    if request.method == "POST":
        form = {
            "course": clean_text(request.form.get("course")),
            "instructor": clean_text(request.form.get("instructor")),
            "location": clean_text(request.form.get("location")),
            "session_date": request.form.get("session_date") or date.today().isoformat(),
            "start_time": clean_text(request.form.get("start_time")),
            "end_time": clean_text(request.form.get("end_time")),
            "avg_minutes": request.form.get("avg_minutes", str(DEFAULT_SERVICE_MINUTES)).strip(),
            "passcode": clean_text(request.form.get("passcode")),
            "alert_channel": (request.form.get("alert_channel") or "none").strip().lower(),
            "alert_destination": clean_text(request.form.get("alert_destination")),
        }

        if not form["course"] or not form["instructor"]:
            flash("Course name and instructor are required.", "error")
            return render_template("new_session.html", form=form), 400

        if not form["avg_minutes"].isdigit() or not 1 <= int(form["avg_minutes"]) <= 60:
            flash("Average minutes must be a whole number between 1 and 60.", "error")
            return render_template("new_session.html", form=form), 400

        try:
            alert_channel, alert_destination = validate_alert_setting(
                form["alert_channel"], form["alert_destination"]
            )
        except QueueError as exc:
            flash(str(exc), "error")
            return render_template("new_session.html", form=form), 400

        parsed_date = _parse_iso_date(form["session_date"], fallback=date.today())
        office_session = OfficeHoursSession(
            course=form["course"],
            instructor=form["instructor"],
            location=form["location"] or None,
            session_date=parsed_date,
            start_time=form["start_time"] or None,
            end_time=form["end_time"] or None,
            avg_minutes=int(form["avg_minutes"]),
            passcode=form["passcode"] or None,
        )
        db.session.add(office_session)
        db.session.flush()
        alert_setting = None
        if alert_channel != "none":
            alert_setting = SessionAlertSetting(
                session_id=office_session.id,
                channel=alert_channel,
                destination=alert_destination,
            )
            db.session.add(alert_setting)
        db.session.commit()
        _unlock_instructor(office_session)
        save_session_snapshot(office_session)
        if alert_setting is not None:
            save_alert_setting_snapshot(alert_setting)
        flash("Session opened. Share the student link with your class.", "success")
        return redirect(url_for("main.instructor", session_id=office_session.id))

    return render_template(
        "new_session.html",
        form={"avg_minutes": DEFAULT_SERVICE_MINUTES, "session_date": date.today().isoformat()},
    )


@bp.get("/session/<int:session_id>")
def session_view(session_id):
    office_session = _session_or_404(session_id)
    off_notice = ScheduleEntry.query.filter(
        ScheduleEntry.day == office_session.session_date,
        ScheduleEntry.status.in_(("off", "urgent_off")),
    ).all()
    matching_off = next(
        (n for n in off_notice if name_key(n.instructor) == name_key(office_session.instructor)),
        None,
    )
    my_entry = _my_entry(office_session)
    my_cancellation = None
    if my_entry is not None and my_entry.status == "cancelled":
        my_cancellation = (
            CancellationNotification.query.filter_by(entry_id=my_entry.id)
            .order_by(CancellationNotification.id.desc())
            .first()
        )
    return render_template(
        "session.html",
        office_session=office_session,
        waiting=office_session.waiting,
        serving=office_session.serving,
        positions=office_session.positions,
        my_entry=my_entry,
        my_cancellation=my_cancellation,
        matching_off=matching_off,
        tags=TAGS,
    )


@bp.post("/session/<int:session_id>/join")
def join(session_id):
    office_session = _session_or_404(session_id)
    student_id = clean_text(request.form.get("student_id"))
    name = clean_text(request.form.get("name"))
    raw_phone = request.form.get("phone")
    topic = clean_text(request.form.get("topic"))
    tag = clean_text(request.form.get("tag")) or None
    if tag not in TAGS:
        tag = None
    anonymous = request.form.get("anonymous") == "on"

    try:
        phone = normalize_egypt_phone(raw_phone)
        check_can_join(
            office_session.is_open,
            _active_name_keys(office_session),
            name,
            topic,
            student_id=student_id,
            active_student_ids=_active_student_ids(office_session),
            phone=phone,
        )
    except QueueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("main.session_view", session_id=office_session.id))

    entry = QueueEntry(
        session=office_session,
        student_id=student_id,
        name=name,
        phone=phone,
        topic=topic,
        tag=tag,
        anonymous=anonymous,
    )
    db.session.add(entry)
    db.session.flush()
    alert_setting = SessionAlertSetting.query.filter_by(session_id=office_session.id).first()
    booking_alert = notify_instructor_new_booking(office_session, entry, alert_setting)
    db.session.commit()
    _remember_entry(entry)
    save_session_snapshot(office_session)
    if booking_alert is not None:
        save_booking_alerts_snapshot([booking_alert])

    position = QueueEntry.query.filter_by(
        session_id=office_session.id, status="waiting"
    ).count()
    wait = estimated_wait(position, office_session.avg_minutes)
    flash(f"You joined at position {position}. Estimated wait: {wait} minutes.", "success")
    return redirect(url_for("main.session_view", session_id=office_session.id))


@bp.get("/session/<int:session_id>/instructor")
def instructor(session_id):
    if not _is_instructor_authed():
        return redirect(url_for("main.instructor_login", next=request.path))

    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        return render_template("instructor_unlock.html", office_session=office_session)
    notifications = (
        CancellationNotification.query.filter_by(session_id=office_session.id)
        .order_by(CancellationNotification.id.desc())
        .all()
        if not office_session.is_open
        else []
    )
    alert_setting = SessionAlertSetting.query.filter_by(session_id=office_session.id).first()
    booking_alerts = (
        BookingAlert.query.filter_by(session_id=office_session.id)
        .order_by(BookingAlert.id.desc())
        .limit(12)
        .all()
    )
    return render_template(
        "instructor.html",
        office_session=office_session,
        waiting=office_session.waiting,
        serving=office_session.serving,
        done=office_session.done[-8:],
        positions=office_session.positions,
        notifications=notifications,
        alert_setting=alert_setting,
        booking_alerts=booking_alerts,
    )


@bp.post("/session/<int:session_id>/alert-setting")
def update_alert_setting(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)

    raw_channel = (request.form.get("alert_channel") or "none").strip().lower()
    raw_destination = clean_text(request.form.get("alert_destination"))
    try:
        channel, destination = validate_alert_setting(raw_channel, raw_destination)
    except QueueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("main.instructor", session_id=office_session.id))

    setting = SessionAlertSetting.query.filter_by(session_id=office_session.id).first()
    if setting is None:
        setting = SessionAlertSetting(
            session_id=office_session.id,
            channel=channel,
            destination=destination,
        )
        db.session.add(setting)
    else:
        setting.channel = channel
        setting.destination = destination
    db.session.commit()
    save_alert_setting_snapshot(setting)

    if channel == "none":
        flash("New-booking alerts turned off for this room.", "info")
    else:
        flash(f"New-booking alerts set to {channel.title()} ({destination}).", "success")
    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/unlock")
def unlock_instructor(session_id):
    if not _is_instructor_authed():
        abort(403)
    office_session = _session_or_404(session_id)
    entered = clean_text(request.form.get("passcode"))
    if office_session.passcode and entered != office_session.passcode:
        flash("Incorrect room passcode.", "error")
        return render_template("instructor_unlock.html", office_session=office_session), 403
    _unlock_instructor(office_session)
    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/call-next")
def call_next(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)
    statuses = [entry.status for entry in office_session.entries]

    try:
        check_can_call(office_session.is_open, statuses)
    except QueueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("main.instructor", session_id=office_session.id))

    next_entry = next(entry for entry in office_session.entries if entry.status == "waiting")
    next_entry.status = "serving"
    next_entry.called_at = datetime.now()
    db.session.commit()
    save_session_snapshot(office_session)
    flash(f"Now serving {next_entry.name}.", "success")
    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/done")
def mark_done(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)
    serving = office_session.serving

    if serving is None:
        flash("Nobody is being served right now.", "error")
    else:
        answer = clean_text(request.form.get("answer")) or None
        serving.status = "done"
        serving.answer = answer[:280] if answer else None
        serving.finished_at = datetime.now()
        db.session.commit()
        save_session_snapshot(office_session)
        flash(f"{serving.name} is done.", "success")

    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/no-show")
def mark_no_show(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)
    serving = office_session.serving

    if serving is None:
        flash("Nobody is being served right now.", "error")
    else:
        serving.status = "no_show"
        serving.finished_at = datetime.now()
        db.session.commit()
        save_session_snapshot(office_session)
        flash(f"{serving.name} marked as no-show.", "info")

    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/remove/<int:entry_id>")
def remove_waiting(session_id, entry_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)
    entry = db.get_or_404(QueueEntry, entry_id)

    if entry.session_id != office_session.id:
        abort(404)

    if entry.status != "waiting":
        flash("Only waiting students can be removed from the queue.", "error")
    else:
        entry.status = "cancelled"
        entry.finished_at = datetime.now()
        db.session.commit()
        save_session_snapshot(office_session)
        flash(f"Removed {entry.name} from the queue.", "info")

    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/avg-minutes")
def update_avg_minutes(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)
    raw_minutes = request.form.get("avg_minutes", "").strip()

    if not raw_minutes.isdigit() or not 1 <= int(raw_minutes) <= 60:
        flash("Average minutes must be a whole number between 1 and 60.", "error")
    else:
        office_session.avg_minutes = int(raw_minutes)
        db.session.commit()
        save_session_snapshot(office_session)
        flash(f"Average service time updated to {office_session.avg_minutes} min.", "success")

    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/session/<int:session_id>/close")
def close_session(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)

    if not office_session.is_open:
        flash("This session is already closed.", "info")
        return redirect(url_for("main.instructor", session_id=office_session.id))

    now = datetime.now()
    waiting_entries = [entry for entry in office_session.entries if entry.status == "waiting"]
    removed = len(waiting_entries)
    for entry in office_session.entries:
        if entry.status == "waiting":
            entry.status = "cancelled"
            entry.finished_at = now
        elif entry.status == "serving":
            entry.status = "done"
            entry.finished_at = now

    office_session.is_open = False
    office_session.closed_at = now
    notifications = []
    if waiting_entries:
        notifications = notify_cancelled_waiting_entries(
            waiting_entries,
            office_session,
            note="Session closed by instructor",
        )
    db.session.commit()
    save_session_snapshot(office_session)
    if notifications:
        save_notifications_snapshot(notifications)

    if removed:
        wa_count = sum(1 for n in notifications if n.channel == "whatsapp")
        app_count = sum(1 for n in notifications if n.channel == "in_app")
        flash(
            f"Session closed. {removed} waiting student(s) were removed from the queue "
            f"({wa_count} WhatsApp, {app_count} in-app notice(s)).",
            "info",
        )
    else:
        flash("Session closed.", "success")
    return redirect(url_for("main.instructor", session_id=office_session.id))


@bp.post("/notifications/<int:notif_id>/dismiss")
def dismiss_cancellation_notice(notif_id):
    notif = db.get_or_404(CancellationNotification, notif_id)
    joined = dict(session.get("joined", {}))
    if joined.get(str(notif.session_id)) != notif.entry_id:
        abort(403)

    notif.delivery_status = "acknowledged"
    notif.acknowledged_at = datetime.now()
    joined.pop(str(notif.session_id), None)
    session["joined"] = joined
    db.session.commit()
    save_notifications_snapshot([notif])
    next_url = _safe_next_url(request.form.get("next")) if request.form.get("next") else url_for(
        "main.student_dashboard"
    )
    return redirect(next_url)


@bp.get("/session/<int:session_id>/export.csv")
def export_csv(session_id):
    office_session = _session_or_404(session_id)
    if not _is_instructor_unlocked(office_session):
        abort(403)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Student ID", "Name", "Phone", "Topic", "Tag", "Status", "Joined", "Finished"])
    for entry in office_session.entries:
        writer.writerow(
            [
                entry.student_id,
                entry.name,
                entry.phone or "",
                entry.topic,
                entry.tag or "",
                entry.status_label,
                entry.joined_at.strftime("%Y-%m-%d %H:%M"),
                entry.finished_at.strftime("%Y-%m-%d %H:%M") if entry.finished_at else "",
            ]
        )

    return Response(
        buffer.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="session-{office_session.id}.csv"'
        },
    )


@bp.post("/entry/<int:entry_id>/edit")
def edit_entry_topic(entry_id):
    entry = db.get_or_404(QueueEntry, entry_id)
    joined = session.get("joined", {})

    if joined.get(str(entry.session_id)) != entry.id:
        abort(403)

    topic = clean_text(request.form.get("topic"))
    if entry.status != "waiting":
        flash("You can only edit your topic while waiting.", "error")
    elif not topic:
        flash("Please enter a short topic.", "error")
    else:
        entry.topic = topic[:160]
        db.session.commit()
        save_session_snapshot(entry.session)
        flash("Your topic was updated.", "success")

    return redirect(url_for("main.session_view", session_id=entry.session_id))


@bp.post("/entry/<int:entry_id>/cancel")
def cancel_entry(entry_id):
    entry = db.get_or_404(QueueEntry, entry_id)
    joined = session.get("joined", {})

    if joined.get(str(entry.session_id)) != entry.id:
        abort(403)

    if entry.status != "waiting":
        flash("You can only leave the queue while you are waiting.", "error")
    else:
        entry.status = "cancelled"
        entry.finished_at = datetime.now()
        joined.pop(str(entry.session_id), None)
        session["joined"] = joined
        db.session.commit()
        save_session_snapshot(entry.session)
        flash("You left the queue.", "success")

    return redirect(url_for("main.session_view", session_id=entry.session_id))


@bp.get("/history")
def history():
    query = clean_text(request.args.get("q"))
    sessions = (
        OfficeHoursSession.query.filter_by(is_open=False)
        .order_by(OfficeHoursSession.closed_at.desc())
        .all()
    )
    total_sessions = len(sessions)
    total_served = sum(len(s.done) for s in sessions)

    if query:
        needle = query.casefold()
        sessions = [
            s
            for s in sessions
            if needle in s.course.casefold() or needle in s.instructor.casefold()
        ]

    return render_template(
        "history.html",
        sessions=sessions,
        query=query,
        total_sessions=total_sessions,
        total_served=total_served,
    )


@bp.get("/faq")
def faq():
    active_tag = clean_text(request.args.get("tag")) or None
    query = clean_text(request.args.get("q"))

    tagged = (
        QueueEntry.query.filter(QueueEntry.tag.isnot(None), QueueEntry.status == "done")
        .order_by(QueueEntry.finished_at.desc())
        .all()
    )
    counts = Counter(entry.tag for entry in tagged)

    filtered = tagged
    if active_tag:
        filtered = [entry for entry in filtered if entry.tag == active_tag]
    if query:
        needle = query.casefold()
        filtered = [
            entry
            for entry in filtered
            if needle in entry.topic.casefold()
            or (entry.answer and needle in entry.answer.casefold())
            or needle in entry.session.course.casefold()
        ]

    return render_template(
        "faq.html",
        counts=counts.most_common(),
        recent=filtered[:20],
        active_tag=active_tag,
        query=query,
        total_tagged=len(tagged),
    )


@bp.get("/api/session/<int:session_id>")
def api_session(session_id):
    office_session = _session_or_404(session_id)
    positions = office_session.positions
    serving = office_session.serving

    response = jsonify(
        {
            "id": office_session.id,
            "open": office_session.is_open,
            "avg_minutes": office_session.avg_minutes,
            "serving": _entry_json(serving, 0) if serving else None,
            "waiting": [
                _entry_json(entry, positions[entry.id]) for entry in office_session.waiting
            ],
            "served_count": len(office_session.done),
            "updated_at": datetime.now().strftime("%H:%M:%S"),
        }
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.get("/healthz")
def healthz():
    return jsonify({"status": "ok"})
