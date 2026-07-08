from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from ..extensions import db
from ..models.product import Product
from ..utils.activity import log_activity
from ..utils.cache import Cache
from ..utils.validators import validate_product_payload, sanitize_string

products_bp = Blueprint("products", __name__)
@products_bp.route("/", methods=["POST"])
def create_product():
    """
    Create a new product

    ---
    tags:
      - Products
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            name:
              type: string
            description:
              type: string
            price:
              type: number
            stock:
              type: integer
    responses:
      201:
        description: Product created
        schema:
          type: object
          properties:
            id:
              type: integer
    """
    # optionally require authentication for product creation in production
    if current_app.config.get('REQUIRE_AUTH_FOR_PRODUCTS'):
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request()

    data = request.get_json() or {}
    ok, errors = validate_product_payload(data)
    if not ok:
        return jsonify(success=False, message='Validation Error', errors=errors), 400
    name = sanitize_string(data.get('name'))
    description = sanitize_string(data.get('description') or '')
    p = Product(name=name, description=description, price=data.get('price', 0), stock=data.get('stock', 0))
    db.session.add(p)
    db.session.commit()
    log_activity(None, 'product_created', {'product_id': p.id})
    # invalidate cache
    Cache.delete('products:list')
    return jsonify(id=p.id), 201


@products_bp.route("/", methods=["GET"])
def list_products():
        """
        List products

        ---
        tags:
            - Products
        responses:
            200:
                description: A list of products
        """
        # try cache
        cached = Cache.get('products:list')
        if cached:
            try:
                import json

                return jsonify(json.loads(cached)), 200
            except Exception:
                pass
        products = Product.query.all()
        data = [{"id": p.id, "name": p.name, "price": float(p.price)} for p in products]
        try:
            import json

            Cache.set('products:list', json.dumps(data), ex=60)
        except Exception:
            pass
        return jsonify(data), 200


@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
        """
        Get a product by ID

        ---
        tags:
          - Products
        parameters:
          - name: product_id
            in: path
            type: integer
            required: true
        responses:
          200:
            description: Product data
        """
        p = Product.query.get_or_404(product_id)
        return jsonify({"id": p.id, "name": p.name, "description": p.description, "price": float(p.price)}), 200


@products_bp.route("/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id):
        """
        Update a product
        ---
        tags:
          - Products
        parameters:
          - name: product_id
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
        p = Product.query.get_or_404(product_id)
        data = request.get_json() or {}
        p.name = data.get('name', p.name)
        p.description = data.get('description', p.description)
        p.price = data.get('price', p.price)
        p.stock = data.get('stock', p.stock)
        db.session.commit()
        log_activity(None, 'product_updated', {'product_id': p.id})
        Cache.delete('products:list')
        return jsonify(message='Updated'), 200


@products_bp.route("/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id):
        """
        Delete a product
        ---
        tags:
          - Products
        parameters:
          - name: product_id
            in: path
            type: integer
            required: true
        responses:
          200:
            description: Deleted
        """
        p = Product.query.get_or_404(product_id)
        db.session.delete(p)
        db.session.commit()
        log_activity(None, 'product_deleted', {'product_id': product_id})
        Cache.delete('products:list')
        return jsonify(message='Deleted'), 200
