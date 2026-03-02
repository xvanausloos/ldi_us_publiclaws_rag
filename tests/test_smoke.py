from __future__ import annotations

import importlib


def test_package_imports() -> None:
    importlib.import_module("ldi_us_publiclaws_rag")


def test_cli_imports() -> None:
    cli = importlib.import_module("ldi_us_publiclaws_rag.cli")
    assert hasattr(cli, "app")

