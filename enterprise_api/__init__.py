from flask import Flask, jsonify
from dotenv import load_dotenv
import logging
from logging.handlers import RotatingFileHandler
import os

load_dotenv()

from .config.default import Config
from .extensions import db, migrate, jwt, bcrypt, mail, cors
from .swagger import swagger_config, swagger_template
from .utils.cache import TokenBlocklist


def create_app(config_object: str = None):
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    # initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    cors.init_app(app)

    # configure logging to file
    log_dir = os.path.join(os.getcwd(), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    handler = RotatingFileHandler(os.path.join(log_dir, 'api.log'), maxBytes=1024*1024, backupCount=5)
    handler.setLevel(logging.INFO)
    app.logger.addHandler(handler)

    # JWT blocklist
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload.get('jti')
        return TokenBlocklist.is_blocked(jti)

    # register blueprints
    from .auth.routes import auth_bp
    from .gateway.middleware import gateway_bp
    from .products.routes import products_bp
    from .orders.routes import orders_bp
    from .notifications.routes import notifications_bp
    from .admin.routes import admin_bp
    from .reports.routes import reports_bp

    app.register_blueprint(gateway_bp)
    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(products_bp, url_prefix="/api/v1/products")
    app.register_blueprint(orders_bp, url_prefix="/api/v1/orders")
    app.register_blueprint(notifications_bp, url_prefix="/api/v1/notifications")
    app.register_blueprint(admin_bp, url_prefix="/api/v1/admin")
    app.register_blueprint(reports_bp, url_prefix="/api/v1/reports")
    # health endpoint
    from .health.routes import health_bp
    app.register_blueprint(health_bp, url_prefix="/health")

    from flasgger import Swagger
    Swagger(app, config=swagger_config, template=swagger_template)

    from .errors import APIError

    @app.errorhandler(404)
    def not_found(e):
        return jsonify(success=False, message="Not Found"), 404

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify(success=False, message="Bad Request"), 400

    @app.errorhandler(APIError)
    def handle_api_error(e: APIError):
        return jsonify(success=False, **e.to_dict()), e.status_code

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception('Server error')
        return jsonify(success=False, message="Server Error"), 500

    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'no-referrer'
        return response

    return app


app = create_app()
