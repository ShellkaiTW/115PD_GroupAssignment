import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))
if (CURRENT_DIR.parent / "f7").exists() and str(CURRENT_DIR.parent / "f7") not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR.parent / "f7"))

from f7_scorer import score_and_rank_schedules



def _two_competing_schedules():
   
    schedule_compact = [
        {"course_id": "MS101", "course_name": "材料導論", "credits": 3, "class_time": ["22", "23", "24"]},
        {"course_id": "MS202", "course_name": "材料熱力學", "credits": 3, "class_time": ["25", "26", "27"]},
    ]

    
    schedule_preferred = [
        {"course_id": "AI101", "course_name": "人工智慧導論", "credits": 3, "class_time": ["11", "12", "13"]},
        {"course_id": "DS201", "course_name": "資料科學實務", "credits": 3, "class_time": ["16", "41", "42"]},
    ]
    return schedule_compact, schedule_preferred


def test_changing_weights_changes_first_place_schedule():
   
    schedule_compact, schedule_preferred = _two_competing_schedules()
    schedules = [schedule_compact, schedule_preferred]
    preferred_ids = ["AI101", "DS201"]

 
    comfort_weights = {
        "days": 10.0,
        "gaps": 8.0,
        "early": 15.0,
        "pref": 0.1,
        "conc": 0.2,
    }
    ranked_comfort = score_and_rank_schedules(
        schedules, preferred_ids=preferred_ids, weights=comfort_weights
    )
    assert len(ranked_comfort) == 2
    assert ranked_comfort[0]["score"] > ranked_comfort[1]["score"]
    assert ranked_comfort[0]["schedule"] == schedule_compact

  
    interest_weights = {
        "days": 2.0,
        "gaps": 1.0,
        "early": 2.0,
        "pref": 0.9,
        "conc": 0.1,
    }
    ranked_interest = score_and_rank_schedules(
        schedules, preferred_ids=preferred_ids, weights=interest_weights
    )
    assert len(ranked_interest) == 2
    assert ranked_interest[0]["score"] > ranked_interest[1]["score"]
    assert ranked_interest[0]["schedule"] == schedule_preferred


def test_default_weights_sort_scores_descending():
    
    schedule_compact, schedule_preferred = _two_competing_schedules()
    ranked = score_and_rank_schedules(
        [schedule_preferred, schedule_compact],
        preferred_ids=[],
    )
    assert ranked[0]["score"] >= ranked[1]["score"]
    assert ranked[0]["schedule"] == schedule_compact
    assert "metrics" in ranked[0]
    assert ranked[0]["metrics"]["school_days"] == 1
    assert ranked[0]["metrics"]["early_classes"] == 0
    assert ranked[0]["metrics"]["total_gaps"] == 0


def test_partial_custom_weights_and_empty_input():
   
    assert score_and_rank_schedules([]) == []

    schedule_compact, _ = _two_competing_schedules()
    ranked = score_and_rank_schedules([schedule_compact], weights={"days": 12.0})
    assert len(ranked) == 1
    assert isinstance(ranked[0]["score"], float)
