
import json
from typing import Any

from src.parser import ConfigSemanticError


class TomlSerializationError(ConfigSemanticError):
    pass


def to_toml(configuration: dict[str, Any]) -> str:
    if not isinstance(configuration, dict):
        raise TomlSerializationError("Корень TOML должен быть словарем")
    lines = []
    for key, value in configuration.items():
        lines.append(f"{key} = {_format_value(value)}")
    return "\n".join(lines) + ("\n" if lines else "")


def _format_value(value: Any) -> str:
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, list):
        items = ", ".join(_format_value(item) for item in value)
        return f"[{items}]"
    if isinstance(value, dict):
        return _format_inline_table(value)
    raise TomlSerializationError(
        f"Неподдерживаемый тип значения: {type(value).__name__}"
    )


def _format_inline_table(value: dict[str, Any]) -> str:
    pairs = [
        f"{key} = {_format_value(item)}"
        for key, item in value.items()
    ]
    return "{ " + ", ".join(pairs) + " }"


