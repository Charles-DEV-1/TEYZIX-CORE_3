from ..extensions import db
from ..models.activity import ActivityLog


def log_activity(user_id: int | None, action: str, payload: dict | None = None):
    try:
        a = ActivityLog(user_id=user_id, action=action, payload=payload)
        db.session.add(a)
        db.session.commit()
    except Exception:
        # do not raise in logging
        pass
