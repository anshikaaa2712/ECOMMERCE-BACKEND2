from flask import Blueprint, request, jsonify
from .. import db
from ..models import Product, Category
from flask_jwt_extended import jwt_required, get_jwt_identity

products_bp = Blueprint('products', __name__)

@products_bp.route('', methods=['GET'])
def list_products():
    page = int(request.args.get('page', 1))
    per = int(request.args.get('per', 20))
    q = Product.query.paginate(page=page, per_page=per, error_out=False)
    items = []
    for p in q.items:
        items.append({'id': p.id, 'name': p.name, 'price': p.price, 'stock': p.stock})
    return jsonify({'products': items, 'total': q.total}), 200

@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    p = Product.query.get_or_404(product_id)
    return jsonify({'id': p.id, 'name': p.name, 'description': p.description, 'price': p.price, 'stock': p.stock}), 200

@products_bp.route('', methods=['POST'])
@jwt_required()
def add_product():
    identity = get_jwt_identity()
    if identity.get('role') != 'admin':
        return jsonify({'message': 'forbidden'}), 403
    data = request.get_json() or {}
    name = data.get('name')
    price = data.get('price', 0)
    stock = data.get('stock', 0)
    category_name = data.get('category')
    if not name or price <= 0:
        return jsonify({'message': 'invalid product data'}), 400
    cat = None
    if category_name:
        cat = Category.query.filter_by(name=category_name).first()
        if not cat:
            cat = Category(name=category_name)
            db.session.add(cat)
    p = Product(name=name, description=data.get('description'), price=price, stock=stock, category=cat)
    db.session.add(p)
    db.session.commit()
    return jsonify({'message': 'product added', 'id': p.id}), 201

@products_bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    identity = get_jwt_identity()
    if identity.get('role') != 'admin':
        return jsonify({'message': 'forbidden'}), 403
    p = Product.query.get_or_404(product_id)
    data = request.get_json() or {}
    p.name = data.get('name', p.name)
    p.description = data.get('description', p.description)
    p.price = data.get('price', p.price)
    p.stock = data.get('stock', p.stock)
    db.session.commit()
    return jsonify({'message': 'updated'}), 200

@products_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    identity = get_jwt_identity()
    if identity.get('role') != 'admin':
        return jsonify({'message': 'forbidden'}), 403
    p = Product.query.get_or_404(product_id)
    db.session.delete(p)
    db.session.commit()
    return jsonify({'message': 'deleted'}), 200
