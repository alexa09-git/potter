from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from potter_spells.models import Spell
from potter_spells.potter_client import PotterClient
from potter_spells.repository import SpellRepository


@dataclass(frozen=True)
class ApiSpell:
    index: int
    name: str
    use: str


class SpellService:
    def __init__(self, repo: SpellRepository, client: PotterClient) -> None:
        self.repo = repo
        self.client = client

    # 1) Pobranie z API (bez zapisu do DB)
    def fetch_from_api(self, limit: Optional[int] = None) -> List[ApiSpell]:
        raw = self.client.get_spells()

        if limit is not None:
            raw = raw[: max(0, int(limit))]

        out: List[ApiSpell] = []
        for item in raw:
            try:
                idx = int(item.get("index"))
            except (TypeError, ValueError):
                continue

            name = (item.get("spell") or "").strip()
            use = (item.get("use") or "").strip()

            if not name or not use:
                continue

            out.append(ApiSpell(index=idx, name=name, use=use))

        return out

    # 2) Sync API -> DB (zapisuje tylko index, name, use; NIE rusza category/favourite)
    def sync_api_to_db(self, limit: Optional[int] = None) -> int:
        self.repo.ensure_schema()

        api_spells = self.fetch_from_api(limit=limit)

        saved = 0
        for s in api_spells:
            # ta metoda ma być w repo (poniżej daję gotowy kod)
            self.repo.upsert_from_api(index=s.index, name=s.name, use=s.use)
            saved += 1

        return saved

    # 3) Edycja pól użytkownika (update category/favourite)
    def update_user_fields(self, index: int, category: str, favourite: bool) -> int:
        self.repo.ensure_schema()

        cat = (category or "").strip()
        if not cat:
            raise ValueError("category is required")

        # ta metoda ma być w repo (poniżej daję gotowy kod)
        return self.repo.update_user_fields(index=index, category=cat, favourite=bool(favourite))

    # (opcjonalnie) zostawiam, jeśli dalej chcecie dodawać rekord przez "insert"
    # ale do workflow "API -> DB -> user edit" lepszy jest sync_api_to_db + update_user_fields
    def add_to_db(self, api_spell: ApiSpell, category: str, favourite: bool = False) -> None:
        self.repo.ensure_schema()

        cat = (category or "").strip()
        if not cat:
            raise ValueError("category is required")

        spell = Spell(
            index=api_spell.index,
            name=api_spell.name,
            use=api_spell.use,
            category=cat,
            favourite=bool(favourite),
        )
        self.repo.insert(spell)