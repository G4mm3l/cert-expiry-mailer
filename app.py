import json
import os
import socket
import ssl
import smtplib
import sys
import time
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path


STATE_FILE = Path(os.getenv("STATE_FILE", "/data/state.json"))


def env(name: str, default: str | None = None, required: bool = False) -> str:
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value or ""


DOMAIN = env("DOMAIN", required=True)
PORT = int(env("PORT", "443"))
CHECK_INTERVAL_HOURS = int(env("CHECK_INTERVAL_HOURS", "24"))
REMINDER_DAYS_BEFORE = int(env("REMINDER_DAYS_BEFORE", "7"))

SMTP_HOST = env("SMTP_HOST", required=True)
SMTP_PORT = int(env("SMTP_PORT", "587"))
SMTP_USER = env("SMTP_USER", required=True)
SMTP_PASSWORD = env("SMTP_PASSWORD", required=True)
SMTP_USE_TLS = env("SMTP_USE_TLS", "true").lower() == "true"

MAIL_FROM = env("MAIL_FROM", SMTP_USER)
MAIL_TO = env("MAIL_TO", required=True)
MAIL_REPLY_TO = env("MAIL_REPLY_TO")
MAIL_SUBJECT_PREFIX = env("MAIL_SUBJECT_PREFIX", "[Certificate]")


def load_state() -> dict:
    if not STATE_FILE.exists():
        return {}

    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def get_certificate_expiry(domain: str, port: int) -> datetime:
    context = ssl.create_default_context()

    with socket.create_connection((domain, port), timeout=10) as sock:
        with context.wrap_socket(sock, server_hostname=domain) as ssock:
            cert = ssock.getpeercert()

    not_after = cert["notAfter"]
    expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
    return expiry.replace(tzinfo=timezone.utc)


def send_email_message(subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"] = MAIL_FROM
    msg["To"] = MAIL_TO
    if MAIL_REPLY_TO:
        msg["Reply-To"] = MAIL_REPLY_TO
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        print(f"Connecting to SMTP server {SMTP_HOST}:{SMTP_PORT}.", flush=True)

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
            if SMTP_USE_TLS:
                print("Starting SMTP TLS session.", flush=True)
                server.starttls()

            print(f"Logging in to SMTP server as {SMTP_USER}.", flush=True)
            server.login(SMTP_USER, SMTP_PASSWORD)

            print(f"Sending mail to {MAIL_TO}.", flush=True)
            server.send_message(msg)

    except smtplib.SMTPException as exc:
        print(f"SMTP ERROR: {exc}", flush=True)
        raise
    except OSError as exc:
        print(f"SMTP CONNECTION ERROR: {exc}", flush=True)
        raise


def send_mail(expiry: datetime, days_left: int) -> None:
    subject = f"{MAIL_SUBJECT_PREFIX} Certificate for {DOMAIN} expires soon"

    body = f"""Hello,

the TLS/SSL certificate for this domain expires soon:

Domain: {DOMAIN}
Port: {PORT}
Expiry date UTC: {expiry.strftime("%Y-%m-%d %H:%M:%S")}
Days until expiry: {days_left}

Please renew the certificate in time.

Cert Expiry Mailer
"""

    send_email_message(subject, body)


def send_test_mail() -> None:
    now = datetime.now(timezone.utc)
    subject = f"{MAIL_SUBJECT_PREFIX} SMTP test"

    body = f"""Hello,

this is a test email from Cert Expiry Mailer.

If you received this message, the SMTP settings are working.

Domain configuration: {DOMAIN}:{PORT}
Sent at UTC: {now.strftime("%Y-%m-%d %H:%M:%S")}

Cert Expiry Mailer
"""

    send_email_message(subject, body)
    print("SMTP test mail sent.", flush=True)


def should_send_reminder(expiry: datetime, days_left: int, state: dict) -> bool:
    if days_left < 0:
        return False

    if days_left > REMINDER_DAYS_BEFORE:
        return False

    certificate_key = f"{DOMAIN}:{PORT}:{expiry.isoformat()}"

    if state.get("last_notified_certificate") == certificate_key:
        return False

    return True


def check_once() -> None:
    now = datetime.now(timezone.utc)
    expiry = get_certificate_expiry(DOMAIN, PORT)
    days_left = (expiry.date() - now.date()).days

    print(
        f"[{now.isoformat()}] {DOMAIN}:{PORT} expires at "
        f"{expiry.isoformat()} UTC, days left: {days_left}",
        flush=True,
    )

    state = load_state()

    if should_send_reminder(expiry, days_left, state):
        send_mail(expiry, days_left)

        state["last_notified_certificate"] = f"{DOMAIN}:{PORT}:{expiry.isoformat()}"
        state["last_notified_at"] = now.isoformat()
        save_state(state)

        print("Reminder mail sent.", flush=True)
    else:
        print("No reminder needed.", flush=True)


def main() -> None:
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()

        if command == "mailertest":
            send_test_mail()
            return

        raise RuntimeError(f"Unknown command: {sys.argv[1]}")

    while True:
        try:
            check_once()
        except Exception as exc:
            print(f"ERROR: {exc}", flush=True)

        time.sleep(CHECK_INTERVAL_HOURS * 60 * 60)


if __name__ == "__main__":
    main()
