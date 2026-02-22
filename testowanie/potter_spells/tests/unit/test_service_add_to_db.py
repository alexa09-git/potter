import pytest
from unittest.mock import Mock

from potter_spells.models import Spell
from potter_spells.service import SpellService, ApiSpell


#odpowiednia budowa obiektu Spell
def test_add_to_db_inserts_spell_with_trimmed_category_and_bool_favourite():
    repo = Mock()
    client = Mock()
    service = SpellService(repo=repo, client=client)

    api_spell = ApiSpell(index=7, name="Nox", use="darken")

    service.add_to_db(api_spell, category="  charms  ", favourite=1)

    repo.ensure_schema.assert_called_once()
    repo.insert.assert_called_once_with(Spell(
        index=7,
        name="Nox",
        use="darken",
        category="charms",
        favourite=True,
    ))


#pokazuje się wyjątek jak kategoria jest pominięta w edycji
def test_add_to_db_raises_when_category_blank():
    repo = Mock()
    client = Mock()
    service = SpellService(repo=repo, client=client)

    api_spell = ApiSpell(index=7, name="Nox", use="darken")

    with pytest.raises(ValueError, match="category is required"):
        service.add_to_db(api_spell, category="   ", favourite=False)
    assert repo.insert.call_count == 0
