import click
from typer.testing import CliRunner

import navigator.golden.cli as golden_cli


def test_generate_refuses_another_prefix_without_out(monkeypatch):
    def no_settings():
        raise AssertionError("the command went on to load the set")

    monkeypatch.setattr(golden_cli, "get_settings", no_settings)
    args = ["generate", "--prefix", "rc", "--n", "0", "--unanswerable", "0"]
    result = CliRunner().invoke(golden_cli.app, args)
    # Typer colours its errors on GitHub Actions, and the codes split "--out".
    assert result.exit_code == 2 and "--out" in click.unstyle(result.output)
