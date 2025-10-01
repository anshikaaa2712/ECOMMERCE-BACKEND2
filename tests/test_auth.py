import pytest
from app import create_app, db
from app.models import User

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_register_and_login(client):
    res = client.post('/auth/register', json={'username':'alice', 'password':'pass123'})
    assert res.status_code == 201
    res = client.post('/auth/login', json={'username':'alice', 'password':'pass123'})
    assert res.status_code == 200
    assert 'access_token' in res.get_json()
