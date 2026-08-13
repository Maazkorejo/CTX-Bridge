from pathlib import Path
from click.testing import CliRunner
from ctx_tool.cli import cli


def test_cli_init_and_status(tmp_path: Path):
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path):
        # Init
        result = runner.invoke(cli, ["init", "--name", "my-test-proj"])
        assert result.exit_code == 0
        assert "Context tracking initialized" in result.output
        assert Path(".ctx").is_dir()
        assert Path(".ctx/config.json").exists()

        # Log
        result_log = runner.invoke(cli, ["log", "First test log entry"])
        assert result_log.exit_code == 0
        assert "Logged:" in result_log.output

        # Status
        result_status = runner.invoke(cli, ["status"])
        assert result_status.exit_code == 0
        assert "my-test-proj" in result_status.output

        # Export (stdout mode)
        result_export = runner.invoke(cli, ["export", "--stdout", "--no-clipboard"])
        assert result_export.exit_code == 0
        assert "Context Handoff — my-test-proj" in result_export.output
        assert "First test log entry" in result_export.output

        # Reset
        result_reset = runner.invoke(cli, ["reset"], input="y\n")
        assert result_reset.exit_code == 0
        assert "reset successfully" in result_reset.output


def test_cli_chat_command():
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "chat",
            "--goal",
            "Build Web Scraper",
            "--code",
            "import requests",
            "--task",
            "Parse HTML",
            "--stdout",
        ],
    )
    assert result.exit_code == 0
    assert "Web Chat Session Handoff" in result.output
    assert "Build Web Scraper" in result.output
    assert "import requests" in result.output
    assert "Parse HTML" in result.output

