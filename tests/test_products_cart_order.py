import pytest
from app import create_app, db
from app.models import User, Product

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            u = User(username='bob')
            u.set_password('mypassword')
            db.session.add(u)
            db.session.commit()
        yield client

def get_token(client, username='bob', password='mypassword'):
    res = client.post('/auth/login', json={'username':username, 'password':password})
    return res.get_json()['access_token']

def test_product_and_cart_and_checkout(client):
    # create admin user and product
    with client.application.app_context():
        admin = User(username='admin', role='admin')
        admin.set_password('adminpass')
        p = Product(name='Item1', price=10.0, stock=5)
        db.session.add_all([admin, p])
        db.session.commit()
    token = get_token(client, username='admin', password='adminpass')
    headers = {'Authorization': f'Bearer {token}'}
    # admin adds product (already exists but just test list)
    res = client.get('/products')
    assert res.status_code == 200
    # login as bob, add to cart
    token_bob = get_token(client)
    headers_bob = {'Authorization': f'Bearer {token_bob}'}
    res = client.post('/cart/add', json={'product_id': 1, 'quantity': 2}, headers=headers_bob)
    assert res.status_code == 200
    res = client.post('/orders/checkout', headers=headers_bob)
    assert res.status_code == 201
