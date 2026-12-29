"""
F7 - 偏好評分對接模組
狀態：Refactor
"""

import sys
from pathlib import Path
from typing import Any


def _ensure_f7_import_path() -> None:
    """向上尋找包含 f7_scorer.py 的 f7/ 資料夾，確保 f7 內部相依模組可正常匯入。"""
    current_dir = Path(__file__).resolve().parent
    for parent in (current_dir, *current_dir.parents):
        f7_dir = parent / "f7"
        if (f7_dir / "f7_scorer.py").is_file():
            f7_path = str(f7_dir)
            if f7_path not in sys.path:
                sys.path.insert(0, f7_path)
            return


_ensure_f7_import_path()
from f7_scorer import score_and_rank_schedules


def _extract_scoring_kwargs(preferences: dict | None) -> dict[str, Any]:
    """驗證並提取出 f7_scorer.score_and_rank_schedules 所需的偏好參數。"""
    if preferences is None:
        return {
            "preferred_ids": None,
            "weights": None,
            "preferred_days": None,
        }
    if not isinstance(preferences, dict):
        raise ValueError("preferences 必須為 dict 或 None")

    return {
        "preferred_ids": preferences.get("preferred_ids"),
        "weights": preferences.get("weights"),
        "preferred_days": preferences.get("preferred_days"),
    }


def rank_schedules_with_preferences(
    feasible_schedules: list[list[dict]],
    preferences: dict | None = None,
) -> list[dict]:
    """解析偏好設定並呼叫 f7_scorer.score_and_rank_schedules 進行評分與降冪排序。

    Args:
        feasible_schedules: 通過前段篩選（如 F8／F9）的課表清單，每張課表為課程字典串列。
        preferences: 偏好設定字典，可選欄位為 preferred_ids、weights、preferred_days；
            若為 None 或缺少欄位則沿用 f7_scorer 預設值。

    Returns:
        依總分降冪排列的評分結果字典串列（每筆含 schedule、score、metrics）。

    Raises:
        ValueError: 當 preferences 非 dict 且非 None 時拋出。
    """
    if not feasible_schedules:
        return []

    scoring_kwargs = _extract_scoring_kwargs(preferences)
    return score_and_rank_schedules(feasible_schedules, **scoring_kwargs)
