import re
# c_: course function
# s_: student function

def roomInData(room: str, ls_db: list):
    return room in ls_db

def ls_timeInList(ls_main: list, ls_compare: list):
    for each in ls_main:
        if each in ls_compare: return True
    return False

def teacherIsBusy(teacher: str, sections: list, ls_db: list):
    for each in ls_db:
        if each["teacher"] == teacher:
            if ls_timeInList(sections, each["class_time"]): return True
    return False

def roomIsBusy(room: str, section: list, ls_db: list):
    for each in ls_db:
        if each["class_room"] == room:
            if ls_timeInList(section, each["class_time"]): return True
    return False

def id_isOccupy(id_: str, ls_db: list):
    for each in ls_db:
        if id_ == each: return True
    else: False

def c_validate_id(data: str, ls_db = None):
    if data == "": return 0
    if len(data) != 6: return 2
    if ls_db is None: ls_db = calldata("c_id")
    else:
        temp = list()
        for each in ls_db: temp.append(each["course_id"])
        ls_db = temp
    if id_isOccupy(data, ls_db): return 1
    else: return None

def c_validate_name(data: str):
    if data == "": return 0
    else: return None

def c_validate_section(data: list):
    if data == []: return 0
    for each in data:
        if not re.match(r"^[1-7][1-9a-c]$", each): return 1
    return None

def c_validate_required(string: str):
    if string == "": return 0
    if string != 'yes' and string != 'no': return 2
    else: return None

def c_validate_int(integer: str):
    if integer == "": return 0
    try:
        int(integer)
    except: return 2
    else: return None

def c_validate_credits(credits: str):
    if credits == "": return 0
    try:
        float(credits)
    except: return 2
    else: 
        credits = float(credits)
        return 2 if (credits * 2 % 1 != 0) else None

def c_validate_teacher(teacher: str, sections: list, ls_db = None):
    if teacher == "": return 0
    if ls_db is None: ls_db = calldata("section", key = teacher)
    else:
        temp = list()
        for each in ls_db: temp.append({"teacher": each["teacher"], "class_time": each["class_time"]})
        ls_db = temp
    if teacherIsBusy(teacher, sections, ls_db): return 3
    else: return None

def c_validate_room(room: str, c_section: list, ls_db = None, ls_classroom = None):
    if room == "": return 0
    if ls_db is None: ls_db = calldata("classroom")
    if not roomInData(room, ls_classroom): return 4
    if roomIsBusy(room, c_section, ls_db): return 6
    else: return None

def s_validate_id(data: str, ls_db = None):
    if data == "": return 0
    if len(data) != 9: return 2
    if ls_db is None: ls_db = calldata("s_id")
    else: 
        temp = list()
        for each in ls_db: temp.append(each["student_id"])
        ls_db = tuple(temp)
    if id_isOccupy(data, ls_db): return 5
    else: return None

def s_valid_name(name: str):
    if name == "": return 0
    else: return None

def s_validate_class(string: str):
    department = ('資工', '資財', '化工', '電子', '車輛', '機械', '電機', '土木', '能源', '分子', '工管', '經管', '建築', '互動', '英文', '電資', '材資', '光電')
    grade = ('一', '二', '三', '四')
    cls = ('', '甲', '乙', '丙', '丁')
    if string == "": return 0
    if len(string) > 4: return 2
    dep_in = string[:2]
    grade_in = string[2]
    cls_in = string[3] if len(string) > 3 else ""
    if dep_in not in department: return 2
    if grade_in not in grade: return 2
    if cls_in not in cls: return 2
    return None

def s_validate_creditsCap(credits: str):
    if credits == "": return 0
    try: int(credits)
    except: return 2
    else: return None

def s_validate_enrolled(courses: list):
    if courses == []: return 0
    for each in courses: 
        if len(each) != 6: return 2
    return None