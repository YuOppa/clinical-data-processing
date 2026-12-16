"""Offline teaching example for fabricated FHIR-style resources only."""
from base64 import b64decode
from datetime import date
from binascii import Error

import pandas as pd

STATUS = ["Divorced", "Married", "Widowed", "Never Married"]
LABS = {"2339-0": "glucose", "2571-8": "triglycerides"}
FEATURES = ["age", *STATUS, *LABS.values()]


def notes(bundle):
    """Yield decoded text without printing it or retaining author identifiers."""
    for entry in bundle.get("entry", []):
        resource = entry.get("resource", {})
        if resource.get("resourceType") != "DocumentReference":
            continue
        for item in resource.get("content", []):
            attachment = item.get("attachment", {})
            mime = attachment.get("contentType", "").split(";")[0].strip().lower()
            if mime != "text/plain" or not attachment.get("data"):
                continue
            try:
                text = b64decode(attachment["data"], validate=True).decode("utf-8").strip()
            except (Error, UnicodeError, TypeError):
                continue
            if text and text.casefold() != "none":
                yield text


def age_at(birth, as_of):
    born = date.fromisoformat(birth)
    if born > as_of:
        raise ValueError("Birth date is after reference date")
    return as_of.year - born.year - ((as_of.month, as_of.day) < (born.month, born.day))


def features(patients, observations, as_of):
    """Build one row per unique synthetic ID. Expect mg/dL throughout."""
    frame = pd.DataFrame(patients).set_index("id", verify_integrity=True)
    frame["age"] = frame["birthDate"].map(lambda b: age_at(b, as_of))
    flags = pd.get_dummies(frame["status"], dtype=int).reindex(columns=STATUS, fill_value=0)
    frame = frame.join(flags)
    rows = []
    for obs in observations:
        if obs.get("resourceType") != "Observation":
            continue
        reference = obs.get("subject", {}).get("reference", "")
        if not reference.startswith("Patient/"):
            continue
        quantity = obs.get("valueQuantity", {})
        for item in obs.get("code", {}).get("coding", []):
            code = item.get("code")
            if code in LABS and item.get("system") == "http://loinc.org":
                if quantity.get("unit") != "mg/dL":
                    raise ValueError("Expected mg/dL")
                rows.append((reference[8:], LABS[code], quantity.get("value")))
                break
    samples = pd.DataFrame(rows, columns=["id", "lab", "value"])
    samples["value"] = pd.to_numeric(samples["value"], errors="coerce")
    for col in LABS.values():
        means = samples.loc[samples.lab == col].groupby("id")["value"].mean()
        aligned = means.reindex(frame.index)
        if aligned.isna().all():
            raise ValueError("No usable data for " + col)
        frame[col] = aligned.fillna(aligned.mean()).round(2)
    return frame[FEATURES]


def to_tensor(frame):
    """Optional PyTorch adapter. Keep the column order fixed."""
    import torch
    return torch.tensor(frame[FEATURES].to_numpy(dtype="float32"), dtype=torch.float32)
