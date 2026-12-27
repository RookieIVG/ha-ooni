"""Check that every translation matches strings.json."""

import json
import re
from pathlib import Path

import pytest

COMPONENT = Path(__file__).parents[1] / "custom_components" / "ooni_connect"
TRANSLATIONS = sorted((COMPONENT / "translations").glob("*.json"))


def _flatten(data: dict, prefix: str = "") -> dict[str, str]:
    result: dict[str, str] = {}
    for key, value in data.items():
        if isinstance(value, dict):
            result.update(_flatten(value, f"{prefix}{key}."))
        else:
            result[f"{prefix}{key}"] = value
    return result


def _load(path: Path) -> dict[str, str]:
    return _flatten(json.loads(path.read_text(encoding="utf-8")))


@pytest.mark.parametrize("path", TRANSLATIONS, ids=lambda path: path.stem)
def test_translation_matches_strings(path: Path) -> None:
    source = _load(COMPONENT / "strings.json")
    translation = _load(path)
    assert translation.keys() == source.keys()
    for key, text in translation.items():
        assert text.strip(), key
        assert sorted(re.findall(r"{\w+}", text)) == sorted(
            re.findall(r"{\w+}", source[key])
        ), key
