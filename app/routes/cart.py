from flask import Blueprint, request, jsonify
from .. import db
from ..models import CartItem, Product
from flask_jwt_extended import jwt_required, get_jwt_identity

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/add', methods=['POST'])
@jwt_required()
def add_to_cart():
    identity = get_jwt_identity()
    user_id = identity.get('id')
    data = request.get_json() or {}
    product_id = data.get('product_id')
    qty = int(data.get('quantity', 1))
    p = Product.query.get_or_404(product_id)
    if p.stock < qty:
        return jsonify({'message': 'not enough stock'}), 400
    existing = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
    if existing:
        existing.quantity += qty
    else:
        existing = CartItem(user_id=user_id, product_id=product_id, quantity=qty)
        db.session.add(existing)
    db.session.commit()
    return jsonify({'message': 'added to cart'}), 200

@cart_bp.route('', methods=['GET'])
@jwt_required()
def view_cart():
    identity = get_jwt_identity()
    user_id = identity.get('id')
    items = CartItem.query.filter_by(user_id=user_id).all()
    out = []
    total = 0
    for it in items:
        out.append({'product_id': it.product_id, 'name': it.product.name, 'price': it.product.price, 'quantity': it.quantity})
        total += it.product.price * it.quantity
    return jsonify({'items': out, 'total': total}), 200

@cart_bp.route('/remove/<int:item_id>', methods=['DELETE'])
@jwt_required()
def remove_item(item_id):
    identity = get_jwt_identity()
    user_id = identity.get('id')
    it = CartItem.query.get_or_404(item_id)
    if it.user_id != user_id:
        return jsonify({'message': 'forbidden'}), 403
    db.session.delete(it)
    db.session.commit()
    return jsonify({'message': 'removed'}), 200
