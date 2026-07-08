import os
import sys
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from enterprise_api import create_app
from enterprise_api.extensions import db as _db


@pytest.fixture(scope='session')
def app():
    test_database_url = os.getenv('TEST_DATABASE_URL')
    if not test_database_url:
        pytest.skip('TEST_DATABASE_URL must be set to a PostgreSQL test database.')
    if test_database_url.startswith('postgres://'):
        test_database_url = test_database_url.replace('postgres://', 'postgresql://', 1)
    if not test_database_url.startswith('postgresql://'):
        pytest.fail('TEST_DATABASE_URL must use PostgreSQL.')

    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': test_database_url,
        'MAIL_DEFAULT_SENDER': 'noreply@example.com',
        'MAIL_SUPPRESS_SEND': True
    })
    with app.app_context():
        _db.create_all()
    yield app


@pytest.fixture(autouse=True)
def clean_db(app):
    with app.app_context():
        _db.session.remove()
        _db.drop_all()
        _db.create_all()
    yield
    with app.app_context():
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
