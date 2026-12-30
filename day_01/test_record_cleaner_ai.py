import pytest
from record_cleaner import clean_record


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        (
            {"id": " 101 ", "name": " Ada Lovelace "},
            {"id": "101", "name": "Ada Lovelace"},
        ),
        (
            {"id": "\t42\n", "name": "\tGrace Hopper\n"},
            {"id": "42", "name": "Grace Hopper"},
        ),
    ],
    ids=["spaces-around-values", "tabs-and-newlines"],
)
def test_clean_record_trims_string_fields(record, expected):
    # Arrange

    # Act
    result = clean_record(record)

    # Assert
    assert result == expected


@pytest.mark.parametrize(
    ("date", "expected_date"),
    [
        ("30-12-2026", "2026-12-30"),
        ("29-02-2024", "2024-02-29"),
        (" 01-01-2000 ", "2000-01-01"),
    ],
    ids=["ordinary-date", "leap-day", "padded-date"],
)
def test_clean_record_normalizes_date(date, expected_date):
    # Arrange
    record = {"id": "1", "name": "Ada", "date": date}

    # Act
    result = clean_record(record)

    # Assert
    assert result["date"] == expected_date


def test_clean_record_allows_missing_optional_date():
    # Arrange
    record = {"id": "1", "name": "Ada"}

    # Act
    result = clean_record(record)

    # Assert
    assert result == {"id": "1", "name": "Ada"}
    assert "date" not in result


@pytest.mark.parametrize(
    "invalid_id",
    [None, "", "   ", "\t\n"],
    ids=["null", "empty", "spaces", "tabs-and-newlines"],
)
def test_clean_record_rejects_invalid_id_values(invalid_id):
    # Arrange
    record = {"id": invalid_id, "name": "Ada"}

    # Act and Assert
    with pytest.raises(ValueError):
        clean_record(record)


def test_clean_record_rejects_missing_id():
    # Arrange
    record = {"name": "Ada"}

    # Act and Assert
    with pytest.raises(ValueError):
        clean_record(record)