from behave import given, then, when

from web_app.models import QueueEntry


def api(context):
    response = context.client.get(f"/api/session/{context.session_id}")
    assert response.status_code == 200
    return response.get_json()


def join_queue(context, name, topic, **extra):
    student_id = extra.pop("student_id", f"ID-{''.join(name.split()).lower()}")
    data = {"student_id": student_id, "name": name, "topic": topic}
    data.update(extra)
    context.response = context.client.post(
        f"/session/{context.session_id}/join",
        data=data,
        follow_redirects=True,
    )
    context.last_name = name

    with context.app.app_context():
        entry = (
            QueueEntry.query.filter_by(session_id=context.session_id, name=name)
            .order_by(QueueEntry.id.desc())
            .first()
        )
        if entry:
            context.entries[name] = entry.id


def entry_from_api(context, name):
    data = api(context)
    entries = ([data["serving"]] if data["serving"] else []) + data["waiting"]
    return next((entry for entry in entries if entry["name"] == name), None)


@given('an open office hours session for "{course}" with {minutes:d} minutes per student')
def step_open_session(context, course, minutes):
    response = context.client.post(
        "/sessions/new",
        data={
            "course": course,
            "instructor": "Course Instructor",
            "location": "B204",
            "avg_minutes": str(minutes),
        },
    )
    assert response.status_code == 302
    context.session_id = int(response.headers["Location"].split("/")[2])


@given("the session is closed")
def step_close_session(context):
    response = context.client.post(f"/session/{context.session_id}/close")
    assert response.status_code == 302


@given('"{name}" joins with topic "{topic}"')
def step_given_joins(context, name, topic):
    join_queue(context, name, topic)
    assert context.response.status_code == 200
    assert entry_from_api(context, name) is not None


@when('"{name}" joins with topic "{topic}"')
def step_when_joins(context, name, topic):
    join_queue(context, name, topic)


@when('"{name}" tries to join with topic "{topic}"')
def step_tries_to_join(context, name, topic):
    join_queue(context, name, topic)


@when('"{name}" tries to join again with topic "{topic}"')
def step_tries_to_join_again(context, name, topic):
    join_queue(context, name, topic)


@then('the request is rejected with "{text}"')
def step_rejected(context, text):
    assert context.response is not None
    assert text in context.response.get_data(as_text=True)


@then('"{name}" should be at position {position:d}')
def step_position(context, name, position):
    entry = entry_from_api(context, name)
    assert entry is not None, f"{name} is not in the queue"
    assert entry["position"] == position, entry


@then("her estimated wait is {minutes:d} minutes")
def step_wait(context, minutes):
    entry = entry_from_api(context, context.last_name)
    assert entry is not None, f"{context.last_name} is not in the queue"
    assert entry["wait"] == minutes, entry


@then("there should be {count:d} waiting entries")
def step_waiting_count(context, count):
    assert len(api(context)["waiting"]) == count


@when("the instructor calls the next student")
def step_call_next(context):
    context.response = context.client.post(
        f"/session/{context.session_id}/call-next",
        follow_redirects=True,
    )
    assert context.response.status_code == 200


@when("the instructor marks the current student done")
def step_mark_done(context):
    context.response = context.client.post(
        f"/session/{context.session_id}/done",
        follow_redirects=True,
    )
    assert context.response.status_code == 200


@then('"{name}" is being served')
def step_serving(context, name):
    serving = api(context)["serving"]
    assert serving is not None
    assert serving["name"] == name


@then("the queue should be empty")
def step_empty(context):
    data = api(context)
    assert data["serving"] is None
    assert data["waiting"] == []


@when('"{name}" leaves the queue')
def step_leave(context, name):
    entry_id = context.entries.get(name)
    if entry_id is None:
        with context.app.app_context():
            entry_id = QueueEntry.query.filter_by(
                session_id=context.session_id, name=name
            ).one().id
    context.response = context.client.post(
        f"/entry/{entry_id}/cancel",
        follow_redirects=True,
    )
    assert context.response.status_code == 200


@then('"{name}" should not be in the waiting list')
def step_not_waiting(context, name):
    names = [entry["name"] for entry in api(context)["waiting"]]
    assert name not in names
