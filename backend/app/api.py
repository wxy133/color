import base64
import binascii
from io import BytesIO
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.kci.color import image_bytes_to_lab_metrics
from app.kci.constants import KCI_TYPES, QUESTIONNAIRE
from app.kci.engine import diagnose_combined, diagnose_from_photo, diagnose_from_questionnaire
from app.kci.report import build_pdf_report
from app.models import (
    CombinedDiagnosisRequest,
    DiagnosisResult,
    NormalizedRoi,
    PhotoDiagnosisRequest,
    QuestionnaireDiagnosisRequest,
    ReportRequest,
)


router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "system": "kfp-kci-12", "frontend": "external"}


@router.get("/kci/types")
def list_kci_types() -> dict:
    return {
        "system": "KFP-KCI-12",
        "forbiddenNaming": ["True Spring", "True Autumn", "Neutral"],
        "items": list(KCI_TYPES.values()),
    }


@router.get("/kci/types/{code}")
def get_kci_type(code: str) -> dict:
    color_type = KCI_TYPES.get(code)
    if not color_type:
        raise HTTPException(status_code=404, detail="Unknown KCI type code.")
    return color_type


@router.get("/questionnaire")
def get_questionnaire() -> dict:
    return QUESTIONNAIRE.public_payload()


@router.post("/diagnosis/questionnaire", response_model=DiagnosisResult)
def post_questionnaire_diagnosis(payload: QuestionnaireDiagnosisRequest) -> DiagnosisResult:
    try:
        return diagnose_from_questionnaire(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/diagnosis/photo", response_model=DiagnosisResult)
def post_photo_diagnosis(payload: PhotoDiagnosisRequest) -> DiagnosisResult:
    try:
        image_bytes = _decode_base64_image(payload.imageBase64)
        metrics = image_bytes_to_lab_metrics(image_bytes, _normalized_rois(payload.rois))
        return diagnose_from_photo(metrics, payload.eyeFeatures, payload.secondaryChecks)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/diagnosis/photo-file", response_model=DiagnosisResult)
async def post_photo_file_diagnosis(
    file: Annotated[UploadFile, File(description="Bare-face photo under D65 6500K-like natural light.")],
) -> DiagnosisResult:
    raise HTTPException(
        status_code=400,
        detail="photo-file endpoint is disabled for final diagnosis because pupil color and pupil clarity are required. Use /diagnosis/photo with imageBase64 and eyeFeatures.",
    )


@router.post("/diagnosis/combined", response_model=DiagnosisResult)
def post_combined_diagnosis(payload: CombinedDiagnosisRequest) -> DiagnosisResult:
    metrics = None
    if payload.imageBase64:
        try:
            image_bytes = _decode_base64_image(payload.imageBase64)
            metrics = image_bytes_to_lab_metrics(image_bytes, _normalized_rois(payload.rois))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    try:
        return diagnose_combined(payload.responses, metrics, payload.eyeFeatures, payload.secondaryChecks)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/reports/pdf")
def post_pdf_report(payload: ReportRequest) -> StreamingResponse:
    try:
        pdf_bytes = build_pdf_report(payload.result)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="kfp-kci-report.pdf"'},
    )


def _decode_base64_image(value: str) -> bytes:
    if not value:
        raise ValueError("imageBase64 is required.")
    encoded = value.split(",", 1)[1] if "," in value and value.startswith("data:") else value
    try:
        return base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("imageBase64 must be valid base64 image data.") from exc


def _normalized_rois(rois: list[NormalizedRoi] | None) -> list[tuple[float, float, float, float]] | None:
    if not rois:
        return None
    return [(roi.x, roi.y, roi.width, roi.height) for roi in rois]
