import unittest
from importlib.util import find_spec

from clinical import age_at, features, notes, to_tensor
from demo import AS_OF, PEOPLE, SAMPLES, document, observation


class PipelineTests(unittest.TestCase):
    def test_text(self):
        bundle = {"entry": [document("SGVsbG8="), document("%%%"), document("Tm9uZQ=="), {}]}
        self.assertEqual(list(notes(bundle)), ["Hello"])

    def test_birthdays(self):
        self.assertEqual(age_at("1990-01-02", AS_OF), 34)
        self.assertEqual(age_at("1990-01-01", AS_OF), 35)

    def test_patient_means(self):
        x = features(PEOPLE, SAMPLES, AS_OF)
        self.assertEqual(x.shape, (3, 7))
        self.assertEqual(x.glucose.tolist(), [100, 120, 110])
        self.assertEqual(x.triglycerides.tolist(), [130, 140, 150])
        self.assertEqual(x.Widowed.sum(), 0)

    def test_missing_column(self):
        with self.assertRaises(ValueError):
            features(PEOPLE, [], AS_OF)

    def test_units(self):
        extra = observation("demo-a", "2339-0", 5)
        extra["valueQuantity"]["unit"] = "mmol/L"
        with self.assertRaises(ValueError):
            features(PEOPLE, SAMPLES + [extra], AS_OF)

    @unittest.skipUnless(find_spec("torch"), "Optional PyTorch adapter")
    def test_tensor(self):
        self.assertEqual(tuple(to_tensor(features(PEOPLE, SAMPLES, AS_OF)).shape), (3, 7))


if __name__ == "__main__":
    unittest.main()
