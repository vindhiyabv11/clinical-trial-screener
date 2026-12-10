import base64
import datetime as dt
import hashlib
import json
from email.message import EmailMessage
import markdown

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from langsmith import traceable

import config

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
CRED_FILE = config.SECRETS_DIR / "credentials.json"
TOKEN_FILE = config.SECRETS_DIR / "token.json"
LOG_FILE = config.STORAGE_DIR / "audit_log.jsonl"
STATUS_FILE = config.STORAGE_DIR / "delivery_status.json"


def log_event(event: str, **data) -> None:
    LOG_FILE.parent.mkdir(exist_ok=True)
    row = {"time": dt.datetime.now().isoformat(timespec="seconds"), "event": event, **data}
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def content_hash(recipient: str, subject: str, body: str) -> str:
    return hashlib.sha256("\n".join([recipient, subject, body]).encode("utf-8")).hexdigest()


def _statuses() -> dict:
    return json.loads(STATUS_FILE.read_text(encoding="utf-8")) if STATUS_FILE.exists() else {}


def _set_status(h: str, status: str, **extra) -> None:
    data = _statuses()
    data[h] = {"status": status, "time": dt.datetime.now().isoformat(timespec="seconds"), **extra}
    STATUS_FILE.parent.mkdir(exist_ok=True)
    STATUS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _credentials() -> Credentials:
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES) if TOKEN_FILE.exists() else None
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(str(CRED_FILE), SCOPES)
        creds = flow.run_local_server(port=0)  # opens a browser the first time only
    TOKEN_FILE.parent.mkdir(exist_ok=True)
    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return creds


@traceable(name="gmail_send", run_type="tool")
def _to_html(body: str) -> str:
    html = markdown.markdown(body, extensions=["tables"])
    html = html.replace("<table>", '<table border="1" cellpadding="6" cellspacing="0" '
                                   'style="border-collapse:collapse;font-size:13px">')
    return f'<div style="font-family:Arial,sans-serif;font-size:14px">{html}</div>'

def send_email(recipient: str, subject: str, body: str, h: str) -> dict:
    """Sends at most once per content hash. An uncertain result is NEVER re-sent automatically."""
    prev = _statuses().get(h)
    if prev and prev["status"] in ("SENT", "ATTEMPTING", "UNCERTAIN"):
        log_event("duplicate_blocked", hash=h, previous=prev["status"])
        return {"status": "BLOCKED_DUPLICATE", "detail": f"This exact email is already {prev['status']}; not re-sent."}

    try:
        service = build("gmail", "v1", credentials=_credentials())
    except Exception as exc:  # noqa: BLE001  missing/expired credentials etc. -> nothing was sent
        _set_status(h, "FAILED", reason=type(exc).__name__)
        log_event("delivery_failed", hash=h, reason=f"credentials/setup: {type(exc).__name__}")
        return {"status": "FAILED", "detail": f"Gmail credentials/setup problem ({type(exc).__name__}). Nothing was sent."}

    msg = EmailMessage()
    msg["To"], msg["Subject"] = recipient, subject
    msg.set_content(body)
    msg.add_alternative(_to_html(body), subtype="html")
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()

    _set_status(h, "ATTEMPTING")
    try:
        res = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    except HttpError as exc:
        if exc.resp.status < 500:  # 4xx: Gmail rejected it, so nothing was sent
            _set_status(h, "FAILED", http=exc.resp.status)
            log_event("delivery_failed", hash=h, http=exc.resp.status)
            return {"status": "FAILED", "detail": f"Gmail rejected the request (HTTP {exc.resp.status}). Nothing was sent."}
        _set_status(h, "UNCERTAIN", http=exc.resp.status)
        log_event("delivery_uncertain", hash=h, http=exc.resp.status)
        return {"status": "UNCERTAIN", "detail": "Gmail server error. Check your Sent folder before trying again."}
    except Exception as exc:  # noqa: BLE001  timeout etc.: we cannot know whether it was sent
        _set_status(h, "UNCERTAIN", reason=type(exc).__name__)
        log_event("delivery_uncertain", hash=h, reason=type(exc).__name__)
        return {"status": "UNCERTAIN", "detail": "Result unknown. Check your Sent folder; not re-sent automatically."}

    _set_status(h, "SENT", message_id=res.get("id"))
    log_event("delivered", hash=h, recipient=recipient, message_id=res.get("id"))
    return {"status": "SENT", "detail": f"Delivered (Gmail message id {res.get('id')})."}

    