from flask import Blueprint, request, g, jsonify, current_app
import time
from ..extensions import db
from ..models.activity import ActivityLog
from functools import wraps
from ..utils.cache import Cache
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
import os

gateway_bp = Blueprint("gateway", __name__)

# simple in-memory fallback rate limiter
_local_rate = {}


@gateway_bp.before_app_request
def start_timer_and_rate_limit():
    g.start = time.time()
    # rate limiting per IP
    try:
        rate_limit = int(os.getenv('RATE_LIMIT', '100'))
        ip = request.remote_addr or 'anon'
        key = f"rate:{ip}"
        r = Cache.get_client()
        if r:
            val = r.incr(key)
            if val == 1:
                r.expire(key, 60)
        else:
            _local_rate[key] = _local_rate.get(key, 0) + 1
            val = _local_rate[key]
        if val > rate_limit:
            return jsonify(success=False, message='Too Many Requests'), 429
    except Exception:
        current_app.logger.exception('Rate limit check failed')

    # attach JWT identity to g.user if present
    try:
        verify_jwt_in_request(optional=True)
        identity = get_jwt_identity()
        # If identity is a scalar, attempt to load user dict
        if isinstance(identity, (str, int)):
            from ..models.user import User
            u = User.query.get(identity)
            if u:
                g.user = {"id": u.id, "email": u.email, "role": u.role, "active": u.active}
            else:
                g.user = None
        else:
            g.user = identity
    except Exception:
        g.user = None


@gateway_bp.after_app_request
def log_request(response):
    now = time.time()
    duration = round(now - g.get('start', now), 4)
    entry = ActivityLog(action=f"{request.method} {request.path}", payload={"status_code": response.status_code, "duration": duration})
    try:
        if response.status_code >= 500:
            db.session.rollback()
        db.session.add(entry)
        db.session.commit()
    except Exception:
        current_app.logger.exception("Failed to write activity")
    # central response formatting for successful responses
    try:
        if request.path.startswith(('/apispec_', '/apidocs', '/flasgger_static')):
            return response
        if 200 <= response.status_code < 400 and response.is_json:
            data = response.get_json(silent=True)
            if isinstance(data, dict) and data.get('success') is not None:
                return response
            wrapped = jsonify(success=True, data=data if data else None)
            wrapped.status_code = response.status_code
            for key, value in response.headers:
                if key.lower() not in {'content-length', 'content-type', 'transfer-encoding'}:
                    wrapped.headers.add(key, value)
            return wrapped
    except Exception:
        pass
    return response


def require_roles(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            identity = getattr(g, 'user', None)
            if not identity or identity.get('role') not in roles:
                return jsonify(success=False, message='Forbidden'), 403
            return f(*args, **kwargs)

        return wrapper

    return decorator
