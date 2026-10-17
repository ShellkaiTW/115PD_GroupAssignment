# c_: course function
# s_: student function

def c_validate_id(data: str, db = []):
    if data == "": return 0
    elif id_isOccupy(data, db): return 1
    else: return None

