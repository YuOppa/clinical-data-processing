from base64 import b64encode
from datetime import date

from clinical import features, notes

AS_OF = date(2025, 1, 1)
PEOPLE = [
    {"id": "demo-a", "birthDate": "1990-01-02", "status": "Married"},
    {"id": "demo-b", "birthDate": "1980-01-01", "status": "Divorced"},
    {"id": "demo-c", "birthDate": "2000-01-01", "status": "Never Married"},
]


def observation(key, code, value):
    return {
        "resourceType": "Observation",
        "subject": {"reference": "Patient/" + key},
        "code": {"coding": [{"system": "http://loinc.org", "code": code}]},
        "valueQuantity": {"value": value, "unit": "mg/dL"},
    }


SAMPLES = [
    observation("demo-a", "2339-0", 90),
    observation("demo-a", "2339-0", 110),
    observation("demo-b", "2339-0", 120),
    observation("demo-a", "2571-8", 130),
    observation("demo-c", "2571-8", 150),
]


def document(payload):
    attachment = {"contentType": "text/plain; charset=utf-8", "data": payload}
    return {"resource": {"resourceType": "DocumentReference",
                         "content": [{"attachment": attachment}]}}


if __name__ == "__main__":
    bundle = {"entry": [document(b64encode(b"Sample text").decode("ascii"))]}
    print("Decoded documents:", len(list(notes(bundle))))
    print(features(PEOPLE, SAMPLES, AS_OF).to_string())
