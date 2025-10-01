from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        # import routes
        from . import models
        from .routes.auth import auth_bp
        from .routes.products import products_bp
        from .routes.cart import cart_bp
        from .routes.orders import orders_bp

        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(products_bp, url_prefix='/products')
        app.register_blueprint(cart_bp, url_prefix='/cart')
        app.register_blueprint(orders_bp, url_prefix='/orders')

        db.create_all()

    return app
