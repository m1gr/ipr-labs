from main import app


def test_increment_then_read(counter_file):
    client = app.test_client()

    increment = client.get("/increment")
    saved = client.get("/counter")

    assert increment.status_code == 200
    assert increment.get_json()["count"] == 1
    assert saved.status_code == 200
    assert saved.get_json()["count"] == 1
    assert counter_file.read_text(encoding="utf-8") == "1"
