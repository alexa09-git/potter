import os
import pytest
import psycopg

from potter_spells.repository import SpellRepository

@pytest.fixture
def repo():
    dsn = os.getenv("TEST_DB_DSN")
    if not dsn:
        pytest.skip("Brak TEST_DB_DSN. Ustaw zmienną środowiskową DSN do testowej bazy.")

    r = SpellRepository(dsn=dsn)
    r.ensure_schema()

    
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE spells;")
        conn.commit()

    return r
