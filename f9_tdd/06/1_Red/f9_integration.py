try:
    from f9_building_adapter import get_course_building
except ImportError:
    get_course_building = None

try:
    from f9_bfs import bfs_shortest_path
except ImportError:
    bfs_shortest_path = None

try:
    from f9_dijkstra import dijkstra_shortest_path
except ImportError:
    dijkstra_shortest_path = None

try:
    from f9_schedule_checker import check_schedule_travel_time
except ImportError:
    check_schedule_travel_time = None


def filter_schedules_by_travel_time(
    candidate_schedules: list[list[dict]],
    graph: dict,
    room_map: dict,
    check_travel: bool = True,
) -> list[list[dict]]:
    pass


def query_campus_route(
    graph: dict,
    room_map: dict,
    start_name: str,
    end_name: str,
    mode: str = "dijkstra",
) -> dict:
    pass


def format_schedule_travel_summary(schedule_result: dict) -> str:
    pass
