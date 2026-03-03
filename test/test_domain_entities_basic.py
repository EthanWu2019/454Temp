from domain.entities import Runner

def test_runner_initialization_sets_fields():
    r = Runner(
        first_name="Otto",
        last_name="Ma",
        nfc_tag_id="NFC123",
        rfid_tag_id="RFID123",
        email="otto@example.com",
    )
    assert r.first_name == "Otto"
    assert r.last_name == "Ma"
    assert r.name == "Otto Ma"
    assert r.nfc_tag_id == "NFC123"
    assert r.rfid_tag_id == "RFID123"
    assert r.email == "otto@example.com"

def test_runner_name_strips_whitespace_when_last_name_empty():
    r = Runner(
        first_name="Otto",
        last_name="",
        nfc_tag_id="NFC123",
        rfid_tag_id="RFID123",
    )
    assert r.name == "Otto"