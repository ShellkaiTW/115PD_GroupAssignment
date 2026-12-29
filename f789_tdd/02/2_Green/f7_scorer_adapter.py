"""
F7 - 偏好評分對接模組
狀態：Green
"""

import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
for parent in (CURRENT_DIR, *CURRENT_DIR.parents):
    f7_dir = parent / "f7"
    if (f7_dir / "f7_scorer.py").is_file():
        if str(f7_dir) not in sys.path:
            sys.path.insert(0, str(f7_dir))
        break

from f7_scorer import score_and_rank_schedules


def rank_schedules_with_preferences(
    feasible_schedules: list[list[dict]],
    preferences: dict | None = None,
) -> list[dict]:
    """解析偏好設定並呼叫 f7_scorer.score_and_rank_schedules 進行評分與降冪排序。"""
    if not feasible_schedules:
        return []

    if preferences is not None and not isinstance(preferences, dict):
        raise ValueError("preferences 必須為 dict 或 None")

    prefs = preferences or {}
    return score_and_rank_schedules(
        feasible_schedules,
        preferred_ids=prefs.get("preferred_ids"),
        weights=prefs.get("weights"),
        preferred_days=prefs.get("preferred_days"),
    )
