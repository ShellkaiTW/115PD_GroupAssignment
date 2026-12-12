try:
    from f8_dataset import generate_f8_dataset
except ImportError:
    generate_f8_dataset = None

try:
    from f8_exhaustive import exhaustive_search
except ImportError:
    exhaustive_search = None

try:
    from f8_backtracking import backtracking_search
except ImportError:
    backtracking_search = None

try:
    from f8_verifier import verify_consistency
except ImportError:
    verify_consistency = None


def _calculate_speedup(exhaustive_result: dict, backtracking_result: dict):
    if exhaustive_result["timed_out"] or backtracking_result["timed_out"]:
        return None
    bt_time = backtracking_result["elapsed_time"]
    if bt_time <= 0:
        return None
    return round(exhaustive_result["elapsed_time"] / bt_time, 2)


def _run_single_benchmark(num_candidates: int, timeout_seconds: float) -> dict:
    if (
        generate_f8_dataset is None
        or exhaustive_search is None
        or backtracking_search is None
        or verify_consistency is None
    ):
        raise ImportError("missing f8 modules")

    candidate_courses, constraints = generate_f8_dataset(num_candidates)
    ex_res = exhaustive_search(candidate_courses, constraints, timeout_seconds=timeout_seconds)
    bt_res = backtracking_search(candidate_courses, constraints, timeout_seconds=timeout_seconds)
    verify_res = verify_consistency(ex_res, bt_res)

    return {
        "num_candidates": num_candidates,
        "exhaustive_nodes": ex_res["nodes_visited"],
        "exhaustive_time": ex_res["elapsed_time"],
        "exhaustive_count": ex_res["feasible_count"],
        "exhaustive_timed_out": ex_res["timed_out"],
        "backtracking_nodes": bt_res["nodes_visited"],
        "backtracking_time": bt_res["elapsed_time"],
        "backtracking_count": bt_res["feasible_count"],
        "backtracking_timed_out": bt_res["timed_out"],
        "speedup": _calculate_speedup(ex_res, bt_res),
        "is_consistent": verify_res["is_consistent"],
        "consistency_status": verify_res["status"],
    }


def run_f8_benchmark(dataset_sizes: list = None, timeout_seconds: float = 10.0) -> list:
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than 0")

    target_sizes = [8, 12, 16] if dataset_sizes is None else list(dataset_sizes)
    if not target_sizes:
        raise ValueError("dataset_sizes cannot be empty")

    return [_run_single_benchmark(size, timeout_seconds) for size in target_sizes]


def _format_elapsed_time(elapsed_time: float, timed_out: bool) -> str:
    if timed_out:
        return f">{elapsed_time:.1f}s (超時未完成)"
    return f"{elapsed_time:.4f}"


def _format_feasible_count(row: dict) -> str:
    ex_count = row["exhaustive_count"]
    bt_count = row["backtracking_count"]
    if ex_count == bt_count:
        return str(bt_count)
    return f"窮舉:{ex_count} / 回溯:{bt_count}"


def _format_benchmark_row(row: dict) -> str:
    ex_time_str = _format_elapsed_time(row["exhaustive_time"], row["exhaustive_timed_out"])
    bt_time_str = _format_elapsed_time(row["backtracking_time"], row["backtracking_timed_out"])
    count_str = _format_feasible_count(row)
    speedup_str = f"{row['speedup']}x" if row["speedup"] is not None else "N/A"
    consistency_label = "一致" if row["is_consistent"] else "不一致"
    status_str = f"{row['consistency_status']} ({consistency_label})"

    return (
        f"| {row['num_candidates']} | {row['exhaustive_nodes']} | {ex_time_str} | "
        f"{row['backtracking_nodes']} | {bt_time_str} | {count_str} | {speedup_str} | {status_str} |"
    )


def format_benchmark_report(benchmark_rows: list) -> str:
    if not benchmark_rows:
        return "目前無任何效能實驗數據可顯示。"

    header_lines = [
        "| 候選課程數 | 窮舉節點數 | 窮舉時間(秒) | 回溯節點數 | 回溯時間(秒) | 可行解數 | 加速比 | 一致性狀態 |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    body_lines = [_format_benchmark_row(row) for row in benchmark_rows]
    return "\n".join(header_lines + body_lines)
