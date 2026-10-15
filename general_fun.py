'''
此 Python file 為存放通用 function 的地方，可自行新增通用 function 或導入來呼叫
'''

import json
import subprocess
import os
from pathlib import Path
from typing import Any, Union

PathLike = Union[str, Path] # 定義路徑型別別名


def save_json(file_path: PathLike, data: Any, indent: int = 2) -> None:
    """
    將資料序列化並儲存為 JSON 檔案。
    若目標資料夾不存在，會自動創建相應目錄。
    參數 file_path: JSON 檔案路徑。
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)


def load_json(file_path: PathLike, default: Any = None) -> Any:
    """
    讀取 JSON 檔案並轉換為 Python 物件。
    參數 file_path: JSON 檔案路徑。
    參數 default: 若指定此參數，在檔案不存在時會回傳 default 值而非報錯。
    """
    path = Path(file_path)

    if not path.exists():
        if default is not None:
            return default
        raise FileNotFoundError(f"找不到指定的 JSON 檔案：{path.resolve()}")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def course_conflict(schedule: list) -> Any:
    """
    注意：list 格式為暫定使用，之後可能會更改成使用 dict 格式。

    課程衝堂檢查功能。
    參數 schedule：課表。
    課表格式：[課程號碼, [時間1, 時間2, 時間3, ...]]。
    內部參數：id, time = 課程號碼, 課程時間陣列。
    內部參數 conflict：比對後是否衝堂。
    """

    for i in range(len(schedule)):
        for j in range(i+1, len(schedule)):
            id1, time1 = schedule[i]
            id2, time2 = schedule[j]

            for t1 in time1:
                for t2 in time2:
                    if t1 == t2:
                        return f"{id1} 與 {id2} 在 {t1} 時有衝堂！"
                    
    return "課程無衝堂"

def clear_screen():
    """
    用於清除終端機顯示的內容。
    在 Windows、Linux 及 macOS 上皆可使用。
    """
    subprocess.run(['cls' if os.name == 'nt' else 'clear'], shell=True)