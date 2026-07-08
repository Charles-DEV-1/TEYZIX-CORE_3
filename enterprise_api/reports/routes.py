from flask import Blueprint, jsonify
from ..models.user import User
from ..models.product import Product
from ..models.order import Order
from ..models.notification import Notification
from flask_jwt_extended import get_jwt, jwt_required

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/summary", methods=["GET"])
@jwt_required(optional=True)
def summary():
  # allow admin-only reports in production via config flag
  from flask import current_app
  if current_app.config.get('REQUIRE_ADMIN_FOR_REPORTS'):
    role = get_jwt().get('role')
    if role != 'admin':
      return jsonify(success=False, message='Forbidden'), 403

  """
  Reports summary

  ---
  tags:
    - Reports
  security:
    - Bearer: []
  responses:
    200:
      description: Summary report
  """
  return jsonify({
      "total_users": User.query.count(),
      "total_products": Product.query.count(),
      "total_orders": Order.query.count(),
      "total_notifications": Notification.query.count(),
  }), 200
