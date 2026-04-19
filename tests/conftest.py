import tempfile

import pytest

from app import create_app
from cybercafe.extensions import db
from cybercafe.seeds import seed_demo_data


@pytest.fixture()
def app():
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = f"{temp_dir}/test.db"
        app = create_app(
            {
                "TESTING": True,
                "WTF_CSRF_ENABLED": False,
                "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
            }
        )

        with app.app_context():
            db.create_all()
            seed_demo_data()
            yield app
            db.session.remove()
            db.drop_all()
            db.engine.dispose()


@pytest.fixture()
def client(app):
    return app.test_client()
