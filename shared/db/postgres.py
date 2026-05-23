"""PostgreSQL connection helper for dashboard and scripts."""

from __future__ import annotations

import psycopg2
from psycopg2.extensions import connection

from shared.config.settings import Settings


def get_connection(settings: Settings | None = None) -> connection:
    settings = settings or Settings()
    return psycopg2.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )
