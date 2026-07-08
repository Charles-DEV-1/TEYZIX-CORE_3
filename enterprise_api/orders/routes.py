from flask import Blueprint, request, jsonify
from decimal import Decimal, InvalidOperation
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from ..extensions import db
from ..models.order import Order
from ..models.user import User
from ..utils.activity import log_activity

orders_bp = Blueprint("orders", __name__)
VALID_ORDER_STATUSES = {'pending', 'processing', 'completed', 'cancelled'}


def _current_user_id():
        identity = get_jwt_identity()
        try:
            return int(identity)
        except (TypeError, ValueError):
            return None


def _parse_total(value):
        try:
            total = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            return None
        if total <= 0:
            return None
        return total


@orders_bp.route("/", methods=["POST"])
@jwt_required()
def create_order():
        """
        Create an order

        ---
        tags:
          - Orders
        parameters:
          - in: body
            name: body
            schema:
              type: object
              properties:
                total:
                  type: number
        responses:
          201:
            description: Order created
        """
        data = request.get_json() or {}
        authenticated_user_id = _current_user_id()
        if authenticated_user_id is None:
            return jsonify(success=False, message='Invalid authenticated user'), 401

        total = _parse_total(data.get('total'))
        if total is None:
            return jsonify(success=False, message='total is required and must be greater than 0'), 400

        requested_user_id = data.get('user_id')
        if requested_user_id is not None:
            try:
                requested_user_id = int(requested_user_id)
            except (TypeError, ValueError):
                return jsonify(success=False, message='user_id must be an integer'), 400
            if requested_user_id != authenticated_user_id:
                return jsonify(success=False, message='Cannot create an order for another user'), 403

        user = db.session.get(User, authenticated_user_id)
        if not user:
            return jsonify(success=False, message='Authenticated user not found'), 404

        o = Order(user_id=user.id, total=total)
        db.session.add(o)
        db.session.commit()
        log_activity(o.user_id, 'order_created', {'order_id': o.id})
        return jsonify(id=o.id), 201


@orders_bp.route("/", methods=["GET"])
@jwt_required()
def list_orders():
        """
        List orders

        ---
        tags:
            - Orders
        responses:
            200:
                description: Orders list
        """
        current_user_id = _current_user_id()
        claims = get_jwt()
        query = Order.query
        if claims.get('role') != 'admin':
            query = query.filter_by(user_id=current_user_id)
        orders = query.all()
        data = [{"id": o.id, "user_id": o.user_id, "total": float(o.total), "status": o.status} for o in orders]
        return jsonify(data), 200


@orders_bp.route("/<int:order_id>", methods=["GET"])
@jwt_required()
def get_order(order_id):
        """
        Get order by ID
        ---
        tags:
          - Orders
        parameters:
          - name: order_id
            in: path
            type: integer
            required: true
        responses:
          200:
            description: Order
        """
        o = Order.query.get_or_404(order_id)
        current_user_id = _current_user_id()
        claims = get_jwt()
        if claims.get('role') != 'admin' and o.user_id != current_user_id:
            return jsonify(success=False, message='Forbidden'), 403
        return jsonify({"id": o.id, "user_id": o.user_id, "total": float(o.total), "status": o.status}), 200


@orders_bp.route("/<int:order_id>", methods=["PUT"])
@jwt_required()
def update_order(order_id):
        """
        Update an order
        ---
        tags:
          - Orders
        parameters:
          - name: order_id
            in: path
            type: integer
            required: true
          - in: body
            name: body
            schema:
              type: object
        responses:
          200:
            description: Updated
        """
        o = Order.query.get_or_404(order_id)
        current_user_id = _current_user_id()
        claims = get_jwt()
        if claims.get('role') != 'admin' and o.user_id != current_user_id:
            return jsonify(success=False, message='Forbidden'), 403
        data = request.get_json() or {}
        status = data.get('status', o.status)
        if status not in VALID_ORDER_STATUSES:
            return jsonify(success=False, message='Invalid order status'), 400
        o.status = status
        db.session.commit()
        log_activity(o.user_id, 'order_updated', {'order_id': o.id})
        return jsonify(message='Updated'), 200


@orders_bp.route("/<int:order_id>", methods=["DELETE"])
@jwt_required()
def delete_order(order_id):
        """
        Delete an order
        ---
        tags:
          - Orders
        parameters:
          - name: order_id
            in: path
            type: integer
            required: true
        responses:
          200:
            description: Deleted
        """
        o = Order.query.get_or_404(order_id)
        current_user_id = _current_user_id()
        claims = get_jwt()
        if claims.get('role') != 'admin' and o.user_id != current_user_id:
            return jsonify(success=False, message='Forbidden'), 403
        db.session.delete(o)
        db.session.commit()
        log_activity(o.user_id, 'order_deleted', {'order_id': o.id})
        return jsonify(message='Deleted'), 200
