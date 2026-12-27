import importlib.util
import sys
from pathlib import Path

import pytest

from anyface import App, anyface

EXAMPLES = sorted((Path(__file__).parent.parent / "examples").glob("*.py"))


def load(path: Path, monkeypatch: pytest.MonkeyPatch) -> App:
    monkeypatch.setattr(anyface, "specs", {})
    monkeypatch.setattr(sys, "argv", [path.name])
    spec = importlib.util.spec_from_file_location(f"example_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ModuleNotFoundError as error:
        pytest.skip(f"{path.name} needs {error.name}")
    return module.anyface if hasattr(module, "anyface") else anyface


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.stem)
def test_every_example_starts_and_shows_help(path, monkeypatch, capsys):
    app = load(path, monkeypatch)
    names = [spec.cli_name for spec in app.specs.values()]
    assert names
    for words in [["--help"], *([[name, "--help"] for name in names] if len(names) > 1 else [])]:
        with pytest.raises(SystemExit) as stopped:
            app.run(words)
        assert stopped.value.code == 0
        assert "usage:" in capsys.readouterr().out


def test_the_unit_converter_converts(monkeypatch, capsys):
    path = next(path for path in EXAMPLES if path.stem == "unit_converter")
    load(path, monkeypatch).run(["1", "--source", "kilometre", "--target", "metre"])
    assert capsys.readouterr().out.strip() == "1 kilometre = 1000 metre"
