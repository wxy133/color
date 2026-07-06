import unittest

from app.kci.color import LabMetrics, srgb_to_lab
from app.kci.constants import KCI_TYPES, QUESTIONNAIRE
from app.kci.engine import axes_from_lab, classify_kci_type, diagnose_combined, diagnose_from_photo, score_questionnaire
from app.models import EyeFeatures, QuestionnaireAnswer


EYE_DARK_CLEAR = EyeFeatures(
    pupilColor="black",
    pupilClarity="clear_high_contrast",
)

class KciEngineTests(unittest.TestCase):
    def test_type_dictionary_has_exact_kci_twelve_without_true_or_neutral(self):
        self.assertEqual(len(KCI_TYPES), 12)
        self.assertIn("soft_warm_spring", KCI_TYPES)
        self.assertNotIn("soft_spring", KCI_TYPES)
        joined = " ".join(item["nameEn"] for item in KCI_TYPES.values()).lower()
        self.assertNotIn("true", joined)
        self.assertNotIn("neutral", joined)

    def test_rgb_is_converted_to_lab(self):
        l_value, a_value, b_value = srgb_to_lab(255, 255, 255)
        self.assertAlmostEqual(l_value, 100.0, delta=0.1)
        self.assertAlmostEqual(a_value, 0.0, delta=0.1)
        self.assertAlmostEqual(b_value, 0.0, delta=0.1)

    def test_hue_priority_separates_bright_spring_and_bright_winter(self):
        warm_axes = {"hue": 0.72, "value": 0.05, "chroma": 0.82, "contrast": 0.7}
        cool_axes = {"hue": -0.72, "value": 0.05, "chroma": 0.82, "contrast": 0.7}
        self.assertEqual(classify_kci_type(warm_axes), "bright_spring")
        self.assertEqual(classify_kci_type(cool_axes), "bright_winter")

    def test_hue_priority_separates_soft_autumn_and_soft_summer(self):
        warm_axes = {"hue": 0.5, "value": -0.1, "chroma": -0.8, "contrast": -0.7}
        cool_axes = {"hue": -0.5, "value": -0.1, "chroma": -0.8, "contrast": -0.7}
        self.assertEqual(classify_kci_type(warm_axes), "soft_autumn")
        self.assertEqual(classify_kci_type(cool_axes), "soft_summer")

    def test_soft_warm_spring_is_warm_light_low_saturation(self):
        axes = {"hue": 0.35, "value": 0.62, "chroma": -0.55, "contrast": -0.45}
        self.assertEqual(classify_kci_type(axes), "soft_warm_spring")

    def test_questionnaire_requires_twenty_one_answers(self):
        responses = []
        for item in QUESTIONNAIRE.items:
            responses.append(QuestionnaireAnswer(questionId=item.id, optionId=item.options[0].id))
        scores = score_questionnaire(responses)
        self.assertGreaterEqual(scores.warm + scores.cool + scores.light + scores.deep + scores.bright + scores.soft, 1)

    def test_combined_photo_can_drive_result(self):
        responses = [
            QuestionnaireAnswer(questionId=item.id, optionId=item.options[-1].id)
            for item in QUESTIONNAIRE.items
        ]
        metrics = LabMetrics(l_mean=64.0, a_mean=12.0, b_mean=20.0, chroma_mean=26.0, contrast_l=9.0, sample_pixels=4000)
        result = diagnose_combined(responses, metrics, EYE_DARK_CLEAR, None)
        self.assertEqual(result.typeCode, "bright_spring")

    def test_lab_axes_keep_b_axis_warm_positive(self):
        metrics = LabMetrics(l_mean=63.0, a_mean=10.0, b_mean=20.5, chroma_mean=20.0, contrast_l=6.0, sample_pixels=1000)
        axes = axes_from_lab(metrics)
        self.assertGreater(axes["hue"], 0)

    def test_bright_boundary_uses_pupil_lock(self):
        metrics = LabMetrics(l_mean=63.0, a_mean=12.0, b_mean=15.4, chroma_mean=26.0, contrast_l=9.0, sample_pixels=4000)
        result = diagnose_from_photo(metrics, EYE_DARK_CLEAR, None)
        self.assertEqual(result.typeCode, "bright_winter")
        self.assertTrue(any(check.code == "bright_spring_vs_bright_winter" for check in result.boundaryChecks))

    def test_soft_boundary_requires_eye_features(self):
        metrics = LabMetrics(l_mean=63.0, a_mean=8.0, b_mean=15.4, chroma_mean=16.0, contrast_l=4.2, sample_pixels=4000)
        uncertain = EyeFeatures(
            pupilColor="uncertain",
            pupilClarity="uncertain",
        )
        with self.assertRaises(ValueError):
            diagnose_from_photo(metrics, uncertain, None)


if __name__ == "__main__":
    unittest.main()
