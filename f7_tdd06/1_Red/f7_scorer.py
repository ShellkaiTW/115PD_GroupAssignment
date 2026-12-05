
PERIOD_INDEX_MAP = {p: idx for idx, p in enumerate("123456789abc")}


def _group_day_period_indices(schedule: list) -> dict:
    day_periods = {}
    for course in schedule:
        for raw_slot in course.get("class_time", []):
            slot = str(raw_slot).strip().lower()
            if len(slot) >= 2 and slot[1] in PERIOD_INDEX_MAP:
                day_periods.setdefault(slot[0], set()).add(PERIOD_INDEX_MAP[slot[1]])
    return day_periods


def calc_gaps_and_preference_ratio(
    schedule: list,
    preferred_ids: list = None,
) -> tuple:
    if not schedule:
        return 0, 0.0

    day_periods = _group_day_period_indices(schedule)
    total_gaps = sum(
        (max(indices) - min(indices) + 1) - len(indices)
        for indices in day_periods.values()
    )

    preferred_set = set(preferred_ids or [])
    total_credits = sum(float(c.get("credits", 0)) for c in schedule)
    if total_credits <= 0.0 or not preferred_set:
        return total_gaps, 0.0

    pref_credits = sum(
        float(c.get("credits", 0))
        for c in schedule
        if c.get("course_id") in preferred_set
    )
    return total_gaps, pref_credits / total_credits


from f7_searcher import calc_days_and_early_classes


def score_and_rank_schedules(
    schedules: list,
    preferred_ids: list = None,
    weights: dict = None,
    preferred_days: list = None,
) -> list:


    pass
