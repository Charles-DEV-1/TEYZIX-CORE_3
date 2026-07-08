from enterprise_api.models.user import User
from enterprise_api.extensions import db, bcrypt


def test_create_list_notification(client, app):
    with app.app_context():
        user = User(email='notify@test.com', password=bcrypt.generate_password_hash('Notify123!').decode(), verified=True)
        db.session.add(user)
        db.session.commit()

    login = client.post('/api/v1/auth/login', json={'email': 'notify@test.com', 'password': 'Notify123!'})
    assert login.status_code == 200
    token = login.get_json().get('access_token') or login.get_json().get('data', {}).get('access_token')
    headers = {'Authorization': f'Bearer {token}'}

    res = client.post('/api/v1/notifications/', json={'recipient': 'receiver@example.com', 'subject': 'Hi', 'body': 'Body'}, headers=headers)
    assert res.status_code == 201
    res2 = client.get('/api/v1/notifications/', headers=headers)
    assert res2.status_code == 200
    data = res2.get_json()['data']
    assert isinstance(data, list)
