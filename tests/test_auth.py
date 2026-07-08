import pytest
from enterprise_api.models.user import User
from enterprise_api.extensions import bcrypt
from flask_jwt_extended import create_access_token


def test_register_and_verify(client, app):
    res = client.post('/api/v1/auth/register', json={'email': 'a@test.com', 'password': 'Password1'})
    assert res.status_code == 201
    body = res.get_json()
    assert body['success'] is True

    res2 = client.post('/api/v1/auth/login', json={'email': 'a@test.com', 'password': 'Password1'})
    assert res2.status_code == 403

    with app.app_context():
        user = User.query.filter_by(email='a@test.com').first()
        assert user is not None
        token = create_access_token(identity=user.id, expires_delta=False)

    res3 = client.post('/api/v1/auth/verify', json={'token': token})
    assert res3.status_code == 200
    res4 = client.post('/api/v1/auth/login', json={'email': 'a@test.com', 'password': 'Password1'})
    assert res4.status_code == 200
    body = res4.get_json()['data']
    assert body.get('access_token')
    assert body.get('refresh_token')
