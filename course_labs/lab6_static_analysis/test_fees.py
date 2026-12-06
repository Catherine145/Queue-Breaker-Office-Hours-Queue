import pytest

from fees import Course, StudentType, fee_report, process_all, tuition_fee
from legacy_fees import calc


def legacy_courses(*hours):
    return [{"h": h} for h in hours]


def courses(*hours):
    return [Course(h) for h in hours]


def student(name, kind):
    return {"name": name, "type": kind, "courses": courses(3), "summer": False}


@pytest.mark.parametrize(
    "hours, code, kind, summer",
    [
        ((3, 3, 3), 1, StudentType.REGULAR, False),
        ((3, 3, 3, 3, 3, 3), 1, StudentType.REGULAR, True),
        ((3, 4), 2, StudentType.STAFF_CHILD, False),
        ((3, 3), 3, StudentType.SCHOLARSHIP, True),
    ],
)
def test_same_result_as_legacy(hours, code, kind, summer):
    old = calc(legacy_courses(*hours), code, 2026, summer, None)
    new = tuition_fee(courses(*hours), kind, summer)
    assert new == old


def test_large_fee_gets_reduction():
    assert tuition_fee(courses(6, 6, 6), StudentType.REGULAR) == 6100


def test_scholarship_student_is_not_skipped():
    students = [
        student("Student A", StudentType.REGULAR),
        student("Student B", StudentType.SCHOLARSHIP),
    ]
    assert process_all(students) == {"Student A": 1050, "Student B": 0}


def test_scholarship_first_also_gets_a_fee():
    students = [
        student("Student B", StudentType.SCHOLARSHIP),
        student("Student A", StudentType.REGULAR),
    ]
    assert process_all(students) == {"Student B": 0, "Student A": 1050}


def test_staff_child_pays_half():
    assert tuition_fee(courses(4), StudentType.STAFF_CHILD) == 700


def test_summer_adds_fee():
    assert tuition_fee(courses(3), StudentType.REGULAR, summer=True) == 1200


def test_discount_is_subtracted():
    assert tuition_fee(courses(6), StudentType.REGULAR, discount=500) == 1600


def test_extra_charges_are_added():
    assert tuition_fee(courses(2), StudentType.REGULAR, extras=(100, 50)) == 850


def test_high_fee_has_label():
    assert fee_report(StudentType.REGULAR, 6300) == "Student fee: 6300 (high fee)"
