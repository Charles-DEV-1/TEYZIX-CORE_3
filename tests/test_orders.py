from enterprise_api.models.user import User
from enterprise_api.extensions import db, bcrypt


def test_create_list_order(client, app):
    with app.app_context():
        user = User(email='order@test.com', password=bcrypt.generate_password_hash('Order123!').decode(), verified=True)
        db.session.add(user)
        db.session.commit()
        user_id = user.id

    login = client.post('/api/v1/auth/login', json={'email': 'order@test.com', 'password': 'Order123!'})
    assert login.status_code == 200
    token = login.get_json().get('access_token') or login.get_json().get('data', {}).get('access_token')
    headers = {'Authorization': f'Bearer {token}'}

    res = client.post('/api/v1/orders/', json={'user_id': user_id, 'total': 99.99}, headers=headers)
    assert res.status_code == 201
    res2 = client.get('/api/v1/orders/', headers=headers)
    assert res2.status_code == 200
    data = res2.get_json()['data']
    assert isinstance(data, list)
