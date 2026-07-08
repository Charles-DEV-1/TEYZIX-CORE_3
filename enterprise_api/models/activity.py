from ..extensions import db
from .base import TimestampMixin


class ActivityLog(db.Model, TimestampMixin):
    __tablename__ = "activity_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    payload = db.Column(db.JSON, nullable=True)
