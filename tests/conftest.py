import sys
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app


@pytest.fixture
def app(tmp_path):
    application = create_app(
        {
            "DATABASE": str(tmp_path / "lab.db"),
            "UPLOAD_DIR": str(ROOT / "lab_files"),
            "SECRET_KEY": "test-secret-key",
            "AUTH_SECRET": "test-auth-secret",
            "INTERNAL_TOKEN": "test-internal-token",
        }
    )
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def live_server(app):
    server = make_server("127.0.0.1", 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)
