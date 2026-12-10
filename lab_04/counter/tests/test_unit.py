import pytest

from main import file_error, increment_count, read_count


def test_read_missing_counter(counter_file):
    assert read_count() == 0


def test_read_saved_counter(counter_file):
    counter_file.write_text("4", encoding="utf-8")

    assert read_count() == 4


def test_increment_saves_value(counter_file):
    counter_file.write_text("4", encoding="utf-8")

    assert increment_count() == 5
    assert counter_file.read_text(encoding="utf-8") == "5"


def test_write_error(counter_file):
    counter_file.write_text("4", encoding="utf-8")
    # Запись во временный файл не удастся, если по этому пути лежит папка.
    counter_file.with_suffix(".tmp").mkdir()

    with pytest.raises(OSError) as error:
        increment_count()

    assert file_error(error.value) == ({"error": "Ошибка файла счётчика"}, 500)
    assert read_count() == 4
