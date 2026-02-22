import pytest
from potter_spells.models import Spell

# nie powinno wywalać się przy wielokrotnym uruchomieniu (create table if not exists)
def test_ensure_schema_is_idempotent(repo):
    repo.ensure_schema()
    repo.ensure_schema()


#zapisywanie rekordu, odczytywanie i mapowanie
def test_insert_and_get_one(repo):
    spell = Spell(index=1, name="Accio", use="summon", category="charms", favourite=False)
    repo.insert(spell)

    loaded = repo.get_one(1)
    assert loaded == spell

#baza zwraca none a nie wyjątek gdy brak rekordu || nie wiem czy potrzebne ale może być
def test_get_one_returns_none_when_missing(repo):
    assert repo.get_one(999) is None

#rekordy po indeksie rosnąco || pytanie czy to działa bo to co jest updatowane
# to pojawia się jako ostatnie przy wyświetlaniu select *
def test_get_all_returns_sorted_by_index(repo):
    repo.insert(Spell(index=2, name="Lumos", use="light", category="charms", favourite=False))
    repo.insert(Spell(index=1, name="Accio", use="summon", category="charms", favourite=False))

    rows = repo.get_all()
    assert [s.index for s in rows] == [1, 2]

#edycja category i favourite i odczytywanie ze zmianą przez get_one
def test_update_user_fields_returns_rowcount_and_updates_values(repo):
    repo.insert(Spell(index=1, name="Accio", use="summon", category=None, favourite=False))

    updated = repo.update_user_fields(index=1, category="newcat", favourite=True)
    assert updated == 1

    loaded = repo.get_one(1)
    assert loaded.category == "newcat"
    assert loaded.favourite is True

#zwraca 0 jeśli rekord nie istnieje przy edycji
def test_update_user_fields_returns_0_when_missing(repo):
    updated = repo.update_user_fields(index=123, category="x", favourite=True)
    assert updated == 0

#upsert aktualizuje wszystkie pola jesli rekord istnieje
def test_upsert_updates_all_fields_when_exists(repo):
    repo.insert(Spell(index=1, name="Old", use="old", category="cat", favourite=False))

    repo.upsert(Spell(index=1, name="New", use="new", category="newcat", favourite=True))

    loaded = repo.get_one(1)
    assert loaded.name == "New"
    assert loaded.use == "new"
    assert loaded.category == "newcat"
    assert loaded.favourite is True

#upsert działa jako insert jeśli rekord nie istnieje || może sprawdzić bo nie wiem czy ma sens
# i tak samo w sumie ta funkcja dla bazy danych
def test_upsert_inserts_when_missing(repo):
    repo.upsert(Spell(index=10, name="Alohomora", use="unlock", category="charms", favourite=False))
    loaded = repo.get_one(10)
    assert loaded is not None
    assert loaded.name == "Alohomora"


#upsert_from_api nie nadpisuje pól użytkownika (category, favourite)
def test_upsert_from_api_does_not_overwrite_user_fields(repo):
    repo.insert(Spell(index=1, name="Old", use="old", category="usercat", favourite=True))

    repo.upsert_from_api(index=1, name="NewName", use="newuse")

    loaded = repo.get_one(1)
    assert loaded.name == "NewName"
    assert loaded.use == "newuse"
    assert loaded.category == "usercat"   # nie zmienione
    assert loaded.favourite is True       # nie zmienione

