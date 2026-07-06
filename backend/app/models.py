from typing import Any, Literal

from pydantic import BaseModel, Field


class QuestionnaireAnswer(BaseModel):
    questionId: str = Field(..., examples=["q01"])
    optionId: str = Field(..., examples=["warm"])


class SecondaryChecks(BaseModel):
    coolWarmCheck: Literal["warm_yellow", "cool_pink_blue", "uncertain"] | None = None
    yellowBlueBaseCheck: Literal["yellow_clear", "blue_pink_clear", "uncertain"] | None = None


class EyeFeatures(BaseModel):
    pupilColor: Literal[
        "black",
        "dark_brown",
        "medium_brown",
        "light_brown",
        "gray_brown",
        "uncertain",
    ] = Field(..., description="Original pupil/iris color from the face/eye photo, without color contacts.")
    pupilClarity: Literal[
        "clear_high_contrast",
        "medium",
        "soft_muddy",
        "uncertain",
    ] = Field(..., description="Pupil clarity and black-white eye contrast level from the face/eye photo.")


class NormalizedRoi(BaseModel):
    name: Literal["forehead", "left_jaw", "right_jaw", "jaw", "custom"] = "custom"
    x: float = Field(..., ge=0, le=1, description="Left coordinate as image-width ratio.")
    y: float = Field(..., ge=0, le=1, description="Top coordinate as image-height ratio.")
    width: float = Field(..., gt=0, le=1, description="ROI width as image-width ratio.")
    height: float = Field(..., gt=0, le=1, description="ROI height as image-height ratio.")


class QuestionnaireDiagnosisRequest(BaseModel):
    responses: list[QuestionnaireAnswer] = Field(..., min_length=21, max_length=21)
    eyeFeatures: EyeFeatures
    secondaryChecks: SecondaryChecks | None = None


class PhotoDiagnosisRequest(BaseModel):
    imageBase64: str
    eyeFeatures: EyeFeatures
    rois: list[NormalizedRoi] | None = Field(
        default=None,
        description="Optional frontend-detected skin ROIs. If omitted, backend samples fixed forehead + left/right jaw ROIs.",
    )
    secondaryChecks: SecondaryChecks | None = None


class CombinedDiagnosisRequest(BaseModel):
    responses: list[QuestionnaireAnswer] = Field(..., min_length=21, max_length=21)
    eyeFeatures: EyeFeatures
    imageBase64: str | None = None
    rois: list[NormalizedRoi] | None = None
    secondaryChecks: SecondaryChecks | None = None


class AxisScores(BaseModel):
    hueWarmCool: float
    valueLightDeep: float
    chromaBrightSoft: float
    contrastHighLow: float


class LabMetricsPayload(BaseModel):
    lMean: float
    aMean: float
    bMean: float
    chromaMean: float
    contrastL: float
    samplePixels: int


class BoundaryCheckPayload(BaseModel):
    code: str
    required: bool
    reason: str
    options: list[str]


class DiagnosisResult(BaseModel):
    typeCode: str
    typeName: str
    family: Literal["warm", "cool"]
    confidence: float
    source: Literal["questionnaire", "photo", "combined"]
    axisScores: AxisScores
    dimensions: dict[str, str]
    lab: LabMetricsPayload | None = None
    eyeFeatureCalibration: dict[str, Any]
    boundaryChecks: list[BoundaryCheckPayload] = []
    typeProfile: dict[str, Any]
    trace: dict[str, Any]


class ReportRequest(BaseModel):
    result: DiagnosisResult
