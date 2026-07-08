from flask import Blueprint, request, jsonify, current_app
from ..extensions import db, bcrypt
from ..models.user import User
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from ..utils.cache import TokenBlocklist
from ..notifications.service import send_email
from ..utils.activity import log_activity
from datetime import timedelta

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user

    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            email:
              type: string
            password:
              type: string
    responses:
      201:
        description: Registered
    """
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify(success=False, message="Email and password required"), 400
    if User.query.filter_by(email=email).first():
        return jsonify(success=False, message="Email already registered"), 400
    pw_hash = bcrypt.generate_password_hash(password).decode()
    user = User(email=email, password=pw_hash)
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id), expires_delta=False)
    send_email(subject="Verify Email", recipients=[user.email], body=f"Verify token: {token}")
    log_activity(user.id, 'register', {'email': user.email})
    return jsonify(success=True, message="Registered. Verify your email."), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Login and receive JWT tokens

    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            email:
              type: string
            password:
              type: string
    responses:
      200:
        description: Tokens
    """
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")
    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify(success=False, message="Invalid credentials"), 401
    if not user.verified:
        return jsonify(success=False, message="Email not verified"), 403
    if not user.active:
        return jsonify(success=False, message="Account suspended"), 403
    access = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    refresh = create_refresh_token(identity=str(user.id), additional_claims={"role": user.role})
    log_activity(user.id, 'login', {})
    return jsonify(success=True, data={"access_token": access, "refresh_token": refresh}), 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    access = create_access_token(identity=identity)
    return jsonify(success=True, data={"access_token": access}), 200


@auth_bp.route('/status', methods=['GET'])
@jwt_required()
def status():
    """
    Get current authenticated user status

    ---
    tags:
      - Auth
    security:
      - Bearer: []
    responses:
      200:
        description: Current user
    """
    identity = get_jwt_identity()
    return jsonify(user=identity), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    TokenBlocklist.add(jti)
    identity = get_jwt_identity()
    user_id = identity.get('id') if identity else None
    log_activity(user_id, 'logout', {})
    return jsonify(success=True, message="Logged out"), 200


@auth_bp.route("/verify", methods=["POST"])
def verify():
    """
    Verify email using token

    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            token:
              type: string
    responses:
      200:
        description: Verified
    """
    data = request.get_json() or {}
    token = data.get("token")
    if not token:
        return jsonify(success=False, message="Token required"), 400
    try:
        identity = decode_token(token)
    except Exception:
        return jsonify(success=False, message="Invalid token"), 400
    user_id = identity.get("sub")
    user = User.query.get(user_id)
    if not user:
        return jsonify(success=False, message="Invalid token"), 400
    user.verified = True
    db.session.commit()
    log_activity(user.id, 'verify_email', {})
    return jsonify(success=True, message="Verified"), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email')
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify(success=True, message='If that account exists, an email was sent'), 200
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=1))
    send_email(subject='Password Reset', recipients=[email], body=f'Reset token: {token}')
    log_activity(user.id, 'forgot_password', {})
    return jsonify(success=True, message='If that account exists, an email was sent'), 200


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json() or {}
    token = data.get('token')
    new_password = data.get('password')
    if not token or not new_password:
        return jsonify(success=False, message='Token and new password required'), 400
    try:
        identity = decode_token(token)
    except Exception:
        return jsonify(success=False, message='Invalid token'), 400
    user_id = identity.get('sub')
    user = User.query.get(user_id)
    if not user:
        return jsonify(success=False, message='Invalid token'), 400
    user.password = bcrypt.generate_password_hash(new_password).decode()
    db.session.commit()
    log_activity(user.id, 'reset_password', {})
    return jsonify(success=True, message='Password reset'), 200
