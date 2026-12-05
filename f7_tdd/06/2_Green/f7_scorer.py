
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

    if not schedules:
        return []

    w_days = weights["days"] if (weights is not None and "days" in weights) else 8.0
    w_gaps = weights["gaps"] if (weights is not None and "gaps" in weights) else 5.0
    w_early = weights["early"] if (weights is not None and "early" in weights) else 10.0
    w_pref = weights["pref"] if (weights is not None and "pref" in weights) else 0.3
    w_conc = weights["conc"] if (weights is not None and "conc" in weights) else 0.2

    ranked_list = []
    for sched in schedules:
        school_days, early_classes = calc_days_and_early_classes(sched)
        total_gaps, pref_ratio = calc_gaps_and_preference_ratio(sched, preferred_ids)
        total_credits = sum(float(c.get("credits", 0)) for c in sched)

    
        day_periods = _group_day_period_indices(sched)
        total_slots = sum(len(idxs) for idxs in day_periods.values())
        if total_slots == 0:
            conc_ratio = 0.0
        elif preferred_days:
            pref_day_set = {str(d).strip() for d in preferred_days}
            matched = sum(len(idxs) for d, idxs in day_periods.items() if d in pref_day_set)
            conc_ratio = matched / total_slots
        else:
            total_span = sum((max(idxs) - min(idxs) + 1) for idxs in day_periods.values())
            conc_ratio = total_slots / total_span if total_span > 0 else 0.0

        score = (
            100.0
            - w_days * school_days
            - w_gaps * total_gaps
            - w_early * early_classes
            + w_pref * (pref_ratio * 100.0)
            + w_conc * (conc_ratio * 100.0)
        )

        ranked_list.append({
            "schedule": sched,
            "score": round(score, 2),
            "metrics": {
                "total_credits": total_credits,
                "school_days": school_days,
                "early_classes": early_classes,
                "total_gaps": total_gaps,
                "pref_ratio": round(pref_ratio, 4),
                "conc_ratio": round(conc_ratio, 4),
            },
        })

    ranked_list.sort(key=lambda item: item["score"], reverse=True)
    return ranked_list
