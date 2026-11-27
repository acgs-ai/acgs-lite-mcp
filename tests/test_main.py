from __future__ import annotations

import pytest
from acgs_lite.constitution import Constitution
from acgs_lite.integrations import mcp_server

from acgs_lite_mcp import __main__ as entry


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    recorded: list[object] = []
    monkeypatch.setattr(mcp_server, "run_mcp_server", lambda c=None, **_: recorded.append(c))
    return recorded


def test_help_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        entry.main(["--help"])
    assert exc.value.code == 0
    assert "--constitution" in capsys.readouterr().out


def test_no_args_uses_default_constitution(calls: list[object]) -> None:
    assert entry.main([]) == 0
    assert calls == [None]


def test_constitution_flag_loads_yaml(
    calls: list[object], monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    sentinel = object()
    seen: list[str] = []

    def fake_from_yaml(path: str) -> object:
        seen.append(path)
        return sentinel

    monkeypatch.setattr(Constitution, "from_yaml", staticmethod(fake_from_yaml))
    path = str(tmp_path / "rules.yaml")
    assert entry.main(["--constitution", path]) == 0
    assert seen == [path]
    assert calls == [sentinel]


def test_missing_constitution_fails_without_stdout(
    calls: list[object], capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    rc = entry.main(["--constitution", str(tmp_path / "missing.yaml")])
    out, err = capsys.readouterr()
    assert rc == 2
    assert out == ""
    assert "cannot load constitution" in err
    assert calls == []


def test_malformed_yaml_fails_without_stdout(
    calls: list[object], capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("rules: [unclosed\n")
    rc = entry.main(["--constitution", str(bad)])
    out, err = capsys.readouterr()
    assert rc == 2
    assert out == ""
    assert "cannot load constitution" in err
    assert calls == []


@pytest.mark.parametrize(
    ("content", "needle"),
    [
        pytest.param("rules:\n  - foo: bar\n", "missing required key 'id'", id="rule-missing-id"),
        pytest.param("- a\n- b\n", "mapping", id="top-level-list"),
        pytest.param("hello\n", "mapping", id="top-level-scalar"),
        pytest.param("", "mapping", id="empty-file"),
        pytest.param(
            "rules:\n  - id: R1\n    text: t\n    condition: 5\n", "not iterable", id="type-error"
        ),
        pytest.param(
            "rules:\n  - id: [1]\n    text: t\n", "valid string", id="pydantic-validation"
        ),
    ],
)
def test_invalid_constitution_fails_cleanly(
    calls: list[object],
    capsys: pytest.CaptureFixture[str],
    tmp_path,
    content: str,
    needle: str,
) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text(content)
    rc = entry.main(["--constitution", str(bad)])
    out, err = capsys.readouterr()
    assert rc == 2
    assert out == ""
    assert err.startswith("acgs-lite-mcp: cannot load constitution: ")
    assert needle in err
    assert err.count("\n") == 1
    assert "Traceback" not in err
    assert calls == []


def test_nonexistent_path_message(
    calls: list[object], capsys: pytest.CaptureFixture[str], tmp_path
) -> None:
    missing = tmp_path / "nope" / "rules.yaml"
    rc = entry.main(["--constitution", str(missing)])
    out, err = capsys.readouterr()
    assert rc == 2
    assert out == ""
    assert "not found" in err and str(missing) in err
    assert err.count("\n") == 1
    assert calls == []


def test_unknown_flag_rejected() -> None:
    with pytest.raises(SystemExit) as exc:
        entry.main(["--bogus"])
    assert exc.value.code == 2
