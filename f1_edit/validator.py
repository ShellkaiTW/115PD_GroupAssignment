def credit_input(placeholder: str, allow_null_string:bool = True):
    credits = input(placeholder)
    while True:
        if credits == "" and allow_null_string:
            return credits
            
        try:
            val = float(credits)
            
            if val < 0:
                print("學分數不得為負！")
                credits = input(placeholder)
                
            elif val * 2 != int(val * 2):
                print("學分數只能為大於0之0.5的倍數！")
                credits = input(placeholder)
                
            else:
                return val

        except ValueError:
            print("格式錯誤！學分數只能為數字，且為大於0之0.5的倍數！")
            credits = input(placeholder)
            
        except Exception as e:
            print(f"發生錯誤：\n{e}\n請聯絡管理員")
            credits = input(placeholder)

def course_input():
    """
    檢查輸入的課程是否存在於資料庫中
    """
    ...