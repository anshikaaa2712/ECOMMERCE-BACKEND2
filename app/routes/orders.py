from flask import Blueprint, request, jsonify
from .. import db
from ..models import CartItem, Order, OrderItem, Product
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    identity = get_jwt_identity()
    user_id = identity.get('id')
    items = CartItem.query.filter_by(user_id=user_id).all()
    if not items:
        return jsonify({'message': 'cart empty'}), 400
    # Calculate total and check stock
    total = 0
    for it in items:
        p = Product.query.get(it.product_id)
        if p.stock < it.quantity:
            return jsonify({'message': f'not enough stock for {p.name}'}), 400
        total += p.price * it.quantity

    try:
        # transactional behavior
        order = Order(user_id=user_id, total_price=total, status='pending')
        db.session.add(order)
        db.session.flush()  # get order.id

        for it in items:
            p = Product.query.get(it.product_id)
            p.stock -= it.quantity
            oi = OrderItem(order_id=order.id, product_id=p.id, quantity=it.quantity, price=p.price)
            db.session.add(oi)
            db.session.delete(it)

        # simulate payment: here we assume success
        order.status = 'confirmed'
        db.session.commit()
        return jsonify({'message': 'order placed', 'order_id': order.id}), 201
    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({'message': 'checkout failed', 'error': str(e)}), 500

@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    identity = get_jwt_identity()
    user_id = identity.get('id')
    order = Order.query.get_or_404(order_id)
    if order.user_id != user_id and identity.get('role') != 'admin':
        return jsonify({'message': 'forbidden'}), 403
    items = []
    for it in order.items:
        items.append({'product_id': it.product_id, 'quantity': it.quantity, 'price': it.price})
    return jsonify({'order_id': order.id, 'status': order.status, 'total': order.total_price, 'items': items}), 200
