"""Business Rules - Validation Logic"""


def validate_workout_config(distance, rest_time, repetitions):
    """Validate: positive distance, non-negative rest, at least 1 repetition"""
    return distance > 0 and rest_time >= 0 and repetitions >= 1


def validate_runners(runners):
    """Validate: at least one runner, unique NFC/RFID tags"""
    if not runners:
        return False

    nfc_tags = []
    rfid_tags = []
    for r in runners:
        if isinstance(r, dict):
            nfc = r.get("nfc_tag_id")
            rfid = r.get("rfid_tag_id")
        else:
            nfc = getattr(r, "nfc_tag_id", None)
            rfid = getattr(r, "rfid_tag_id", None)
        if nfc:
            nfc_tags.append(nfc)
        if rfid:
            rfid_tags.append(rfid)

    if len(nfc_tags) != len(set(nfc_tags)):
        return False
    if len(rfid_tags) != len(set(rfid_tags)):
        return False

    return True
