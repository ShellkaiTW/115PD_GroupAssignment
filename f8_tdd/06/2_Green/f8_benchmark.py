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


def run_f8_benchmark(dataset_sizes: list = None, timeout_seconds: float = 10.0) -> list:
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be greater than 0")

    if dataset_sizes is None:
        sizes = [8, 12, 16]
    else:
        sizes = list(dataset_sizes)

    if len(sizes) == 0:
        raise ValueError("dataset_sizes cannot be empty")

    if (
        generate_f8_dataset is None
        or exhaustive_search is None
        or backtracking_search is None
        or verify_consistency is None
    ):
        raise ImportError("missing f8 modules")

    benchmark_rows = []
    for size in sizes:
        candidate_courses, constraints = generate_f8_dataset(size)
        ex_res = exhaustive_search(candidate_courses, constraints, timeout_seconds=timeout_seconds)
        bt_res = backtracking_search(candidate_courses, constraints, timeout_seconds=timeout_seconds)
        verify_res = verify_consistency(ex_res, bt_res)

        if not ex_res["timed_out"] and not bt_res["timed_out"] and bt_res["elapsed_time"] > 0:
            speedup = round(ex_res["elapsed_time"] / bt_res["elapsed_time"], 2)
        else:
            speedup = None

        benchmark_rows.append({
            "num_candidates": size,
            "exhaustive_nodes": ex_res["nodes_visited"],
            "exhaustive_time": ex_res["elapsed_time"],
            "exhaustive_count": ex_res["feasible_count"],
            "exhaustive_timed_out": ex_res["timed_out"],
            "backtracking_nodes": bt_res["nodes_visited"],
            "backtracking_time": bt_res["elapsed_time"],
            "backtracking_count": bt_res["feasible_count"],
            "backtracking_timed_out": bt_res["timed_out"],
            "speedup": speedup,
            "is_consistent": verify_res["is_consistent"],
            "consistency_status": verify_res["status"],
        })

    return benchmark_rows


def format_benchmark_report(benchmark_rows: list) -> str:
    if not benchmark_rows:
        return "目前無任何效能實驗數據可顯示。"

    lines = [
        "| 候選課程數 | 窮舉節點數 | 窮舉時間(秒) | 回溯節點數 | 回溯時間(秒) | 可行解數 | 加速比 | 一致性狀態 |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for row in benchmark_rows:
        if row["exhaustive_timed_out"]:
            ex_time_str = f">{row['exhaustive_time']:.1f}s (超時未完成)"
        else:
            ex_time_str = f"{row['exhaustive_time']:.4f}"

        if row["backtracking_timed_out"]:
            bt_time_str = f">{row['backtracking_time']:.1f}s (超時未完成)"
        else:
            bt_time_str = f"{row['backtracking_time']:.4f}"

        if row["exhaustive_count"] == row["backtracking_count"]:
            count_str = str(row["backtracking_count"])
        else:
            count_str = f"窮舉:{row['exhaustive_count']} / 回溯:{row['backtracking_count']}"

        speedup_str = f"{row['speedup']}x" if row["speedup"] is not None else "N/A"
        status_label = "一致" if row["is_consistent"] else "不一致"
        status_str = f"{row['consistency_status']} ({status_label})"

        lines.append(
            f"| {row['num_candidates']} | {row['exhaustive_nodes']} | {ex_time_str} | "
            f"{row['backtracking_nodes']} | {bt_time_str} | {count_str} | {speedup_str} | {status_str} |"
        )

    return "\n".join(lines)
