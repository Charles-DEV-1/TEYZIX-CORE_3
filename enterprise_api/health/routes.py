from flask import Blueprint, jsonify
from sqlalchemy import text
import platform
import time
from ..extensions import db
from ..utils.cache import Cache

health_bp = Blueprint('health', __name__)
START_TIME = time.time()


@health_bp.route('/', methods=['GET'])
def health():
    """
    Health check endpoint

    ---
    tags:
      - Health
    responses:
      200:
        description: OK
    """
    db_ok = True
    cache_ok = True
    try:
        db.session.execute(text('SELECT 1'))
    except Exception:
        db_ok = False
    try:
        r = Cache.get_client()
        if r:
            r.ping()
    except Exception:
        cache_ok = False
    return jsonify({
        'status': 'ok' if db_ok and cache_ok else 'degraded',
        'database': 'ok' if db_ok else 'down',
        'cache': 'ok' if cache_ok else 'down',
        'uptime_seconds': round(time.time() - START_TIME, 2),
        'system': {
            'python': platform.python_version(),
            'platform': platform.platform(),
        }
    }), 200 if db_ok else 500
