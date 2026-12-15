# このプロジェクトのメイン処理。
# ①Moodleから課題一覧を取得
# ②前回チェック時のデータと比較して「新規追加された課題」を見つける
# ③締切日が「明日」の課題を見つける
# ④該当する課題があればGmailで通知する
# ⑤今回取得したデータを次回比較用に保存する
# という流れを実行する。

from datetime import date, timedelta

import config
import notifier
import storage
from moodle_calendar import Assignment, fetch_assignments


def find_new_assignments(
    current: list[Assignment], previous: list[Assignment]
) -> list[Assignment]:
    """前回のデータになかった課題（=新しく追加された課題）を抽出する"""
    previous_uids = {assignment.uid for assignment in previous}
    return [a for a in current if a.uid not in previous_uids]


def find_due_tomorrow(assignments: list[Assignment]) -> list[Assignment]:
    """締切日が「明日」の課題を抽出する"""
    tomorrow = date.today() + timedelta(days=1)
    return [a for a in assignments if a.due_date == tomorrow]


def build_email_body(
    new_assignments: list[Assignment], due_tomorrow: list[Assignment]
) -> str:
    """通知メールの本文を組み立てる"""
    lines = []

    if new_assignments:
        lines.append("【新しく追加された課題】")
        for a in new_assignments:
            lines.append(f"・{a.name}（締切: {a.due_date}）")
        lines.append("")

    if due_tomorrow:
        lines.append("【締切が明日の課題】")
        for a in due_tomorrow:
            lines.append(f"・{a.name}（締切: {a.due_date}）")
        lines.append("")

    return "\n".join(lines)


def main():
    # ① Moodleから最新の課題一覧を取得する
    print("Moodleから課題一覧を取得しています...")
    current_assignments = fetch_assignments(config.MOODLE_ICAL_URL)
    print(f"{len(current_assignments)} 件の課題を取得しました。")

    # 前回チェック時のデータを読み込む
    previous_assignments = storage.load_previous_assignments()

    # ② 新しく追加された課題を調べる
    new_assignments = find_new_assignments(current_assignments, previous_assignments)

    # ③ 締切が明日の課題を調べる
    due_tomorrow = find_due_tomorrow(current_assignments)

    # ④ 通知すべき内容があればメールを送信する
    if new_assignments or due_tomorrow:
        subject = "【Moodle通知】課題のお知らせ"
        body = build_email_body(new_assignments, due_tomorrow)
        print("通知メールを送信しています...")
        notifier.send_email(subject, body)
        print("メールを送信しました。")
    else:
        print("通知すべき課題はありませんでした。")

    # ⑤ 今回取得したデータを次回比較用に保存する
    storage.save_assignments(current_assignments)


if __name__ == "__main__":
    main()
