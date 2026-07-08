import sys, os
root = r'c:\Users\ozebo\OneDrive\Desktop\task_3'
if root not in sys.path:
    sys.path.insert(0, root)
from enterprise_api import create_app
from enterprise_api.extensions import db
app = create_app()
database_url = os.getenv('TEST_DATABASE_URL') or os.getenv('DATABASE_URL')
if database_url and database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)
app.config.update({
    'TESTING': True,
    'SQLALCHEMY_DATABASE_URI': database_url,
    'MAIL_DEFAULT_SENDER': 'noreply@example.com',
    'MAIL_SUPPRESS_SEND': True,
})
with app.app_context():
    db.create_all()
    client = app.test_client()
    res = client.post('/api/v1/auth/register', json={'email': 'a@test.com', 'password': 'Password1'})
    print(res.status_code)
    print(res.get_data(as_text=True))
