import os
import tempfile

import pytest

from app import app as flask_app
from app import setup


@pytest.fixture
def client():
    """A Flask test client backed by a throwaway SQLite file, so tests
    never touch the real instance/cyberrange.sqlite database."""
    db_fd, db_path = tempfile.mkstemp()
    flask_app.config.update(
        TESTING=True,
        SECRET_KEY="test-only-secret",
        DATABASE=db_path,
    )
    with flask_app.app_context():
        setup()
    with flask_app.test_client() as c:
        yield c
    os.close(db_fd)
    os.unlink(db_path)


def login(client, identity, password):
    return client.post(
        "/login",
        data={"identity": identity, "password": password},
        follow_redirects=True,
    )
