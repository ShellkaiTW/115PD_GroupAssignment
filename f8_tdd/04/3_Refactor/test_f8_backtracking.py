import pytest

from f8_backtracking import backtracking_search


def make_course(course_id, credits, timeslots,
                is_required=False, enrolled=10, capacity=50):
    return {
        "course_id": course_id,
        "name": course_id,
        "credits": credits,
        "is_required": is_required,
        "capacity": capacity,
        "enrolled": enrolled,
        "timeslots": timeslots
    }


def make_constraints(required=None, min_credits=3,
                     max_credits=6, forbidden=None):
    return {
        "required_course_ids": required or [],
        "min_credits": min_credits,
        "max_credits": max_credits,
        "forbidden_timeslots": forbidden or []
    }


def test_finds_correct_feasible_schedule():
    courses = [
        make_course("A", 3, [(1, "1")]),
        make_course("B", 3, [(1, "2")]),
        make_course("C", 3, [(1, "3")])
    ]
    constraints = make_constraints(min_credits=3, max_credits=6)

    result = backtracking_search(courses, constraints)

    assert result["feasible_schedules"] == [
        ["A"], ["A", "B"], ["A", "C"],
        ["B"], ["B", "C"], ["C"]
    ]
    assert result["feasible_count"] == 6


def test_required_course_must_be_selected():
    courses = [
        make_course("A", 3, [(1, "1")]),
        make_course("B", 3, [(1, "2")])
    ]
    constraints = make_constraints(
        required=["A"], min_credits=3, max_credits=6
    )

    result = backtracking_search(courses, constraints)

    assert result["feasible_count"] > 0
    assert all("A" in schedule for schedule in result["feasible_schedules"])


def test_conflicting_courses_are_not_selected_together():
    courses = [
        make_course("A", 3, [(1, "1")]),
        make_course("B", 3, [(1, "1")])
    ]
    constraints = make_constraints(min_credits=3, max_credits=6)

    result = backtracking_search(courses, constraints)

    assert all(
        not ("A" in schedule and "B" in schedule)
        for schedule in result["feasible_schedules"]
    )


def test_no_feasible_schedule():
    courses = [make_course("A", 3, [(1, "1")])]
    constraints = make_constraints(
        required=["A"], min_credits=6, max_credits=6
    )

    result = backtracking_search(courses, constraints)

    assert result["feasible_schedules"] == []
    assert result["feasible_count"] == 0


def test_partial_credit_pruning():
    courses = [
        make_course("A", 3, [(1, "1")]),
        make_course("B", 3, [(1, "2")]),
        make_course("C", 3, [(1, "3")]),
        make_course("D", 3, [(1, "4")])
    ]
    constraints = make_constraints(min_credits=3, max_credits=3)

    result = backtracking_search(courses, constraints)

    assert result["feasible_count"] == 4
    assert result["nodes_visited"] < 2 ** 4


def test_result_contains_search_information():
    courses = [make_course("A", 3, [(1, "1")])]
    constraints = make_constraints(min_credits=3, max_credits=3)

    result = backtracking_search(courses, constraints)

    assert result["algorithm"] == "backtracking"
    assert "feasible_schedules" in result
    assert "feasible_count" in result
    assert result["nodes_visited"] > 0
    assert result["elapsed_time"] >= 0
    assert isinstance(result["timed_out"], bool)


def test_timeout():
    courses = [make_course("A", 3, [(1, "1")])]
    constraints = make_constraints(min_credits=3, max_credits=3)

    result = backtracking_search(
        courses, constraints, timeout_seconds=1e-12
    )

    assert result["timed_out"] is True


@pytest.mark.parametrize("timeout", [0, -1])
def test_invalid_timeout_raises_value_error(timeout):
    courses = []
    constraints = make_constraints()

    with pytest.raises(ValueError):
        backtracking_search(courses, constraints, timeout_seconds=timeout)
