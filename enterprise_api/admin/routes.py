from flask import Blueprint, jsonify
from ..models.user import User
from ..models.activity import ActivityLog
from ..models.product import Product
from ..models.order import Order
from ..models.notification import Notification
from ..extensions import db
from flask_jwt_extended import jwt_required
from ..gateway.middleware import require_roles

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
@require_roles('admin')
def stats():
    """
    Admin system statistics

    ---
    tags:
      - Admin
    responses:
      200:
        description: Statistics
    """
    total_requests = ActivityLog.query.filter(ActivityLog.action.like('% %')).count()
    recent_errors = ActivityLog.query.filter(ActivityLog.payload['status_code'].as_integer() >= 400).count()
    return jsonify({
        "total_users": User.query.count(),
        "active_users": User.query.filter_by(active=True).count(),
        "suspended_users": User.query.filter_by(active=False).count(),
        "total_products": Product.query.count(),
        "total_orders": Order.query.count(),
        "total_notifications": Notification.query.count(),
        "api_usage": {
            "total_requests": total_requests,
            "failed_requests": recent_errors,
        }
    }), 200


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@require_roles('admin')
def list_users():
    users = User.query.all()
    data = [{"id": u.id, "email": u.email, "verified": u.verified, "active": u.active, "role": u.role} for u in users]
    return jsonify(data), 200


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
@require_roles('admin')
def get_user(user_id):
    u = User.query.get_or_404(user_id)
    return jsonify({"id": u.id, "email": u.email, "verified": u.verified, "active": u.active, "role": u.role}), 200


@admin_bp.route('/users/<int:user_id>/suspend', methods=['POST'])
@jwt_required()
@require_roles('admin')
def suspend_user(user_id):
    u = User.query.get_or_404(user_id)
    u.active = False
    db.session.commit()
    return jsonify(message='Suspended'), 200


@admin_bp.route('/users/<int:user_id>/activate', methods=['POST'])
@jwt_required()
@require_roles('admin')
def activate_user(user_id):
    u = User.query.get_or_404(user_id)
    u.active = True
    db.session.commit()
    return jsonify(message='Activated'), 200


@admin_bp.route('/audit', methods=['GET'])
@jwt_required()
@require_roles('admin')
def audit_logs():
    """
    List recent admin audit logs

    ---
    tags:
      - Admin
    security:
      - Bearer: []
    responses:
      200:
        description: Audit log list
    """
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(100).all()
    data = [{
        'id': l.id,
        'user_id': l.user_id,
        'action': l.action,
        'payload': l.payload,
        'created_at': l.created_at.isoformat() if l.created_at else None
    } for l in logs]
    return jsonify(data), 200
