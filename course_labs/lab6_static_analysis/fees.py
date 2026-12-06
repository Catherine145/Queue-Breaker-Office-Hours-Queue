"""Tuition fee calculation after refactoring the legacy module."""

from dataclasses import dataclass
from enum import Enum

TUITION_PER_HOUR = 350
STAFF_CHILD_RATE = 0.5
SCHOLARSHIP_RATE = 0.0
LARGE_FEE_THRESHOLD = 6000
LARGE_FEE_REDUCTION = 200
SUMMER_FEE = 150


class StudentType(Enum):
    REGULAR = 1
    STAFF_CHILD = 2
    SCHOLARSHIP = 3


RATES = {
    StudentType.REGULAR: 1.0,
    StudentType.STAFF_CHILD: STAFF_CHILD_RATE,
    StudentType.SCHOLARSHIP: SCHOLARSHIP_RATE,
}


@dataclass(frozen=True)
class Course:
    hours: int


def tuition_fee(courses, kind, summer=False, discount=0, extras=()):
    total = sum(course.hours * TUITION_PER_HOUR * RATES[kind] for course in courses)

    if total > LARGE_FEE_THRESHOLD:
        total -= LARGE_FEE_REDUCTION
    if summer:
        total += SUMMER_FEE

    return total - discount + sum(extras)


def process_all(students):
    fees = {}
    for student in students:
        fees[student["name"]] = tuition_fee(
            student["courses"],
            student["type"],
            student["summer"],
        )
    return fees


def fee_report(student_type, total):
    label = {
        StudentType.REGULAR: "Student fee",
        StudentType.STAFF_CHILD: "Staff child fee",
        StudentType.SCHOLARSHIP: "Scholarship fee",
    }[student_type]
    text = f"{label}: {total}"
    if total > LARGE_FEE_THRESHOLD:
        text += " (high fee)"
    return text
