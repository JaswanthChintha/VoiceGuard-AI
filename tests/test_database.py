
import sqlite3

from src.database.db import initialize_database, get_connection


def test_database_tables_are_created():
    initialize_database()

    connection = get_connection()

    tables = connection.execute(
        """
        SELECT name FROM sqlite_master
        WHERE type = 'table'
        """
    ).fetchall()

    table_names = {row["name"] for row in tables}

    connection.close()

    assert "conversations" in table_names
    assert "violations" in table_names


def test_conversations_table_has_required_columns():
    initialize_database()

    connection = get_connection()

    columns = connection.execute(
        "PRAGMA table_info(conversations)"
    ).fetchall()

    column_names = {row["name"] for row in columns}

    connection.close()

    assert "conversation_id" in column_names
    assert "transcript" in column_names
    assert "status" in column_names
    assert "violation_count" in column_names
    assert "created_at" in column_names


def test_violations_table_has_required_columns():
    initialize_database()

    connection = get_connection()

    columns = connection.execute(
        "PRAGMA table_info(violations)"
    ).fetchall()

    column_names = {row["name"] for row in columns}

    connection.close()

    assert "conversation_id" in column_names
    assert "rule_id" in column_names
    assert "category" in column_names
    assert "severity" in column_names
    assert "evidence" in column_names
