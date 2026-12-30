REQUIRED_ROUTE_KEYS = {"algorithm", "reachable", "path", "cost"}
REQUIRED_CHECKER_KEYS = {"is_feasible", "segments", "conflicts"}
REQUIRED_PIPELINE_KEYS = {
    "algorithm",
    "check_travel",
    "raw_feasible_count",
    "final_feasible_count",
    "search_nodes",
    "elapsed_time",
    "stage_times",
    "timed_out",
    "recommendations",
}
REQUIRED_STAGE_TIME_KEYS = {"f8_search", "f9_filter", "f7_rank"}
REQUIRED_RECOMMENDATION_KEYS = {"rank", "score", "metrics", "courses", "travel_summary"}
VALID_ALGORITHMS = {"backtracking", "exhaustive"}


def build_sample_data_json() -> dict:
    pass


def build_sample_campus_map() -> dict:
    pass


def build_sample_v13_dataset() -> dict:
    pass


def convert_course_to_f8_format(course: dict) -> dict:
    pass


def restore_schedules_by_id(id_schedules: list[list[str]], courses_data: list[dict]) -> list[list[dict]]:
    pass


def validate_data_json_schema(data: dict) -> list[str]:
    pass


def validate_campus_map_schema(campus_map: dict) -> list[str]:
    pass


def validate_route_result_schema(result: dict) -> list[str]:
    pass


def validate_checker_result_schema(result: dict) -> list[str]:
    pass


def validate_f7_ranked_schema(ranked: list[dict]) -> list[str]:
    pass


def validate_pipeline_result_schema(result: dict) -> list[str]:
    pass


def inspect_module_exports(module_exports: dict[str, set[str]]) -> dict[str, list[str]]:
    pass
