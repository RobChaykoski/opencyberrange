"""A saturated connection pool answers 503 with Retry-After, not 500."""

import asyncio
from types import SimpleNamespace

from sqlalchemy.exc import TimeoutError as SQLAlchemyTimeoutError

from app.main import _database_saturated_handler


def _request(path="/api/dashboard/student"):
    return SimpleNamespace(url=SimpleNamespace(path=path))


def test_pool_timeout_becomes_retryable_503():
    response = asyncio.run(
        _database_saturated_handler(_request(), SQLAlchemyTimeoutError("pool"))
    )

    assert response.status_code == 503
    assert response.headers["retry-after"] == "5"
    assert b"busy" in response.body.lower()


def test_handler_names_the_path_in_the_log(caplog):
    with caplog.at_level("WARNING"):
        asyncio.run(
            _database_saturated_handler(_request("/api/analytics/x"), SQLAlchemyTimeoutError("pool"))
        )

    assert "/api/analytics/x" in caplog.text
