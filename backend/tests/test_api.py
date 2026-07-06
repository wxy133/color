import unittest
import base64
from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app


EYE_FEATURES = {
    "pupilColor": "black",
    "pupilClarity": "clear_high_contrast",
}


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_questionnaire_endpoint_returns_21_items(self):
        response = self.client.get("/api/v1/questionnaire")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["requiredAnswerCount"], 21)
        self.assertEqual(len(payload["items"]), 21)

    def test_kci_types_endpoint_returns_12_items(self):
        response = self.client.get("/api/v1/kci/types")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["system"], "KFP-KCI-12")
        self.assertEqual(len(payload["items"]), 12)
        self.assertIn("soft_warm_spring", {item["code"] for item in payload["items"]})

    def test_kci_type_detail_endpoint(self):
        response = self.client.get("/api/v1/kci/types/bright_winter")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["code"], "bright_winter")
        self.assertEqual(payload["family"], "cool")

    def test_questionnaire_diagnosis_endpoint_returns_kci_code(self):
        questionnaire = self.client.get("/api/v1/questionnaire").json()
        responses = [
            {"questionId": item["id"], "optionId": item["options"][0]["id"]}
            for item in questionnaire["items"]
        ]
        response = self.client.post(
            "/api/v1/diagnosis/questionnaire",
            json={"responses": responses, "eyeFeatures": EYE_FEATURES},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("typeCode", payload)
        self.assertNotIn("true", payload["typeName"].lower())
        self.assertNotIn("neutral", payload["typeName"].lower())

    def test_photo_diagnosis_endpoint_analyzes_lab_skin_metrics(self):
        image_base64 = self._skin_image_base64()
        response = self.client.post(
            "/api/v1/diagnosis/photo",
            json={
                "imageBase64": image_base64,
                "eyeFeatures": EYE_FEATURES,
                "rois": [
                    {"name": "forehead", "x": 0.25, "y": 0.20, "width": 0.50, "height": 0.20},
                    {"name": "left_jaw", "x": 0.20, "y": 0.62, "width": 0.24, "height": 0.20},
                    {"name": "right_jaw", "x": 0.56, "y": 0.62, "width": 0.24, "height": 0.20},
                ],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["source"], "photo")
        self.assertIsNotNone(payload["lab"])
        self.assertIn("eyeFeatureCalibration", payload)
        self.assertGreater(payload["lab"]["samplePixels"], 100)

    def test_combined_diagnosis_endpoint(self):
        questionnaire = self.client.get("/api/v1/questionnaire").json()
        responses = [
            {"questionId": item["id"], "optionId": item["options"][0]["id"]}
            for item in questionnaire["items"]
        ]
        response = self.client.post(
            "/api/v1/diagnosis/combined",
            json={
                "responses": responses,
                "imageBase64": self._skin_image_base64(),
                "eyeFeatures": EYE_FEATURES,
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload["source"], "combined")
        self.assertIn("typeCode", payload)
        self.assertIn("eyeFeatureCalibration", payload)

    def test_photo_file_endpoint_is_disabled_for_contract(self):
        response = self.client.post(
            "/api/v1/diagnosis/photo-file",
            files={"file": ("face.jpg", base64.b64decode(self._skin_image_base64().split(",", 1)[1]), "image/jpeg")},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("eyeFeatures", response.json()["detail"])

    def test_report_pdf_endpoint_returns_pdf(self):
        questionnaire = self.client.get("/api/v1/questionnaire").json()
        responses = [
            {"questionId": item["id"], "optionId": item["options"][0]["id"]}
            for item in questionnaire["items"]
        ]
        diagnosis = self.client.post(
            "/api/v1/diagnosis/questionnaire",
            json={"responses": responses, "eyeFeatures": EYE_FEATURES},
        ).json()
        response = self.client.post("/api/v1/reports/pdf", json={"result": diagnosis})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.headers["content-type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_frontend_contract_upload_start_and_result(self):
        image_bytes = self._skin_image_bytes()
        files = [
            ("photos", (f"face_{index}.jpg", image_bytes, "image/jpeg"))
            for index in range(3)
        ]
        upload = self.client.post("/api/upload", data={"user_id": "u_1"}, files=files)
        self.assertEqual(upload.status_code, 200, upload.text)
        upload_payload = upload.json()
        self.assertEqual(upload_payload["code"], 0)
        task_id = upload_payload["data"]["task_id"]
        self.assertEqual(upload_payload["data"]["uploaded_count"], 3)

        start = self.client.post(
            "/api/analysis/start",
            json={"task_id": task_id, "pupilColor": "black", "pupilClarity": "clear_high_contrast"},
        )
        self.assertEqual(start.status_code, 200, start.text)
        self.assertEqual(start.json()["data"]["status"], "processing")

        result = self.client.get("/api/analysis/result", params={"task_id": task_id})
        self.assertEqual(result.status_code, 200, result.text)
        payload = result.json()
        self.assertEqual(payload["code"], 0)
        self.assertEqual(payload["data"]["status"], "completed")
        self.assertIn(payload["data"]["result"]["skin_type"], self._canonical_kci_codes())
        self.assertIn("undertone_analysis", payload["data"]["result"])

    def test_frontend_contract_skin_types_and_legacy_alias(self):
        response = self.client.get("/api/skin-types")
        self.assertEqual(response.status_code, 200)
        types = response.json()["data"]["types"]
        self.assertEqual(len(types), 12)
        self.assertIn("soft_warm_spring", {item["id"] for item in types})
        self.assertNotIn("warm_spring", {item["id"] for item in types})

        detail = self.client.get("/api/skin-types/warm_spring")
        self.assertEqual(detail.status_code, 200)
        payload = detail.json()["data"]
        self.assertEqual(payload["requested_id"], "warm_spring")
        self.assertEqual(payload["canonical_id"], "light_spring")

    def test_frontend_contract_recommendations_accepts_aliases(self):
        response = self.client.get("/api/recommendations", params={"skin_type": "warm_spring"})
        self.assertEqual(response.status_code, 200)
        payload = response.json()["data"]
        self.assertEqual(payload["skin_type"], "light_spring")
        self.assertEqual(payload["requested_skin_type"], "warm_spring")
        self.assertIn("cosmetics", payload)
        self.assertIn("clothing", payload)

    def _skin_image_base64(self) -> str:
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed.")

        image = Image.new("RGB", (240, 240), (218, 172, 145))
        buffer = BytesIO()
        image.save(buffer, format="JPEG")
        return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")

    def _skin_image_bytes(self) -> bytes:
        return base64.b64decode(self._skin_image_base64().split(",", 1)[1])

    def _canonical_kci_codes(self) -> set[str]:
        response = self.client.get("/api/v1/kci/types")
        return {item["code"] for item in response.json()["items"]}


if __name__ == "__main__":
    unittest.main()
