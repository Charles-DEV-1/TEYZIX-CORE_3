from enum import Enum
from ..extensions import db
from .base import TimestampMixin


class Role(Enum):
    ADMIN = "admin"
    USER = "user"


class User(db.Model, TimestampMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(120))
    verified = db.Column(db.Boolean, default=False)
    role = db.Column(db.String(20), default=Role.USER.value)
    active = db.Column(db.Boolean, default=True)

    orders = db.relationship("Order", backref="user", lazy=True)

    def is_admin(self):
        return self.role == Role.ADMIN.value
    
    def is_active(self):
        return self.active
