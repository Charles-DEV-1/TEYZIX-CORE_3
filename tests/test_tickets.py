from enterprise_api.models.user import User
from enterprise_api.extensions import db, bcrypt


def test_reports_summary(client, app):
    with app.app_context():
        admin = User(
            email='report-admin@test.com',
            password=bcrypt.generate_password_hash('Password1').decode(),
            verified=True,
            role='admin',
        )
        db.session.add(admin)
        db.session.commit()

    login = client.post('/api/v1/auth/login', json={'email': 'report-admin@test.com', 'password': 'Password1'})
    token = login.get_json().get('data', {}).get('access_token')
    res = client.get('/api/v1/reports/summary', headers={'Authorization': f'Bearer {token}'})
    assert res.status_code == 200
    data = res.get_json()['data']
    assert 'total_users' in data
    assert 'total_products' in data
