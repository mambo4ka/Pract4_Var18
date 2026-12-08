
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput, VisitError


class ConfigError(ValueError):
    pass

class ConfigSyntaxError(ConfigError):
    pass

class ConfigSemanticError(ConfigError):
    pass

@dataclass(frozen=True)
class ConstantDeclaration:

    name: str
    value: Any


@dataclass(frozen=True)
class ConstantReference:

    name: str


class AstBuilder(Transformer):

    def start(self, items: list[Any]) -> list[Any]:
        return list(items)

    def const_decl(self, items: list[Any]) -> ConstantDeclaration:
        return ConstantDeclaration(str(items[0]), items[1])

    def integer(self, items: list[Any]) -> int:
        return int(items[0])

    def string(self, items: list[Any]) -> str:
        return str(items[0])[2:-2].strip()

    def array(self, items: list[Any]) -> list[Any]:
        return [item for item in items if item is not None]

    def pair(self, items: list[Any]) -> tuple[str, Any]:
        return str(items[0]), items[1]

    def dictionary(self, items: list[Any]) -> dict[str, Any]:
        result = {}
        for item in items:
            if item is None:
                continue
            name, value = item
            if name in result:
                raise ConfigSemanticError(
                    f"Повторяющийся ключ словаря: {name}"
                )
            result[name] = value
        return result

    def const_ref(self, items: list[Any]) -> ConstantReference:
        return ConstantReference(str(items[0]))


class ConfigParser:
    def __init__(self) -> None:
        grammar_path = Path(__file__).with_name("grammar.lark")
        self._parser = Lark.open(
            str(grammar_path), parser="lalr", start="start"
        )

    def parse(self, source: str) -> dict[str, Any]:
        try:
            tree = self._parser.parse(source)
            statements = AstBuilder().transform(tree)
        except UnexpectedInput as error:
            message = self._format_syntax_error(error, source)
            raise ConfigSyntaxError(message) from error
        except VisitError as error:
            original = error.orig_exc
            if isinstance(original, ConfigError):
                raise original from error
            raise ConfigSemanticError(str(original)) from error
        return self._resolve_document(statements)

    def _format_syntax_error(
        self, error: UnexpectedInput, source: str
    ) -> str:
        context = error.get_context(source, span=30).strip()
        return (
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}\n{context}"
        )

    def _resolve_document(self, statements: list[Any]) -> dict[str, Any]:
        constants = {}
        root = None
        for statement in statements:
            if isinstance(statement, ConstantDeclaration):
                self._store_constant(statement, constants)
            else:
                root = self._set_root(statement, root, constants)
        if root is None:
            raise ConfigSemanticError(
                "Нет корневого словаря конфигурации")
        if not isinstance(root, dict):
            raise ConfigSemanticError(
                "Корень должен быть словарем")
        return root

    def _store_constant(
        self, declaration: ConstantDeclaration, constants: dict[str, Any]
    ) -> None:
        if declaration.name in constants:
            raise ConfigSemanticError(
                f"Константа объявлена повторно: {declaration.name}"
            )
        constants[declaration.name] = self._resolve_value(
            declaration.value, constants
        )

    def _set_root(
        self,
        value: Any,
        root: dict[str, Any] | None,
        constants: dict[str, Any],
    ) -> dict[str, Any]:
        if root is not None:
            raise ConfigSemanticError(
                "В файле должен находиться только один корневой словарь"
            )
        return self._resolve_value(value, constants)

    def _resolve_value(self, value: Any, constants: dict[str, Any]) -> Any:
        if isinstance(value, ConstantReference):
            return self._get_constant(value.name, constants)
        if isinstance(value, list):
            return [self._resolve_value(item, constants) for item in value]
        if isinstance(value, dict):
            return {
                key: self._resolve_value(item, constants)
                for key, item in value.items()
            }
        return deepcopy(value)

    def _get_constant(self, name: str, constants: dict[str, Any]) -> Any:
        if name not in constants:
            raise ConfigSemanticError(f"Неизвестная константа: {name}")
        return deepcopy(constants[name])
