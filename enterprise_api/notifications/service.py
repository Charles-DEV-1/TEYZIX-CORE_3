from flask_mail import Message
from flask import current_app
from ..extensions import mail
from ..background.tasks import run_in_background


def send_email(subject: str, recipients: list, body: str):
    try:
        msg = Message(subject=subject, recipients=recipients, body=body)
        mail.send(msg)
        return True
    except Exception:
        try:
            current_app.logger.exception("Failed to send email")
        except Exception:
            # if current_app unavailable, silently ignore in background
            pass
        return False


def send_email_async(subject: str, recipients: list, body: str):
    # ensure the background thread has an app context
    try:
        app = current_app._get_current_object()
    except Exception:
        app = None

    def _wrapped():
        if app:
            with app.app_context():
                send_email(subject, recipients, body)
        else:
            send_email(subject, recipients, body)

    run_in_background(_wrapped)
