# 前回チェック時に取得した課題一覧をJSONファイルに保存・読み込みするモジュール。
# これにより、次回実行時に「前回と比べて新しく追加された課題」を判定できる。

import json
from pathlib import Path

from moodle_calendar import Assignment

# 保存先ファイルのパス（dataフォルダの中に保存する）
DATA_DIR = Path(__file__).parent / "data"
LAST_CHECK_FILE = DATA_DIR / "last_check.json"


def load_previous_assignments() -> list[Assignment]:
    """
    前回チェック時に保存した課題一覧を読み込む。
    ファイルがまだ存在しない場合（初回実行時）は空リストを返す。
    """
    if not LAST_CHECK_FILE.exists():
        return []

    with open(LAST_CHECK_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    return [Assignment.from_dict(item) for item in raw_data]


def save_assignments(assignments: list[Assignment]) -> None:
    """今回取得した課題一覧を、次回実行時のためにJSONファイルへ保存する"""
    DATA_DIR.mkdir(exist_ok=True)

    raw_data = [assignment.to_dict() for assignment in assignments]
    with open(LAST_CHECK_FILE, "w", encoding="utf-8") as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
