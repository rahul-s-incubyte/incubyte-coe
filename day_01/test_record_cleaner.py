from record_cleaner import clean_record
import pytest
def test_trim_whitespace():
    record = {
        "id": "101 ",
        "name": " John Doe "
    }

    result = clean_record(record)

    assert result == {
        "id": "101",
        "name": "John Doe"
    }

def test_normalize_date():
    record = {
            "id": "101 ",
            "name": " John Doe ",
            "date": "30-12-2026"
        }

    result = clean_record(record)

    assert result["date"] == "2026-12-30"


def test_missing_id():
    record = {
        "name":"John Doe"
    }

    with pytest.raises(ValueError):
        clean_record(record)

@pytest.mark.parametrize("invalid_id", [None, "", "   "])
def test_invalid_id(invalid_id):
    # Arrange
    record = {
        "id": invalid_id,
        "name": "John Doe"
    }

    # Act and Assert
    with pytest.raises(ValueError):
        clean_record(record)