from unittest.mock import Mock
from potter_spells.service import SpellService, ApiSpell



#sprawdza, czy tabela istnieje, czy dane są poprawnie przekazywane do repo
def test_sync_api_to_db_calls_ensure_schema_and_upsert_and_returns_count():
    repo = Mock()
    client = Mock()
    service = SpellService(repo=repo, client=client)

    service.fetch_from_api = Mock(return_value=[
        ApiSpell(index=1, name="Accio", use="summon"),
        ApiSpell(index=2, name="Lumos", use="light"),
    ])

    saved = service.sync_api_to_db(limit=10)

    repo.ensure_schema.assert_called_once()
    assert repo.upsert_from_api.call_count == 2
    repo.upsert_from_api.assert_any_call(index=1, name="Accio", use="summon")
    repo.upsert_from_api.assert_any_call(index=2, name="Lumos", use="light")
    assert saved == 2
