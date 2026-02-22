from unittest.mock import Mock

import pytest
from potter_spells.service import SpellService


#happy path
@pytest.mark.parametrize(
    "raw_spell, expected_index, expected_name, expected_use",
    [
        (
            {"index": "1", "spell": "Accio", "use": "summon objects"},
            1,
            "Accio",
            "summon objects",
        ),
        (
            {"index": "2", "spell": "Lumos", "use": "light"},
            2,
            "Lumos",
            "light",
        ),
        (
            {"index": "3", "spell": "  Nox  ", "use": "  darkness  "},
            3,
            "Nox",
            "darkness",
        ),
    ],
)
def test_fetch_from_api_returns_expected_spells(
    raw_spell, expected_index, expected_name, expected_use
):
    client = Mock()
    client.get_spells.return_value = [raw_spell]

    service = SpellService(repo=Mock(), client=client)

    result = service.fetch_from_api(limit=None)

    assert len(result) == 1
    api_spell = result[0]
    assert api_spell.index == expected_index
    assert api_spell.name == expected_name
    assert api_spell.use == expected_use



#odrzucanie niepoprawnych rekordów, zostają tylko poprawne
import pytest
from unittest.mock import Mock

from potter_spells.service import SpellService


@pytest.mark.parametrize(
    "raw_spells, expected_names",
    [
        (
            #dwa powinny się poprawnie wpisać
            [
                {"index": "1", "spell": "Accio", "use": "summon"},
                {"index": None, "spell": "Lumos", "use": "light"},
                {"index": "3", "spell": "   ", "use": "nothing"},
                {"index": "4", "spell": "Nox", "use": "   "},
                {"index": "5", "spell": "Expelliarmus", "use": "disarm"},
            ],
            ["Accio", "Expelliarmus"],
        ),
        (
            #oba niepoprawne więc powinna wyjść pusta lista
            [
                {"index": None, "spell": "Accio", "use": "summon"},
                {"index": "x", "spell": "   ", "use": ""},
            ],
            [],
        ),
    ],
)
def test_fetch_from_api_filters_out_invalid_records(raw_spells, expected_names):
    client = Mock()
    client.get_spells.return_value = raw_spells

    service = SpellService(repo=Mock(), client=client)

    result = service.fetch_from_api(limit=None)

    assert [s.name for s in result] == expected_names


#limit działa poprawnie

@pytest.mark.parametrize(
    "limit, expected_indexes",
    [
        (1, [1]),
        (2, [1, 2]),
        (3, [1, 2, 3]),
        (0, []),
        (-1, []),
        (None, [1, 2, 3]),
    ],
)
def test_fetch_from_api_respects_limit(limit, expected_indexes):
    client = Mock()
    client.get_spells.return_value = [
        {"index": "1", "spell": "Accio", "use": "summon"},
        {"index": "2", "spell": "Lumos", "use": "light"},
        {"index": "3", "spell": "Nox", "use": "darkness"},
    ]

    service = SpellService(repo=Mock(), client=client)

    result = service.fetch_from_api(limit=limit)

    assert [s.index for s in result] == expected_indexes


# limit nie jest int
@pytest.mark.parametrize(
    "bad_limit",
    [
        "abc",
        "1a"
    ],
)
def test_fetch_from_api_limit_is_not_numeric(bad_limit):
    client = Mock()
    client.get_spells.return_value = [
        {"index": "1", "spell": "Accio", "use": "summon"}
    ]

    service = SpellService(client=client, repo=Mock())

    with pytest.raises(ValueError):
        service.fetch_from_api(limit=bad_limit)


#usuwanie białych znaków
def test_fetch_from_api_strips_spell_and_use_fields():
    client = Mock()
    client.get_spells.return_value =[
        {"index": "1", "spell": "  Accio  ", "use": "  summon objects  "}
    ]

    service = SpellService(client=client, repo=Mock())

    result=service.fetch_from_api(limit=None)

    assert len(result) == 1
    assert result[0].index == 1
    assert result[0].name == "Accio" 
    assert result[0].use == "summon objects"


#error kiedy api się wywali a nie pusta lista
def test_fetch_from_api_propagates_client_error():
    client = Mock()
    client.get_spells.side_effect = RuntimeError("API down")
    service = SpellService(client=client, repo=Mock())

    with pytest.raises(RuntimeError, match="API down"):
        service.fetch_from_api(limit=None)

