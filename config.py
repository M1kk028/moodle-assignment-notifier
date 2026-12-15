# .envファイルから設定値（秘密情報）を読み込むためのモジュール。
# 他のファイルはこのモジュール経由で設定値を取得することで、
# コード中に直接パスワードやURLを書かずに済むようにしている。

import os

from dotenv import load_dotenv

# .envファイルの中身を環境変数として読み込む
load_dotenv()


def _get_required_env(key: str) -> str:
    """
    環境変数を取得する。値が設定されていない場合はエラーにする。
    （設定漏れに気づかず実行してしまうことを防ぐため）
    """
    value = os.environ.get(key)
    if not value:
        raise RuntimeError(
            f"環境変数 {key} が設定されていません。.env ファイルを確認してください。"
        )
    return value


# MoodleのカレンダーエクスポートURL（iCal形式）
MOODLE_ICAL_URL = _get_required_env("MOODLE_ICAL_URL")

# 通知メールの送信元Gmailアドレス
GMAIL_ADDRESS = _get_required_env("GMAIL_ADDRESS")

# Gmailのアプリパスワード
GMAIL_APP_PASSWORD = _get_required_env("GMAIL_APP_PASSWORD")

# 通知メールの送信先アドレス
NOTIFY_TO_ADDRESS = _get_required_env("NOTIFY_TO_ADDRESS")
