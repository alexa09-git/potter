from typing import List, Optional

import psycopg
from psycopg.rows import dict_row

from potter_spells.config import DB_DSN
from potter_spells.models import Spell


class SpellRepository:
    def __init__(self, dsn: str = DB_DSN) -> None:
        self._dsn = dsn

    def _connect(self) -> psycopg.Connection:
        return psycopg.connect(self._dsn, row_factory=dict_row)

    def ensure_schema(self) -> None:
        ddl = """
        CREATE TABLE IF NOT EXISTS spells (
            index INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            "use" TEXT NOT NULL,
            category TEXT,
            favourite BOOLEAN NOT NULL DEFAULT FALSE
        );
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(ddl)
            conn.commit()

    def insert(self, spell: Spell) -> None:
        """
        Zapis nowego zaklęcia do bazy.
        Jeżeli index już istnieje -> błąd (to jest OK do testów).
        """
        sql = """
        INSERT INTO spells (index, name, "use", category, favourite)
        VALUES (%s, %s, %s, %s, %s);
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (spell.index, spell.name, spell.use, spell.category, spell.favourite),
                )
            conn.commit()

    def upsert(self, spell: Spell) -> None:
        """
        Przydatne do aktualizacji (np. jeśli user zmienia category/favourite).
        """
        sql = """
        INSERT INTO spells (index, name, "use", category, favourite)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (index) DO UPDATE SET
            name = EXCLUDED.name,
            "use" = EXCLUDED."use",
            category = EXCLUDED.category,
            favourite = EXCLUDED.favourite;
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (spell.index, spell.name, spell.use, spell.category, spell.favourite),
                )
            conn.commit()

    def get_one(self, index: int) -> Optional[Spell]:
        sql = 'SELECT index, name, "use", category, favourite FROM spells WHERE index = %s'
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (index,))
                row = cur.fetchone()
                return Spell(**row) if row else None

    def get_all(self) -> List[Spell]:
        sql = 'SELECT index, name, "use", category, favourite FROM spells ORDER BY index'
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
        return [Spell(**r) for r in rows]

    

    def upsert_from_api(self, index: int, name: str, use: str) -> None:
        """
        Wkłada/odświeża dane z API: index, name, use.
        NIE dotyka category ani favourite (to pola usera).
        """
        sql = """
        INSERT INTO spells (index, name, "use")
        VALUES (%s, %s, %s)
        ON CONFLICT (index) DO UPDATE SET
            name = EXCLUDED.name,
            "use" = EXCLUDED."use";
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (index, name, use))
            conn.commit()


    def update_user_fields(self, index: int, category: str, favourite: bool) -> int:
        """
        Użytkownik edytuje TYLKO: category i favourite.
        """
        sql = 'UPDATE spells SET category = %s, favourite = %s WHERE index = %s'
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (category, favourite, index))
                updated = cur.rowcount
            conn.commit()
        return updated