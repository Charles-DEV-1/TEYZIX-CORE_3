from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models.notification import Notification
from ..models.user import User
from ..notifications.service import send_email_async
from flask_jwt_extended import jwt_required

notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.route("/", methods=["POST"])
@jwt_required()
def create_notification():
    """
    Create and send a notification

    ---
    tags:
      - Notifications
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            user_id:
              type: integer
            recipient:
              type: string
            subject:
              type: string
            body:
              type: string
    responses:
      201:
        description: Notification created
    """
    data = request.get_json() or {}
    recipient = data.get('recipient')
    user_id = data.get('user_id')
    if user_id and not recipient:
        user = User.query.get(user_id)
        recipient = user.email if user else None
    if not recipient:
        return jsonify(success=False, message='Recipient email is required'), 400
    n = Notification(user_id=user_id, recipient=recipient, subject=data.get('subject'), body=data.get('body'))
    db.session.add(n)
    db.session.commit()
    send_email_async(subject=n.subject, recipients=[n.recipient], body=n.body)
    n.sent = True
    db.session.commit()
    return jsonify(id=n.id), 201


@notifications_bp.route("/", methods=["GET"])
@jwt_required()
def list_notifications():
    """
    List notifications

    ---
    tags:
      - Notifications
    security:
      - Bearer: []
    responses:
      200:
        description: Notifications list
    """
    items = Notification.query.all()
    data = [{"id": i.id, "recipient": i.recipient, "subject": i.subject, "sent": i.sent} for i in items]
    return jsonify(data), 200
