from datetime import date, datetime, timedelta

from web_app.extensions import db
from web_app.models import (
    BookingAlert,
    CancellationNotification,
    OfficeHoursSession,
    QueueEntry,
    ScheduleEntry,
    SessionAlertSetting,
)


def entry_id_for(app, session_id, name="Student A"):
    with app.app_context():
        entry = QueueEntry.query.filter_by(session_id=session_id, name=name).one()
        return entry.id


def test_home_lists_an_open_session(client, make_session):
    make_session(course="SET 312")

    response = client.get("/")

    assert response.status_code == 200
    assert "SET 312" in response.get_data(as_text=True)
    assert "Join the queue" in response.get_data(as_text=True)


def test_home_shows_an_empty_state_without_sessions(client):
    response = client.get("/")

    assert "No office hours are open right now." in response.get_data(as_text=True)


def test_instructor_can_create_a_session(client):
    response = client.post(
        "/sessions/new",
        data={
            "course": "SET 312",
            "instructor": "Course Instructor",
            "location": "B204",
            "avg_minutes": "8",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "Student link" in response.get_data(as_text=True)
    assert "SET 312" in response.get_data(as_text=True)


def test_session_creation_rejects_a_bad_average(client):
    response = client.post(
        "/sessions/new",
        data={"course": "SET 312", "instructor": "Course Instructor", "avg_minutes": "99"},
    )

    assert response.status_code == 400
    assert "between 1 and 60" in response.get_data(as_text=True)


def test_session_creation_rejects_a_missing_course(client):
    response = client.post(
        "/sessions/new",
        data={"course": "", "instructor": "Course Instructor", "avg_minutes": "8"},
    )

    assert response.status_code == 400
    assert "required" in response.get_data(as_text=True)


def test_student_joins_and_sees_position_and_wait(client, make_session, join):
    session_id = make_session(avg_minutes=8)

    response = join(session_id, name="Student A", topic="Lab 4 timing")

    text = response.get_data(as_text=True)
    assert "You are in the queue." in text
    assert "Position" in text
    assert "8 min" in text


def test_second_student_sees_double_the_wait(client, make_session, join):
    session_id = make_session(avg_minutes=8)
    join(session_id, name="Student B", topic="Pointers")

    response = join(session_id, name="Student A", topic="Timing")

    assert "16 min" in response.get_data(as_text=True)


def test_duplicate_student_keeps_one_entry(app, make_session, join):
    session_id = make_session()
    join(session_id, name="Student B", topic="Pointers")

    response = join(session_id, name="student b", topic="Another question")

    assert "already in this queue" in response.get_data(as_text=True)
    with app.app_context():
        assert QueueEntry.query.count() == 1


def test_closed_session_refuses_new_students(app, client, make_session, join):
    session_id = make_session()
    client.post(f"/session/{session_id}/close", follow_redirects=True)

    response = join(session_id, name="Student A", topic="Timing")

    assert "closed" in response.get_data(as_text=True).lower()
    with app.app_context():
        assert QueueEntry.query.count() == 0


def test_name_and_topic_are_required(client, make_session, join):
    session_id = make_session()

    no_name = join(session_id, name="   ", topic="Timing")
    no_topic = join(session_id, name="Student A", topic="   ")

    assert "Please enter your name." in no_name.get_data(as_text=True)
    assert "Please add a short topic" in no_topic.get_data(as_text=True)


def test_instructor_sees_topics(client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student B", topic="Pointer arithmetic")

    response = client.get(f"/session/{session_id}/instructor")

    assert "Pointer arithmetic" in response.get_data(as_text=True)


def test_instructor_calls_next_and_marks_done(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student B", topic="Pointers")
    join(session_id, name="Student A", topic="Timing")

    response = client.post(f"/session/{session_id}/call-next", follow_redirects=True)
    assert "Now serving Student B" in response.get_data(as_text=True)
    assert "Mark done" in response.get_data(as_text=True)

    response = client.post(f"/session/{session_id}/done", follow_redirects=True)
    assert "Student B is done" in response.get_data(as_text=True)

    with app.app_context():
        student_b = QueueEntry.query.filter_by(session_id=session_id, name="Student B").one()
        student_a = QueueEntry.query.filter_by(session_id=session_id, name="Student A").one()
        assert student_b.status == "done"
        assert student_a.status == "waiting"


def test_instructor_cannot_call_two_students_at_once(client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student B", topic="Pointers")
    join(session_id, name="Student A", topic="Timing")
    client.post(f"/session/{session_id}/call-next", follow_redirects=True)

    response = client.post(f"/session/{session_id}/call-next", follow_redirects=True)

    assert "Finish the current student" in response.get_data(as_text=True)


def test_calling_next_on_an_empty_queue_shows_a_message(client, make_session):
    session_id = make_session()

    response = client.post(f"/session/{session_id}/call-next", follow_redirects=True)

    assert "Nobody is waiting" in response.get_data(as_text=True)


def test_marking_done_without_a_student_shows_a_message(client, make_session):
    session_id = make_session()

    response = client.post(f"/session/{session_id}/done", follow_redirects=True)

    assert "Nobody is being served" in response.get_data(as_text=True)


def test_closing_a_session_removes_waiting_students(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student B", topic="Pointers")
    join(session_id, name="Student A", topic="Timing")

    response = client.post(f"/session/{session_id}/close", follow_redirects=True)

    assert "Session closed" in response.get_data(as_text=True)
    with app.app_context():
        session = db.session.get(OfficeHoursSession, session_id)
        assert session.is_open is False
        assert session.closed_at is not None
        statuses = {entry.name: entry.status for entry in session.entries}
        assert statuses == {"Student B": "cancelled", "Student A": "cancelled"}


def test_student_can_leave_the_queue(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Timing")
    entry_id = entry_id_for(app, session_id)

    response = client.post(f"/entry/{entry_id}/cancel", follow_redirects=True)

    assert "You left the queue." in response.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(QueueEntry, entry_id).status == "cancelled"


def test_a_different_browser_cannot_cancel_an_entry(app, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Timing")
    entry_id = entry_id_for(app, session_id)

    other_client = app.test_client()
    response = other_client.post(f"/entry/{entry_id}/cancel")

    assert response.status_code == 403


def test_anonymous_student_is_hidden_on_the_public_page(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Timing", anonymous="on")

    public_page = client.get(f"/session/{session_id}").get_data(as_text=True)
    instructor_page = client.get(f"/session/{session_id}/instructor").get_data(as_text=True)

    assert "Anonymous" in public_page
    assert "Student A" not in public_page
    assert "Student A" in instructor_page


def test_api_returns_positions_and_waits(client, make_session, join):
    session_id = make_session(avg_minutes=8)
    join(session_id, name="Student B", topic="Pointers")
    join(session_id, name="Student A", topic="Timing")

    data = client.get(f"/api/session/{session_id}").get_json()

    assert data["open"] is True
    assert [entry["name"] for entry in data["waiting"]] == ["Student B", "Student A"]
    assert data["waiting"][0]["position"] == 1
    assert data["waiting"][0]["wait"] == 8
    assert data["waiting"][1]["position"] == 2
    assert data["waiting"][1]["wait"] == 16


def test_faq_lists_tag_counts(app, client):
    with app.app_context():
        session = OfficeHoursSession(course="SET 312", instructor="Course Instructor")
        db.session.add(session)
        db.session.commit()
        db.session.add(
            QueueEntry(
                session_id=session.id,
                name="Student B",
                topic="Why is the CI red?",
                tag="Debugging",
                status="done",
                finished_at=datetime.now(),
            )
        )
        db.session.commit()

    response = client.get("/faq")

    assert "Debugging" in response.get_data(as_text=True)


def test_history_lists_a_closed_session(client, make_session):
    session_id = make_session(course="SET 312")
    client.post(f"/session/{session_id}/close", follow_redirects=True)

    response = client.get("/history")

    assert "SET 312" in response.get_data(as_text=True)
    assert "No sessions have been closed yet." not in response.get_data(as_text=True)


def test_history_empty_state(client):
    response = client.get("/history")

    assert "No sessions have been closed yet." in response.get_data(as_text=True)


def test_missing_page_returns_404(client):
    response = client.get("/session/999")

    assert response.status_code == 404
    assert "could not find" in response.get_data(as_text=True)


def test_health_check(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_instructor_can_remove_waiting_student(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Topic 1")
    join(session_id, name="Student B", topic="Topic 2")
    first_id = entry_id_for(app, session_id, "Student A")

    response = client.post(f"/session/{session_id}/remove/{first_id}", follow_redirects=True)

    assert "Removed Student A from the queue." in response.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(QueueEntry, first_id).status == "cancelled"


def test_instructor_can_update_avg_minutes(app, client, make_session):
    session_id = make_session(avg_minutes=8)

    bad = client.post(
        f"/session/{session_id}/avg-minutes",
        data={"avg_minutes": "120"},
        follow_redirects=True,
    )
    assert "between 1 and 60" in bad.get_data(as_text=True)

    ok = client.post(
        f"/session/{session_id}/avg-minutes",
        data={"avg_minutes": "12"},
        follow_redirects=True,
    )
    assert "updated to 12 min" in ok.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(OfficeHoursSession, session_id).avg_minutes == 12


def test_student_can_edit_own_topic(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Old topic")
    entry_id = entry_id_for(app, session_id)

    other_client = app.test_client()
    forbidden = other_client.post(f"/entry/{entry_id}/edit", data={"topic": "Hack"})
    assert forbidden.status_code == 403

    ok = client.post(
        f"/entry/{entry_id}/edit",
        data={"topic": "Updated topic"},
        follow_redirects=True,
    )
    assert "Your topic was updated." in ok.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(QueueEntry, entry_id).topic == "Updated topic"


def test_faq_supports_answers_and_filtering(client, make_session, join):
    session_id = make_session(course="SET 312")
    join(session_id, name="Student A", topic="Merge conflict", tag="Debugging")
    join(session_id, name="Student B", topic="Big-O runtime", tag="Concepts")

    client.post(f"/session/{session_id}/call-next")
    client.post(f"/session/{session_id}/done", data={"answer": "Run git pull --rebase."})
    client.post(f"/session/{session_id}/call-next")
    client.post(f"/session/{session_id}/done", data={"answer": "Count nested loops."})

    filtered = client.get("/faq?tag=Debugging&q=rebase").get_data(as_text=True)
    assert "Merge conflict" in filtered
    assert "Run git pull --rebase." in filtered
    assert "Big-O runtime" not in filtered


def test_history_filter_by_course(client, make_session):
    s1 = make_session(course="PHYS 202", instructor="Instructor A")
    s2 = make_session(course="CS 101", instructor="Instructor B")
    client.post(f"/session/{s1}/close")
    client.post(f"/session/{s2}/close")

    page = client.get("/history?q=CS+101").get_data(as_text=True)
    assert "CS 101" in page
    assert "PHYS 202" not in page


def test_vercel_ephemeral_sync_restores_created_session(app):
    app.config["VERCEL_EPHEMERAL"] = True
    client = app.test_client()

    created = client.post(
        "/sessions/new",
        data={"course": "CS 101", "instructor": "TA", "avg_minutes": "10"},
        follow_redirects=True,
    )
    assert "CS 101" in created.get_data(as_text=True)

    # Simulate a cold serverless container with an empty database.
    with app.app_context():
        db.drop_all()
        db.create_all()

    joined = client.post(
        "/session/1/join",
        data={"student_id": "2024001", "name": "Student A", "topic": "Recursion"},
        follow_redirects=True,
    )
    assert joined.status_code == 200
    assert "You are in the queue." in joined.get_data(as_text=True)


def test_dashboard_shows_role_selector(client):
    page = client.get("/").get_data(as_text=True)
    assert "Welcome to QueueBreakers" in page
    assert "I'm a Student" in page
    assert "I'm a TA / Instructor" in page


def test_student_portal_hides_instructor_controls(client, make_session):
    make_session(course="CS 205", instructor="TA Demo")
    page = client.get("/student?q=CS+205").get_data(as_text=True)
    assert "CS 205" in page
    assert "Join this queue" in page
    assert "Manage queue" not in page


def test_room_passcode_protects_instructor_controls(app, client):
    created = client.post(
        "/sessions/new",
        data={
            "course": "CS 301",
            "instructor": "TA Secure",
            "avg_minutes": "8",
            "passcode": "1234",
        },
        follow_redirects=True,
    )
    assert "Student link" in created.get_data(as_text=True)

    # A second browser (student) cannot open instructor controls without the PIN.
    other = app.test_client()
    gate = other.get("/session/1/instructor").get_data(as_text=True)
    assert "Enter room passcode" in gate
    assert other.post("/session/1/call-next").status_code == 403

    wrong = other.post("/session/1/unlock", data={"passcode": "0000"})
    assert wrong.status_code == 403

    right = other.post(
        "/session/1/unlock",
        data={"passcode": "1234"},
        follow_redirects=True,
    )
    assert "Student link" in right.get_data(as_text=True)


def test_student_id_and_optional_phone_privacy_and_csv(client, make_session, join):
    session_id = make_session()

    missing_id = join(session_id, name="Student A", topic="Pointers", student_id="   ")
    assert "Please enter your student ID." in missing_id.get_data(as_text=True)

    join(
        session_id,
        name="Student A",
        topic="Pointers",
        student_id="2024999",
        phone="01012345678",
    )

    # Same ID with a different name is blocked from joining twice.
    dup_id = join(session_id, name="Another Name", topic="Loops", student_id="2024999")
    assert "already in this queue" in dup_id.get_data(as_text=True)

    # Public queue and API never expose phone or other students' IDs.
    api_data = client.get(f"/api/session/{session_id}").get_json()
    assert "01012345678" not in str(api_data)
    assert "2024999" not in str(api_data)

    # Instructor dashboard and CSV export show ID and phone.
    inst = client.get(f"/session/{session_id}/instructor").get_data(as_text=True)
    assert "2024999" in inst
    assert "01012345678" in inst

    csv_resp = client.get(f"/session/{session_id}/export.csv")
    assert csv_resp.status_code == 200
    csv_text = csv_resp.get_data(as_text=True)
    assert "2024999,Student A,01012345678,Pointers" in csv_text


def test_instructor_password_gate_protects_staff_routes(app):
    app.config["INSTRUCTOR_AUTH_ENABLED"] = True
    app.config["INSTRUCTOR_PASSWORD"] = "secret-inst"
    app.config["TA_PASSWORD"] = "secret-ta"
    staff = app.test_client()

    # Unauthenticated visitor is redirected to login and blocked from POSTs.
    assert staff.get("/instructor").status_code == 302
    assert staff.post("/sessions/new", data={"course": "X", "instructor": "Y"}).status_code == 403

    bad = staff.post("/instructor-login", data={"password": "wrong"})
    assert bad.status_code == 403

    good_inst = staff.post(
        "/instructor-login",
        data={"password": "secret-inst", "next": "/instructor"},
        follow_redirects=True,
    )
    assert good_inst.status_code == 200
    assert "Instructor Workspace" in good_inst.get_data(as_text=True)

    locked = staff.post("/instructor/logout", follow_redirects=True)
    assert "Instructor / TA access locked." in locked.get_data(as_text=True)
    assert staff.get("/instructor").status_code == 302

    good_ta = staff.post(
        "/instructor-login",
        data={"password": "secret-ta", "next": "/instructor"},
        follow_redirects=True,
    )
    assert good_ta.status_code == 200
    assert "TA Workspace" in good_ta.get_data(as_text=True)


def test_schedule_calendar_and_day_filters(app, client):
    today = date.today()
    with app.app_context():
        db.session.add_all(
            [
                ScheduleEntry(
                    instructor="TA One",
                    course="SET 312",
                    day=today - timedelta(days=1),
                    status="available",
                    start_time="10:00",
                    end_time="12:00",
                ),
                ScheduleEntry(
                    instructor="TA Two",
                    course="CS 101",
                    day=today + timedelta(days=1),
                    status="off",
                    note="Sick leave",
                ),
            ]
        )
        db.session.commit()

    yday_page = client.get("/schedule?filter=yesterday").get_data(as_text=True)
    assert "TA One" in yday_page
    assert "TA Two" not in yday_page

    off_page = client.get("/schedule?filter=off").get_data(as_text=True)
    assert "TA Two" in off_page
    assert "Sick leave" in off_page
    assert "TA One" not in off_page


def test_instructor_can_add_delete_schedule_and_mark_urgent_off(app, client, make_session, join):
    session_id = make_session(course="SET 312", instructor="TA Urgent")
    join(session_id, name="Student A", topic="Lab check")

    # Add an available day on the calendar, then delete it.
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    added = client.post(
        "/instructor/schedule",
        data={
            "instructor": "TA Urgent",
            "course": "SET 312",
            "day": tomorrow,
            "status": "available",
            "start_time": "09:00",
            "end_time": "11:00",
        },
        follow_redirects=True,
    )
    assert "Saved Available for Tomorrow" in added.get_data(as_text=True)

    with app.app_context():
        item_id = ScheduleEntry.query.one().id

    deleted = client.post(f"/instructor/schedule/{item_id}/delete", follow_redirects=True)
    assert "Schedule entry removed." in deleted.get_data(as_text=True)

    # Mark Urgent Off Today -> closes today's open session and shows warning banner everywhere.
    urgent = client.post(
        "/instructor/urgent-off",
        data={"instructor": "TA Urgent", "note": "Family emergency"},
        follow_redirects=True,
    )
    assert "TA Urgent marked Urgent Off Today." in urgent.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(OfficeHoursSession, session_id).is_open is False

    student_portal = client.get("/student").get_data(as_text=True)
    assert "Off today — please do not wait" in student_portal
    assert "Family emergency" in student_portal


def test_join_enforces_15_char_student_id_and_egyptian_phone(app, client, make_session, join):
    session_id = make_session()

    too_long = join(session_id, name="Student A", topic="Lab", student_id="1" * 16)
    assert "at most 15" in too_long.get_data(as_text=True)

    bad_phone = join(
        session_id, name="Student A", topic="Lab", student_id="2024001", phone="01512345678"
    )
    assert "010, 011, or 012" in bad_phone.get_data(as_text=True)

    ok = join(
        session_id,
        name="Student A",
        topic="Lab",
        student_id="123456789012345",
        phone="+20 11 1234 5678",
    )
    assert "You are in the queue." in ok.get_data(as_text=True)
    with app.app_context():
        entry = QueueEntry.query.one()
        assert entry.student_id == "123456789012345"
        assert entry.phone == "01112345678"


def test_urgent_off_notifies_whatsapp_for_phone_and_in_app_without_phone(
    app, client, make_session
):
    session_id = make_session(course="SET 312", instructor="TA Urgent")

    student_with_phone = app.test_client()
    student_with_phone.post(
        f"/session/{session_id}/join",
        data={
            "student_id": "2024001",
            "name": "Phone Student",
            "phone": "01012345678",
            "topic": "Need help",
        },
        follow_redirects=True,
    )

    student_no_phone = app.test_client()
    student_no_phone.post(
        f"/session/{session_id}/join",
        data={
            "student_id": "2024002",
            "name": "NoPhone Student",
            "topic": "Lab question",
        },
        follow_redirects=True,
    )

    urgent = client.post(
        "/instructor/urgent-off",
        data={"instructor": "TA Urgent", "note": "Sudden travel"},
        follow_redirects=True,
    )
    inst_html = urgent.get_data(as_text=True)
    assert "TA Urgent marked Urgent Off Today." in inst_html
    assert "https://wa.me/201012345678?text=" in inst_html
    assert "Send WhatsApp" in inst_html
    assert "In-app notice queued" in inst_html

    with app.app_context():
        notifs = CancellationNotification.query.order_by(CancellationNotification.id.asc()).all()
        assert len(notifs) == 2
        assert notifs[0].channel == "whatsapp"
        assert notifs[0].delivery_status == "ready"
        assert notifs[1].channel == "in_app"
        assert notifs[1].delivery_status == "pending"
        in_app_id = notifs[1].id

    # Student without phone opens Student Portal or session page and sees cancellation notice.
    portal_html = student_no_phone.get("/student").get_data(as_text=True)
    assert "Sorry, your SET 312 appointment was cancelled." in portal_html
    assert "Register another time" in portal_html

    session_html = student_no_phone.get(f"/session/{session_id}").get_data(as_text=True)
    assert "Sorry, your appointment was cancelled." in session_html
    assert "Book another slot on Schedule" in session_html

    # Student can dismiss the notice after reading it.
    dismissed = student_no_phone.post(
        f"/notifications/{in_app_id}/dismiss",
        data={"next": "/student"},
        follow_redirects=True,
    )
    assert "Sorry, your SET 312 appointment was cancelled." not in dismissed.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(CancellationNotification, in_app_id).delivery_status == "acknowledged"


def test_urgent_off_sends_whatsapp_via_cloud_api_when_configured(
    app, client, make_session, monkeypatch
):
    session_id = make_session(course="CS 204", instructor="TA Cloud")
    student = app.test_client()
    student.post(
        f"/session/{session_id}/join",
        data={
            "student_id": "2024010",
            "name": "Cloud Student",
            "phone": "01212345678",
            "topic": "Trees",
        },
        follow_redirects=True,
    )

    monkeypatch.setenv("WHATSAPP_API_TOKEN", "test-token")
    monkeypatch.setenv("WHATSAPP_PHONE_NUMBER_ID", "123456")

    called = {}

    class FakeResp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def fake_urlopen(req, timeout=5):
        called["url"] = req.full_url
        called["body"] = req.data.decode("utf-8")
        return FakeResp()

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    resp = client.post(
        "/instructor/urgent-off",
        data={"instructor": "TA Cloud", "note": "Sick today"},
        follow_redirects=True,
    )
    assert "Sent via WhatsApp" in resp.get_data(as_text=True)
    assert "graph.facebook.com" in called["url"]
    assert "201212345678" in called["body"]
    with app.app_context():
        notif = CancellationNotification.query.one()
        assert notif.channel == "whatsapp"
        assert notif.delivery_status == "sent"


def test_vercel_ephemeral_sync_restores_cancellation_notifications(app):
    app.config["VERCEL_EPHEMERAL"] = True
    client = app.test_client()

    created = client.post(
        "/sessions/new",
        data={"course": "CS 101", "instructor": "TA Vercel", "avg_minutes": "10"},
        follow_redirects=True,
    )
    assert created.status_code == 200

    client.post(
        "/session/1/join",
        data={
            "student_id": "2024001",
            "name": "Student A",
            "phone": "01012345678",
            "topic": "Recursion",
        },
        follow_redirects=True,
    )

    client.post(
        "/instructor/urgent-off",
        data={"instructor": "TA Vercel", "note": "Urgent"},
        follow_redirects=True,
    )

    # Simulate cold serverless container reset.
    with app.app_context():
        db.drop_all()
        db.create_all()

    restored_inst = client.get("/instructor").get_data(as_text=True)
    assert "https://wa.me/201012345678?text=" in restored_inst

    restored_student = client.get("/student").get_data(as_text=True)
    assert "Sorry, your CS 101 appointment was cancelled." in restored_student


def test_navbar_shows_staff_login_when_locked_and_active_ticket_for_student(app, make_session):
    app.config["INSTRUCTOR_AUTH_ENABLED"] = True
    app.config["INSTRUCTOR_PASSWORD"] = "secret-inst"
    session_id = make_session(course="SET 312", avg_minutes=8)

    visitor = app.test_client()
    home_html = visitor.get("/").get_data(as_text=True)
    assert "Queue Breakers" in home_html
    assert "I'm a TA / Instructor" in home_html
    assert "/instructor-login" in home_html
    assert "TA / Instructor Hub" not in home_html
    assert "Sign out" not in home_html

    # Student joins -> Home and Student Portal show their live ticket shortcut.
    visitor.post(
        f"/session/{session_id}/join",
        data={"student_id": "2024001", "name": "Student A", "topic": "Pointers"},
        follow_redirects=True,
    )
    student_html = visitor.get("/student").get_data(as_text=True)
    assert "Your active spot: #1 in SET 312" in student_html
    assert "View my live ticket" in student_html

    # Staff signs in -> navbar shows TA / Instructor Hub + Sign out; switching to Student locks it.
    visitor.post(
        "/instructor-login",
        data={"password": "secret-inst", "next": "/instructor"},
        follow_redirects=True,
    )
    authed_home = visitor.get("/").get_data(as_text=True)
    assert "TA / Instructor Hub" in authed_home
    assert "Sign out" in authed_home

    # Visiting Student Portal locks TA/Instructor session automatically.
    visitor.get("/student")
    assert visitor.get("/instructor").status_code == 302

    # Legacy cookie without staff_auth_version or staff_authed_at is also rejected.
    with visitor.session_transaction() as sess:
        sess["instructor_authed"] = True
        sess.pop("staff_auth_version", None)
        sess.pop("staff_authed_at", None)
    assert visitor.get("/instructor").status_code == 302


def test_instructor_can_choose_email_or_whatsapp_for_new_bookings(app, client):
    # Open a room with Email booking alerts enabled.
    created = client.post(
        "/sessions/new",
        data={
            "course": "SET 312",
            "instructor": "TA Alert",
            "avg_minutes": "8",
            "alert_channel": "email",
            "alert_destination": "ta@ecu.edu.eg",
        },
        follow_redirects=True,
    )
    assert created.status_code == 200
    assert "Email: ta@ecu.edu.eg" in created.get_data(as_text=True)

    # A student registers -> BookingAlert is created for Email (mailto link + dashboard tab).
    student = app.test_client()
    student.post(
        "/session/1/join",
        data={"student_id": "2024001", "name": "Student One", "topic": "Lab 5"},
        follow_redirects=True,
    )

    with app.app_context():
        setting = SessionAlertSetting.query.filter_by(session_id=1).one()
        assert setting.channel == "email"
        assert setting.destination == "ta@ecu.edu.eg"
        alert = BookingAlert.query.one()
        assert alert.channel == "email"
        assert alert.destination == "ta@ecu.edu.eg"
        assert alert.delivery_status == "ready"
        assert alert.action_url.startswith("mailto:ta@ecu.edu.eg")

    # Instructor switches preference to WhatsApp inside the room and another student joins.
    updated = client.post(
        "/session/1/alert-setting",
        data={"alert_channel": "whatsapp", "alert_destination": "01012345678"},
        follow_redirects=True,
    )
    assert "Whatsapp (01012345678)" in updated.get_data(as_text=True)

    student2 = app.test_client()
    student2.post(
        "/session/1/join",
        data={"student_id": "2024002", "name": "Student Two", "topic": "Quiz"},
        follow_redirects=True,
    )

    inst_page = client.get("/session/1/instructor").get_data(as_text=True)
    assert "https://wa.me/201012345678?text=" in inst_page
    assert "Student Two" in inst_page

    hub_page = client.get("/instructor").get_data(as_text=True)
    assert "Booking alerts" in hub_page
    assert "mailto:ta@ecu.edu.eg" in hub_page
    assert "https://wa.me/201012345678?text=" in hub_page


def test_booking_alert_sends_email_via_smtp_when_configured(app, client, monkeypatch):
    client.post(
        "/sessions/new",
        data={
            "course": "SET 312",
            "instructor": "TA Mail",
            "avg_minutes": "8",
            "alert_channel": "email",
            "alert_destination": "ta@ecu.edu.eg",
        },
        follow_redirects=True,
    )

    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USER", "bot@example.com")
    monkeypatch.setenv("SMTP_PASS", "app-pass")

    sent_messages = []

    class FakeSMTP:
        def __init__(self, host, port, timeout=5):
            self.host = host
            self.port = port

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def ehlo(self):
            pass

        def starttls(self):
            pass

        def login(self, user, password):
            pass

        def send_message(self, msg):
            sent_messages.append(msg)

    monkeypatch.setattr("smtplib.SMTP", FakeSMTP)

    student = app.test_client()
    student.post(
        "/session/1/join",
        data={"student_id": "2024111", "name": "Student Mail", "topic": "SMTP check"},
        follow_redirects=True,
    )

    assert len(sent_messages) == 1
    assert sent_messages[0]["To"] == "ta@ecu.edu.eg"
    with app.app_context():
        alert = BookingAlert.query.one()
        assert alert.delivery_status == "sent"


def test_student_portal_lookup_by_student_id_from_another_device(app, client, make_session):
    session_id = make_session(course="SET 312", instructor="TA Lookup", avg_minutes=10)

    phone_browser = app.test_client()
    phone_browser.post(
        f"/session/{session_id}/join",
        data={
            "student_id": "2024555",
            "name": "Private Name",
            "phone": "01099998888",
            "topic": "Graphs",
        },
        follow_redirects=True,
    )

    other_device = app.test_client()
    lookup_active = other_device.get("/student?sid=2024555").get_data(as_text=True)
    assert "ID 2024555" in lookup_active
    assert "#1 in SET 312" in lookup_active
    assert "01099998888" not in lookup_active

    # Instructor cancels today -> other device sees cancellation notice by Student ID.
    client.post(
        "/instructor/urgent-off",
        data={"instructor": "TA Lookup", "note": "Sick"},
        follow_redirects=True,
    )
    lookup_cancelled = other_device.get("/student?sid=2024555").get_data(as_text=True)
    assert "Sorry, your SET 312 appointment was cancelled." in lookup_cancelled
    assert "Register another time" in lookup_cancelled


def test_instructor_can_mark_serving_student_as_no_show(app, client, make_session, join):
    session_id = make_session()
    join(session_id, name="Student A", topic="Topic 1")
    join(session_id, name="Student B", topic="Topic 2")

    client.post(f"/session/{session_id}/call-next", follow_redirects=True)
    resp = client.post(f"/session/{session_id}/no-show", follow_redirects=True)
    assert "Student A marked as no-show." in resp.get_data(as_text=True)

    with app.app_context():
        s_a = QueueEntry.query.filter_by(session_id=session_id, name="Student A").one()
        assert s_a.status == "no_show"
        assert s_a.status_label == "No-show"

    # Next student can now be called immediately.
    next_resp = client.post(f"/session/{session_id}/call-next", follow_redirects=True)
    assert "Now serving Student B" in next_resp.get_data(as_text=True)

    csv_text = client.get(f"/session/{session_id}/export.csv").get_data(as_text=True)
    assert "No-show" in csv_text


def test_urgent_off_closes_checked_rooms_and_supports_staff_accounts(app, make_session):
    app.config["INSTRUCTOR_AUTH_ENABLED"] = True
    app.config["INSTRUCTOR_PASSWORD"] = "admin-pass"

    room_id = make_session(course="CS 305", instructor="Eng. Sara")
    student = app.test_client()
    student.post(
        f"/session/{room_id}/join",
        data={"student_id": "2024777", "name": "Student X", "topic": "Labs"},
        follow_redirects=True,
    )

    admin = app.test_client()
    admin.post("/instructor-login", data={"password": "admin-pass"}, follow_redirects=True)
    created_acct = admin.post(
        "/instructor/accounts",
        data={
            "name": "Eng. Sara",
            "role": "TA",
            "password": "sara-pass",
            "phone": "01012345678",
        },
        follow_redirects=True,
    )
    assert "Created TA account for Eng. Sara." in created_acct.get_data(as_text=True)

    # Sara signs in on her own browser with her personal account.
    sara = app.test_client()
    sara_login = sara.post(
        "/instructor-login",
        data={"staff_name": "Eng. Sara", "password": "sara-pass", "next": "/instructor"},
        follow_redirects=True,
    )
    sara_html = sara_login.get_data(as_text=True)
    assert "Signed in as Eng. Sara (TA)." in sara_html
    assert 'value="Eng. Sara"' in sara_html
    assert 'value="01012345678"' in sara_html

    # Urgent off using checkbox closes the room even if typed name differs.
    urgent = sara.post(
        "/instructor/urgent-off",
        data={
            "instructor": "Sara",
            "note": "Traffic delay",
            "close_session_ids": [str(room_id)],
        },
        follow_redirects=True,
    )
    assert "Closed 1 open session(s) for today." in urgent.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(OfficeHoursSession, room_id).is_open is False





