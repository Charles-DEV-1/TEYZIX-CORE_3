from enterprise_api.models.user import User
from enterprise_api.extensions import db, bcrypt


def test_admin_stats(client, app):
    with app.app_context():
        admin = User(
            email='admin@test.com',
            password=bcrypt.generate_password_hash('Admin123!').decode(),
            role='admin',
            verified=True,
        )
        db.session.add(admin)
        db.session.commit()

    login = client.post('/api/v1/auth/login', json={'email': 'admin@test.com', 'password': 'Admin123!'})
    assert login.status_code == 200
    json_body = login.get_json()
    token = json_body.get('access_token') or json_body.get('data', {}).get('access_token')
    res = client.get('/api/v1/admin/stats', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    data = res.get_json()['data']
    assert 'total_users' in data
