"""
F7 - 偏好評分對接模組
狀態：Red
"""

def rank_schedules_with_preferences(
    feasible_schedules: list[list[dict]],
    preferences: dict | None = None,
) -> list[dict]:
    """解析偏好設定並呼叫 f7_scorer.score_and_rank_schedules 進行評分與降冪排序。"""
    raise NotImplementedError("TDD Red: 尚未實作 rank_schedules_with_preferences")
