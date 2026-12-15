# MoodleのカレンダーエクスポートURL（iCal形式）から課題一覧を取得するモジュール。

from datetime import date, datetime

import requests
from icalendar import Calendar


class Assignment:
    """
    ひとつの課題（カレンダーのイベント）を表すクラス。
    - uid: イベントを一意に識別するID（iCalの規格で必ず付与されている）
    - name: 課題名
    - due_date: 締切日
    """

    def __init__(self, uid: str, name: str, due_date: date):
        self.uid = uid
        self.name = name
        self.due_date = due_date

    def to_dict(self) -> dict:
        """保存用にdict形式に変換する（JSONに保存するため）"""
        return {
            "uid": self.uid,
            "name": self.name,
            "due_date": self.due_date.isoformat(),
        }

    @staticmethod
    def from_dict(data: dict) -> "Assignment":
        """保存されたdictからAssignmentを復元する"""
        return Assignment(
            uid=data["uid"],
            name=data["name"],
            due_date=date.fromisoformat(data["due_date"]),
        )


def _to_date(value) -> date:
    """
    iCalの日時データ（date型 or datetime型）をdate型に統一する。
    Moodleのイベントは締切の「日時」が入っているため、日付部分だけを取り出す。
    """
    if isinstance(value, datetime):
        return value.date()
    return value


def fetch_assignments(ical_url: str) -> list[Assignment]:
    """
    MoodleのカレンダーエクスポートURLからiCalデータを取得し、
    課題（イベント）の一覧をAssignmentのリストとして返す。
    """
    response = requests.get(ical_url, timeout=30)
    response.raise_for_status()

    calendar = Calendar.from_ical(response.content)

    assignments = []
    for component in calendar.walk():
        # iCalの中で「イベント（予定）」を表す部分だけを対象にする
        if component.name != "VEVENT":
            continue

        uid = str(component.get("UID"))
        name = str(component.get("SUMMARY"))
        dtstart = component.get("DTSTART")

        if dtstart is None:
            continue

        due_date = _to_date(dtstart.dt)
        assignments.append(Assignment(uid=uid, name=name, due_date=due_date))

    return assignments
