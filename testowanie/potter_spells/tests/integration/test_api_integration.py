import requests
import pytest

from potter_spells.service import SpellService
from potter_spells.potter_client import PotterClient
from potter_spells.repository import SpellRepository

def test_potter_spells_endpoint():
    url="https://potterapi-fedeperin.vercel.app/en/spells"

    # czy api odpowiada
    response = requests.get(url, timeout=10)
    spells = response.json()
    assert response.status_code == 200

    # czy api zwraca listę
    assert isinstance(spells, list)
    assert len(spells) > 0

    # struktura elementów
    spell = spells[0]
    assert "spell" in spell
    assert "use" in spell
    assert "index" in spell


def test_fetch_from_api():
    service = SpellService(repo=None, client=PotterClient())

    spells = service.fetch_from_api(limit=10)

    #prawdziwe api są poprawnie zwracane
    assert len(spells) > 0
    for s in spells:
        assert isinstance(s.index, int)
        assert s.name.strip()
        assert s.use.strip()


#integracja api z bazą danych
def test_sync_api_to_db_integration(repo):

    service = SpellService(repo=repo, client=PotterClient())

    saved = service.sync_api_to_db(limit=10)

    assert saved > 0

    spells_in_db = repo.get_all()
    assert len(spells_in_db) == saved


#test przy zmianie i zapisywaniu tych danych w bazie danych
def test_update_user_fields_integration(repo):
    service = SpellService(repo=repo, client=PotterClient())

    service.sync_api_to_db(limit=1)
    spell = repo.get_all()[0]

    updated = service.update_user_fields(index=spell.index, category="Charm", favourite=True)
    assert updated == 1

    updated_spell = repo.get_one(spell.index)
    assert updated_spell.category == "Charm"
    assert updated_spell.favourite is True


