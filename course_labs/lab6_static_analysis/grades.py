GRADE_BANDS = (
    (90, "A"),
    (80, "B"),
    (70, "C"),
    (60, "D"),
)
MIN_SCORE = 0
MAX_SCORE = 100


def letter_grade(score):
    if not MIN_SCORE <= score <= MAX_SCORE:
        raise ValueError("Score must be between 0 and 100.")

    for minimum, letter in GRADE_BANDS:
        if score >= minimum:
            return letter
    return "F"
