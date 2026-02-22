from dataclasses import FrozenInstanceError
import pytest
from potter_spells.models import Spell

#czy domyslna wartość w favourite jest False
def test_spell_default_favourite_is_false():
    spell = Spell(
        index=1,
        name="Accio",
        use="summon objects",
        category="Obronne"
    )
    assert spell.favourite is False

#czy obiekt Spell jest niemutowalny (frozen dataclass)
def test_spell_is_immutable():
    spell = Spell(
        index=1,
        name="Accio",
        use="summon objects",
        category="Obronne"   
    )

    with pytest.raises(FrozenInstanceError):
        spell.favourite = True


#kategoria może być polem pustym
def test_spell_category_can_be_none():
    spell = Spell(
        index = 1,
        name="Accio",
        use="summon objects",
        category=None
    )
    assert spell.category is None