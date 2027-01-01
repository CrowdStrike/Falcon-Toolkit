"""Regression tests for host-search export argument validation."""

from unittest.mock import Mock, patch

import pytest
from click.testing import CliRunner

from falcon_toolkit.hosts.cli import cli_host_search


@pytest.mark.parametrize("filename", ["results.txt", "missing/results.csv"])
def test_invalid_export_path_fails_before_authentication(tmp_path, filename):
    """Reject both wrong extensions and nonexistent parent directories."""
    destination = str(tmp_path / filename)
    instance = Mock()
    with (
        patch("falcon_toolkit.hosts.cli.get_instance", return_value=instance),
        patch("falcon_toolkit.hosts.cli.parse_cli_filters"),
        patch("falcon_toolkit.hosts.cli.host_search_cmd") as search,
    ):
        result = CliRunner().invoke(cli_host_search, ["--export", destination])

    assert result.exit_code == 2
    assert "--export" in result.output
    instance.auth_backend.authenticate.assert_not_called()
    search.assert_not_called()


def test_valid_export_path_dispatches_search(tmp_path):
    """Keep the existing search flow for a valid destination."""
    destination = str(tmp_path / "results.csv")
    instance = Mock()
    with (
        patch("falcon_toolkit.hosts.cli.get_instance", return_value=instance),
        patch("falcon_toolkit.hosts.cli.parse_cli_filters") as filters,
        patch("falcon_toolkit.hosts.cli.host_search_cmd") as search,
    ):
        result = CliRunner().invoke(cli_host_search, ["--export", destination])

    assert result.exit_code == 0, result.output
    instance.auth_backend.authenticate.assert_called_once()
    search.assert_called_once_with(
        instance.auth_backend.authenticate.return_value,
        filters.return_value,
        None,
        destination,
    )
