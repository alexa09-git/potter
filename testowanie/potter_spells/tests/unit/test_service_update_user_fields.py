from unittest.mock import Mock
import pytest
from potter_spells.service import SpellService


#brak kategorii
def test_update_user_fields_raises_error_where_category_is_none():
    repo = Mock()
    service = SpellService(client=None, repo=repo)

    with pytest.raises(ValueError, match="category is required"):
        service.update_user_fields(index=1, category="", favourite=True)


#happy path update_user_fields
def test_update_user_fields_successful_update():
    repo = Mock()
    repo.update_user_fields.return_value = 1   #jeden zaktualizowany rekord
    service = SpellService(client=None, repo=repo)

    result = service.update_user_fields(
        index=5,
        category="charms",
        favourite=True
    )

    assert result == 1
    repo.update_user_fields.assert_called_once_with(
        index=5,
        category="charms",
        favourite=True
    )

#brak pół-editów
def test_update_user_fields_does_not_call_repo_update_when_category_invalid():
    repo=Mock()
    service=SpellService(client=None, repo=repo)

    with pytest.raises(ValueError, match="category is required"):
        service.update_user_fields(index=1, category="   ", favourite=False)

    repo.update_user_fields.assert_not_called()

