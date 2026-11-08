import pytest

import timetable
import f3_freeSlotRange as free_slot


# ------------------------------
# 一、課程資料映射 fetch_course
# ------------------------------

def test_fetch_course_returns_all_existing_selected_courses(f3_data, student_with_courses):
    result = timetable.fetch_course(f3_data, student_with_courses)
    assert len(result) == 7
    assert result[0]["id"] == "F3C001"
    assert result[0]["name"] == "星期一上午課程"


def test_fetch_course_formats_required_course(f3_data, student_with_courses):
    result = timetable.fetch_course(f3_data, student_with_courses)
    course = next(item for item in result if item["id"] == "F3C001")
    assert course["is_required"] == "必修"
    assert course["credits"] == 3


def test_fetch_course_formats_elective_course(f3_data, student_with_courses):
    result = timetable.fetch_course(f3_data, student_with_courses)
    course = next(item for item in result if item["id"] == "F3C002")
    assert course["is_required"] == "選修"


def test_fetch_course_ignores_nonexistent_course_id(f3_data, student_with_courses):
    result = timetable.fetch_course(f3_data, student_with_courses)
    assert "F3C999" not in [item["id"] for item in result]


def test_fetch_course_accepts_student_id_string(f3_data):
    result = timetable.fetch_course(f3_data, "F3TEST001")
    assert len(result) == 7


def test_fetch_course_returns_empty_for_student_without_courses(f3_data, empty_student):
    assert timetable.fetch_course(f3_data, empty_student) == []


def test_fetch_course_returns_empty_for_unknown_student(f3_data):
    assert timetable.fetch_course(f3_data, "NOTFOUND01") == []


# ------------------------------
# 二、活動資料映射 fetch_activity
# ------------------------------

def test_fetch_activity_returns_selected_activity(f3_data, student_with_courses):
    result = timetable.fetch_activity(f3_data, student_with_courses)
    assert len(result) == 1
    assert result[0]["id"] == "F3A001"
    assert result[0]["name"] == "星期六社團活動"


def test_fetch_activity_ignores_nonexistent_activity_id(f3_data, student_with_courses):
    result = timetable.fetch_activity(f3_data, student_with_courses)
    assert "F3A999" not in [item["id"] for item in result]


def test_fetch_activity_returns_empty_for_student_without_activities(f3_data, empty_student):
    assert timetable.fetch_activity(f3_data, empty_student) == []


def test_fetch_activity_accepts_student_id_string(f3_data):
    result = timetable.fetch_activity(f3_data, "F3TEST001")
    assert len(result) == 1


# ------------------------------
# 三、個人二維課表 show_timetable
# ------------------------------

def test_show_timetable_displays_all_seven_weekdays(f3_data, student_with_courses, capsys):
    courses = timetable.fetch_course(f3_data, student_with_courses)
    activities = timetable.fetch_activity(f3_data, student_with_courses)
    timetable.show_timetable(courses, activities, student_with_courses)
    output = capsys.readouterr().out

    for day in ("星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"):
        assert day in output


def test_show_timetable_displays_late_periods(f3_data, student_with_courses, capsys):
    courses = timetable.fetch_course(f3_data, student_with_courses)
    timetable.show_timetable(courses)
    output = capsys.readouterr().out
    assert "第A節" in output
    assert "第B節" in output
    assert "第C節" in output


def test_show_timetable_displays_course_activity_and_statistics(f3_data, student_with_courses, capsys):
    courses = timetable.fetch_course(f3_data, student_with_courses)
    activities = timetable.fetch_activity(f3_data, student_with_courses)
    timetable.show_timetable(courses, activities, student_with_courses)
    output = capsys.readouterr().out

    assert "星期一上午課程" in output
    assert "星期六社團活動" in output
    assert "【已參加活動明細】" in output
    assert "已選課程數：7 門" in output
    assert "已選總學分數：16 學分" in output
    assert "已參加活動數：1 項" in output


def test_show_timetable_handles_no_courses_and_no_activities(capsys):
    timetable.show_timetable([], [])
    output = capsys.readouterr().out
    assert "目前無已選課程" in output
    assert "目前無已參加活動" in output


def test_process_prints_timetable_and_returns_none(f3_data, student_with_courses, capsys):
    result = timetable.process(f3_data, student_with_courses)
    output = capsys.readouterr().out
    assert result is None
    assert "F3TEST001" in output
    assert "星期一上午課程" in output


# ------------------------------
# 四、空堂時段格式與範圍驗證
# ------------------------------

@pytest.mark.parametrize("slot", ["11", "19", "1a", "1b", "1c", "71", "7c"])
def test_valid_slot_input_accepts_valid_slots(slot):
    assert free_slot.valid_slot_input(slot) is True


@pytest.mark.parametrize("slot", ["", "01", "18a", "80", "1d", "a1", "1", "111"])
def test_valid_slot_input_rejects_invalid_slots(slot):
    assert free_slot.valid_slot_input(slot) is False


def test_is_slot_range_valid_accepts_same_start_and_end(all_slots):
    assert free_slot.is_slot_range_valid("11", "11", all_slots) is True


def test_is_slot_range_valid_accepts_forward_range(all_slots):
    assert free_slot.is_slot_range_valid("11", "1c", all_slots) is True


def test_is_slot_range_valid_rejects_reversed_range(all_slots):
    assert free_slot.is_slot_range_valid("1c", "11", all_slots) is False


# ------------------------------
# 五、空堂計算與連續時段輸出
# ------------------------------

def test_ls_courses_to_ls_occupy_collects_course_slots(f3_data, student_with_courses):
    courses = timetable.fetch_course(f3_data, student_with_courses)
    occupied = free_slot.ls_courses_to_ls_occupy(courses)
    assert set(occupied) == {
        "11", "12", "17", "18", "21", "22", "31", "32",
        "41", "51", "52", "71", "7a"
    }


def test_ls_courses_to_ls_occupy_returns_empty_for_no_courses():
    assert free_slot.ls_courses_to_ls_occupy([]) == []


def test_get_free_section_returns_only_unoccupied_slots(all_slots):
    occupied = ["12", "14"]
    result = free_slot.get_free_section(occupied, all_slots, "11", "15")
    assert result == ["11", "13", "15"]


def test_get_free_section_includes_both_range_endpoints(all_slots):
    result = free_slot.get_free_section([], all_slots, "11", "13")
    assert result == ["11", "12", "13"]


def test_get_free_section_handles_fully_occupied_range(all_slots):
    result = free_slot.get_free_section(["11", "12", "13"], all_slots, "11", "13")
    assert result == []


def test_get_free_section_handles_cross_day_range(all_slots):
    result = free_slot.get_free_section([], all_slots, "1c", "21")
    assert result == ["1c", "21"]


def test_print_free_and_range_groups_consecutive_slots(capsys, all_slots):
    free_slot.printFreeAndRange(["11", "12", "13", "15", "16"], all_slots)
    output = capsys.readouterr().out
    assert "11-13" in output
    assert "15 - 16" in output


def test_print_free_and_range_does_not_join_different_days(capsys, all_slots):
    free_slot.printFreeAndRange(["1c", "21", "22"], all_slots)
    output = capsys.readouterr().out
    assert "1c" in output
    assert "21 - 22" in output


def test_print_free_and_range_reports_no_free_slots(capsys, all_slots):
    free_slot.printFreeAndRange([], all_slots)
    output = capsys.readouterr().out
    assert "無可用空閒時段" in output
