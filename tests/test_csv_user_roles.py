"""Regression tests for optional roles in CSV user imports."""

from contextlib import nullcontext
from unittest.mock import Mock, call, patch

from falcon_toolkit.users.user_management import add_csv_users


def test_csv_import_only_assigns_roles_for_populated_cells(tmp_path):
    """Skip empty role cells and keep normal role assignment for other rows."""
    csv_path = tmp_path / "users.csv"
    csv_path.write_text(
        "first_name,last_name,email_address,roles\n"
        "Blank,User,blank@example.test,\n"
        "Missing,User,missing@example.test\n"
        "Space,User,space@example.test,   \n"
        'Ready,User,ready@example.test,"first_role,second_role"\n',
        encoding="utf-8",
    )
    client = Mock()
    client.users.describe_users.return_value = {}
    client.users.add_user.side_effect = [
        {"uuid": "blank"},
        {"uuid": "missing"},
        {"uuid": "space"},
        {"uuid": "ready"},
    ]

    with (
        patch(
            "falcon_toolkit.users.user_management.click_spinner.spinner", return_value=nullcontext()
        ),
        patch("falcon_toolkit.users.user_management._tabulate_users"),
    ):
        add_csv_users(client, str(csv_path))

    assert client.users.add_user.call_count == 4
    assert client.users.add_user_roles.call_args_list == [
        call("ready", ["first_role", "second_role"])
    ]
