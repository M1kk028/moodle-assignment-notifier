# Gmail経由で通知メールを送信するモジュール。
# GmailのSMTPサーバーを使い、標準ライブラリのsmtplibだけで送信する。

import smtplib
from email.message import EmailMessage

import config

# GmailのSMTPサーバー情報（Gmail利用時は固定値でよい）
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def send_email(subject: str, body: str) -> None:
    """
    指定した件名・本文でメールを送信する。
    送信元・送信先・パスワードはconfig.py（=.env）から取得する。
    """
    # EmailMessageは新しいメールAPIで、件名や本文に日本語を使っても
    # 自動的に適切な形式（UTF-8）にエンコードしてくれる
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = config.GMAIL_ADDRESS
    message["To"] = config.NOTIFY_TO_ADDRESS
    message.set_content(body)

    # GmailのSMTPサーバーに接続し、TLSで暗号化した上でログインして送信する
    # local_hostnameを明示的に指定しているのは、PCのホスト名に日本語などの
    # 非ASCII文字が含まれていると通信エラーになるのを防ぐため
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, local_hostname="localhost") as server:
        server.starttls()
        server.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        server.send_message(message)
