from enterprise_api.extensions import bcrypt, db
from enterprise_api.models.user import User


def test_create_list_product(client, app):
    with app.app_context():
        user = User(
            email='product@test.com',
            password=bcrypt.generate_password_hash('Product123!').decode(),
            verified=True,
        )
        db.session.add(user)
        db.session.commit()

    login = client.post('/api/v1/auth/login', json={'email': 'product@test.com', 'password': 'Product123!'})
    token = login.get_json().get('data', {}).get('access_token')
    headers = {'Authorization': f'Bearer {token}'}

    res = client.post('/api/v1/products/', json={'name': 'P1', 'price': 10.5}, headers=headers)
    assert res.status_code == 201
    res2 = client.get('/api/v1/products/')
    assert res2.status_code == 200
    data = res2.get_json()['data']
    assert isinstance(data, list)
