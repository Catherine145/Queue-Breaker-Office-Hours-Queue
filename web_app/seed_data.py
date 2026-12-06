from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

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
from .notifications import format_cancellation_message


def _add_entry(
    session,
    student_id,
    name,
    topic,
    tag,
    status,
    offset_minutes,
    anonymous=False,
    answer=None,
    phone=None,
):
    joined = session.created_at + timedelta(minutes=offset_minutes)
    entry = QueueEntry(
        session=session,
        student_id=student_id,
        name=name,
        phone=phone,
        topic=topic,
        tag=tag,
        answer=answer,
        anonymous=anonymous,
        status=status,
        joined_at=joined,
    )
    if status in ("serving", "done", "no_show"):
        entry.called_at = joined + timedelta(minutes=2)
    if status in ("done", "cancelled", "no_show"):
        entry.finished_at = joined + timedelta(minutes=session.avg_minutes)
    db.session.add(entry)
    return entry


def seed_demo_data():
    """Populate rich presentation data with zero personal names."""
    now = datetime.now()
    today = date.today()

    # Open Session 1 — Course Instructor
    current = OfficeHoursSession(
        course="SET 312",
        instructor="Course Instructor",
        location="Room B204",
        session_date=today,
        start_time="14:00",
        end_time="16:00",
        avg_minutes=8,
        created_at=now - timedelta(minutes=30),
    )
    db.session.add(current)
    _add_entry(
        current,
        "2024002",
        "Student B",
        "Sprint backlog story points",
        "Review",
        "done",
        1,
        answer="Keep stories at 5 points or less; split larger ones before Sprint Planning.",
    )
    _add_entry(
        current,
        "2024011",
        "Student K",
        "GitHub Actions failing test",
        "Setup",
        "no_show",
        3,
    )
    _add_entry(
        current,
        "2024001",
        "Student A",
        "Lab 4 timing diagram",
        "Debugging",
        "serving",
        5,
        phone="01000000001",
    )
    _add_entry(
        current,
        "2024003",
        "Student C",
        "Pointer arithmetic in the quiz",
        "Concepts",
        "waiting",
        10,
        phone="01000000003",
    )
    _add_entry(
        current,
        "2024004",
        "Student D",
        "Git merge conflict on the project repo",
        "Setup",
        "waiting",
        15,
    )
    _add_entry(current, "2024005", "Student E", "Project idea feedback", "Review", "waiting", 20)
    _add_entry(
        current,
        "2024006",
        "Student F",
        "Interrupt priority order",
        "Concepts",
        "waiting",
        24,
        anonymous=True,
    )

    # Open Session 2 — TA 1
    ta_room = OfficeHoursSession(
        course="CS 204",
        instructor="TA 1",
        location="Lab 2",
        session_date=today,
        start_time="16:00",
        end_time="18:00",
        avg_minutes=10,
        created_at=now - timedelta(minutes=15),
    )
    db.session.add(ta_room)
    e_g = _add_entry(
        ta_room,
        "2024007",
        "Student G",
        "Binary search tree deletion case",
        "Concepts",
        "waiting",
        4,
        phone="01112345678",
    )
    e_h = _add_entry(
        ta_room,
        "2024008",
        "Student H",
        "Setting up pytest virtual environment",
        "Setup",
        "waiting",
        9,
    )

    # Open Session 3 — TA 2 (light queue for quick join testing)
    ece_room = OfficeHoursSession(
        course="ECE 210",
        instructor="TA 2",
        location="Room C105",
        session_date=today,
        start_time="12:00",
        end_time="14:00",
        avg_minutes=6,
        created_at=now - timedelta(minutes=10),
    )
    db.session.add(ece_room)
    _add_entry(
        ece_room,
        "2024012",
        "Student L",
        "Op-amp gain calculation",
        "Concepts",
        "waiting",
        2,
        phone="01212345678",
    )

    # Cancelled Session Today — TA 3 (demonstrates Urgent Off + WhatsApp & In-App alerts)
    cancelled_today = OfficeHoursSession(
        course="MATH 201",
        instructor="TA 3",
        location="Room A102",
        session_date=today,
        start_time="10:00",
        end_time="12:00",
        avg_minutes=8,
        is_open=False,
        created_at=now - timedelta(hours=2),
        closed_at=now - timedelta(minutes=25),
    )
    db.session.add(cancelled_today)
    e_i = _add_entry(
        cancelled_today,
        "2024009",
        "Student I",
        "Eigenvalues homework Q3",
        "Concepts",
        "cancelled",
        10,
        phone="01212345678",
    )
    e_j = _add_entry(
        cancelled_today,
        "2024010",
        "Student J",
        "Matrix diagonalization review",
        "Review",
        "cancelled",
        14,
    )
    db.session.flush()

    # Booking alert settings & sample alerts for today's open rooms
    db.session.add_all(
        [
            SessionAlertSetting(
                session_id=current.id,
                channel="whatsapp",
                destination="01012345678",
            ),
            SessionAlertSetting(
                session_id=ta_room.id,
                channel="email",
                destination="ta1@ecu.edu.eg",
            ),
            BookingAlert(
                session_id=ta_room.id,
                entry_id=e_g.id,
                course=ta_room.course,
                channel="email",
                destination="ta1@ecu.edu.eg",
                student_id=e_g.student_id,
                student_name=e_g.name,
                topic=e_g.topic,
                delivery_status="ready",
                message=(
                    f"New Queue Breakers booking in {ta_room.course}: "
                    f"{e_g.name} (ID {e_g.student_id}) — Topic: {e_g.topic}."
                ),
            ),
            BookingAlert(
                session_id=ta_room.id,
                entry_id=e_h.id,
                course=ta_room.course,
                channel="email",
                destination="ta1@ecu.edu.eg",
                student_id=e_h.student_id,
                student_name=e_h.name,
                topic=e_h.topic,
                delivery_status="ready",
                message=(
                    f"New Queue Breakers booking in {ta_room.course}: "
                    f"{e_h.name} (ID {e_h.student_id}) — Topic: {e_h.topic}."
                ),
            ),
        ]
    )

    # Sample cancellation notifications for MATH 201 (1 WhatsApp, 1 In-App)
    cancel_note = "Urgent department meeting — cancelled today"
    cancel_msg = format_cancellation_message(
        cancelled_today.course, cancelled_today.instructor, note=cancel_note
    )
    db.session.add_all(
        [
            CancellationNotification(
                session_id=cancelled_today.id,
                entry_id=e_i.id,
                student_id=e_i.student_id,
                student_name=e_i.name,
                phone=e_i.phone,
                course=cancelled_today.course,
                instructor=cancelled_today.instructor,
                channel="whatsapp",
                delivery_status="ready",
                message=cancel_msg,
                note=cancel_note,
            ),
            CancellationNotification(
                session_id=cancelled_today.id,
                entry_id=e_j.id,
                student_id=e_j.student_id,
                student_name=e_j.name,
                phone=None,
                course=cancelled_today.course,
                instructor=cancelled_today.instructor,
                channel="in_app",
                delivery_status="pending",
                message=cancel_msg,
                note=cancel_note,
            ),
        ]
    )

    # Individual Staff Accounts for testing login & auto-fill
    db.session.add_all(
        [
            StaffAccount(
                name="Course Instructor",
                role="Instructor",
                password_hash=generate_password_hash("instpass"),
                email="instructor@ecu.edu.eg",
                phone="01012345678",
            ),
            StaffAccount(
                name="TA 1",
                role="TA",
                password_hash=generate_password_hash("ta1pass"),
                email="ta1@ecu.edu.eg",
                phone="01112345678",
            ),
            StaffAccount(
                name="TA 2",
                role="TA",
                password_hash=generate_password_hash("ta2pass"),
                phone="01212345678",
            ),
        ]
    )

    # Closed Session 1 — Yesterday
    yesterday = OfficeHoursSession(
        course="SET 312",
        instructor="Course Instructor",
        location="Room B204",
        session_date=today - timedelta(days=1),
        start_time="12:00",
        end_time="13:00",
        avg_minutes=8,
        is_open=False,
        created_at=now - timedelta(days=1),
        closed_at=now - timedelta(days=1) + timedelta(minutes=60),
    )
    db.session.add(yesterday)
    _add_entry(
        yesterday,
        "2024007",
        "Student G",
        "Sprint board setup",
        "Setup",
        "done",
        5,
        answer="Use To Do -> In Progress (max 4) -> In Review (max 2) -> Done.",
    )
    _add_entry(
        yesterday,
        "2024002",
        "Student B",
        "Queue estimate formula",
        "Concepts",
        "done",
        15,
        answer="Wait time equals queue position multiplied by average service minutes.",
    )
    _add_entry(
        yesterday,
        "2024004",
        "Student D",
        "Merge conflict in the CI branch",
        "Debugging",
        "done",
        25,
        answer="Pull main into your feature branch, resolve conflict markers, then re-run pytest.",
    )
    _add_entry(
        yesterday,
        "2024003",
        "Student C",
        "Gherkin scenario wording",
        "Review",
        "done",
        35,
        answer="Keep Given/When/Then focused on user behavior rather than UI button colors.",
    )
    _add_entry(
        yesterday,
        "2024005",
        "Student E",
        "Docker build fails on Windows",
        "Debugging",
        "cancelled",
        45,
    )

    # Closed Session 2 — 3 days ago
    three_days_ago = OfficeHoursSession(
        course="CS 204",
        instructor="TA 1",
        location="Lab 2",
        session_date=today - timedelta(days=3),
        start_time="11:00",
        end_time="12:30",
        avg_minutes=10,
        is_open=False,
        created_at=now - timedelta(days=3),
        closed_at=now - timedelta(days=3) + timedelta(minutes=50),
    )
    db.session.add(three_days_ago)
    _add_entry(
        three_days_ago,
        "2024006",
        "Student F",
        "Linked list memory leak check",
        "Debugging",
        "done",
        5,
        answer="Free every allocated node before resetting the head pointer.",
    )
    _add_entry(
        three_days_ago,
        "2024008",
        "Student H",
        "Big-O comparison for merge sort",
        "Concepts",
        "done",
        20,
        answer="Merge sort runs in O(n log n) time in best, average, and worst cases.",
    )

    # Closed Session 3 — Last week
    last_week = OfficeHoursSession(
        course="SET 472",
        instructor="Course Instructor",
        location="Lab 3",
        session_date=today - timedelta(days=7),
        start_time="10:00",
        end_time="11:00",
        avg_minutes=10,
        is_open=False,
        created_at=now - timedelta(days=7),
        closed_at=now - timedelta(days=7) + timedelta(minutes=40),
    )
    db.session.add(last_week)
    _add_entry(
        last_week,
        "2024001",
        "Student A",
        "Graph traversal homework",
        "Concepts",
        "done",
        5,
        answer="Use BFS for shortest unweighted paths and DFS for cycle detection.",
    )
    _add_entry(
        last_week,
        "2024003",
        "Student C",
        "Recursion base case",
        "Concepts",
        "done",
        15,
        answer="Always handle the smallest empty or single-element input before recursing.",
    )
    _add_entry(last_week, "2024007", "Student G", "Team role rotation", "Review", "cancelled", 25)

    # Calendar schedule entries: Yesterday, Today, Tomorrow, and upcoming Available & Day Off dates.
    schedule_samples = [
        ScheduleEntry(
            instructor="Course Instructor",
            course="SET 312",
            day=today - timedelta(days=1),
            status="available",
            start_time="12:00",
            end_time="13:00",
            note="Room B204",
        ),
        ScheduleEntry(
            instructor="Course Instructor",
            course="SET 312",
            day=today,
            status="available",
            start_time="14:00",
            end_time="16:00",
            note="Room B204",
        ),
        ScheduleEntry(
            instructor="TA 1",
            course="CS 204",
            day=today,
            status="available",
            start_time="16:00",
            end_time="18:00",
            note="Lab 2",
        ),
        ScheduleEntry(
            instructor="TA 3",
            course="MATH 201",
            day=today,
            status="urgent_off",
            note="Urgent department meeting — cancelled today",
        ),
        ScheduleEntry(
            instructor="TA 1",
            course="SET 312",
            day=today + timedelta(days=1),
            status="available",
            start_time="10:00",
            end_time="12:00",
            note="Lab 2 — Project help",
        ),
        ScheduleEntry(
            instructor="TA 2",
            course="CS 204",
            day=today + timedelta(days=2),
            status="off",
            note="Department workshop — not on campus",
        ),
        ScheduleEntry(
            instructor="Course Instructor",
            course="SET 312",
            day=today + timedelta(days=3),
            status="available",
            start_time="13:00",
            end_time="15:00",
            note="Room B204 — Pre-midterm review",
        ),
        ScheduleEntry(
            instructor="Course Instructor",
            course="SET 472",
            day=today + timedelta(days=5),
            status="off",
            note="Scheduled day off — no office hours",
        ),
    ]
    db.session.add_all(schedule_samples)

    db.session.commit()
    return current
