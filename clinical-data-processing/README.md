# Clinical data processing

An offline Python exercise in turning synthetic FHIR-style documents and observations into structured data. It combines selected parts of my clinical note extraction and data engineering coursework. The public version uses generated examples, simplified patient inputs and new unit tests.

## Run

Use Python 3.10+ with pandas. From this directory in a virtual environment, run

    python -m pip install -r requirements.txt
    python demo.py
    python -m unittest -v

PyTorch is optional. If installed, the test suite also checks conversion to a float32 tensor. No model or predictions are included.

## What to look for

- **Documents** — Decode Base64 text attachments, skip invalid payloads and count decoded notes without displaying their contents.
- **Patient attributes** — Calculate age on a fixed date and encode four status categories. Unrecognized values leave all four indicators at zero.
- **Observations** — Match two LOINC codes and average repeat measurements per patient. Fill gaps using the mean of available patient averages. A missing column or an unexpected unit raises an error.

The demo produces one decoded note and a 3 × 7 table. For glucose, 90 and 110 average to 100 for demo-a. With demo-b at 120, the missing demo-c value becomes 110. This gives each person equal weight regardless of the number of observations.

## Scope

Use fabricated fixtures only. The example handles a limited subset of fields, assumes mg/dL and does not validate FHIR or anonymize records. The batch imputation illustrates a transformation. A predictive workflow should learn imputation parameters on its training set alone.
