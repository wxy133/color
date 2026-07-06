from dataclasses import dataclass
from typing import Any

from app.kci.color import LabMetrics
from app.kci.constants import DEFAULT_THRESHOLDS, KCI_TYPES, QUESTIONNAIRE
from app.models import (
    AxisScores,
    BoundaryCheckPayload,
    DiagnosisResult,
    EyeFeatures,
    LabMetricsPayload,
    QuestionnaireAnswer,
    QuestionnaireDiagnosisRequest,
    SecondaryChecks,
)


# 分型依据：KFP 10-2019-0081876发明专利，面部LAB+瞳色判定体系
# 采样规范：面部多点取均值，瞳色辅助校准，躯干皮肤不参与运算
# 肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
# 色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
# 判定优先级：面部冷暖(b轴) → 面部明度(L) → 饱和度/对比度 → 瞳色二次校验锁定12亚型


@dataclass(frozen=True)
class ScoreBundle:
    warm: float = 0.0
    cool: float = 0.0
    light: float = 0.0
    deep: float = 0.0
    bright: float = 0.0
    soft: float = 0.0
    contrast_high: float = 0.0
    contrast_low: float = 0.0

    def signed_axes(self) -> dict[str, float]:
        return {
            "hue": _signed(self.warm, self.cool),
            "value": _signed(self.light, self.deep),
            "chroma": _signed(self.bright, self.soft),
            "contrast": _signed(self.contrast_high, self.contrast_low),
        }


def diagnose_from_questionnaire(payload: QuestionnaireDiagnosisRequest) -> DiagnosisResult:
    score_bundle = score_questionnaire(payload.responses)
    axes = score_bundle.signed_axes()
    return _build_result(
        source="questionnaire",
        questionnaire_axes=axes,
        photo_axes=None,
        lab=None,
        eye_features=payload.eyeFeatures,
        secondary_checks=payload.secondaryChecks,
        trace_extra={"questionnaireRaw": score_bundle.__dict__},
    )


def diagnose_from_photo(
    metrics: LabMetrics,
    eye_features: EyeFeatures,
    secondary_checks: SecondaryChecks | None,
) -> DiagnosisResult:
    photo_axes = axes_from_lab(metrics)
    return _build_result(
        source="photo",
        questionnaire_axes=None,
        photo_axes=photo_axes,
        lab=metrics,
        eye_features=eye_features,
        secondary_checks=secondary_checks,
        trace_extra={"photoThresholds": DEFAULT_THRESHOLDS},
    )


def diagnose_combined(
    responses: list[QuestionnaireAnswer],
    metrics: LabMetrics | None,
    eye_features: EyeFeatures,
    secondary_checks: SecondaryChecks | None,
) -> DiagnosisResult:
    score_bundle = score_questionnaire(responses)
    questionnaire_axes = score_bundle.signed_axes()
    photo_axes = axes_from_lab(metrics) if metrics else None
    return _build_result(
        source="combined",
        questionnaire_axes=questionnaire_axes,
        photo_axes=photo_axes,
        lab=metrics,
        eye_features=eye_features,
        secondary_checks=secondary_checks,
        trace_extra={
            "questionnaireRaw": score_bundle.__dict__,
            "photoThresholds": DEFAULT_THRESHOLDS if metrics else None,
        },
    )


def score_questionnaire(responses: list[QuestionnaireAnswer]) -> ScoreBundle:
    if len(responses) != len(QUESTIONNAIRE.items):
        raise ValueError(f"Questionnaire requires exactly {len(QUESTIONNAIRE.items)} answers.")

    seen: set[str] = set()
    totals: dict[str, float] = {
        "warm": 0.0,
        "cool": 0.0,
        "light": 0.0,
        "deep": 0.0,
        "bright": 0.0,
        "soft": 0.0,
        "contrast_high": 0.0,
        "contrast_low": 0.0,
    }
    for answer in responses:
        if answer.questionId in seen:
            raise ValueError(f"Duplicate answer for {answer.questionId}.")
        seen.add(answer.questionId)
        item = QUESTIONNAIRE.by_id.get(answer.questionId)
        if item is None:
            raise ValueError(f"Unknown questionId: {answer.questionId}.")
        option = next((candidate for candidate in item.options if candidate.id == answer.optionId), None)
        if option is None:
            raise ValueError(f"Unknown optionId {answer.optionId} for {answer.questionId}.")
        for key, value in option.scores.items():
            totals[key] = totals.get(key, 0.0) + value

    missing = sorted(set(QUESTIONNAIRE.by_id) - seen)
    if missing:
        raise ValueError(f"Missing answers: {', '.join(missing)}.")
    return ScoreBundle(**totals)


def axes_from_lab(metrics: LabMetrics) -> dict[str, float]:
    thresholds = DEFAULT_THRESHOLDS
    return {
        "hue": _clamp((metrics.b_mean - thresholds["lab_b_center"]) / thresholds["lab_b_band"]),
        "value": _clamp((metrics.l_mean - thresholds["lab_l_center"]) / thresholds["lab_l_band"]),
        "chroma": _clamp((metrics.chroma_mean - thresholds["chroma_center"]) / thresholds["chroma_band"]),
        "contrast": _clamp((metrics.contrast_l - thresholds["contrast_l_center"]) / thresholds["contrast_l_band"]),
    }


def classify_kci_type(axes: dict[str, float]) -> str:
    """Classify into KFP-KCI 12 codes after three-factor calibration.

    Branch order must remain:
    face b* warm/cool -> face L* value -> chroma/contrast -> eye lock.
    """
    thresholds = DEFAULT_THRESHOLDS
    hue = axes["hue"]
    value = axes["value"]
    chroma = axes["chroma"]
    contrast = axes["contrast"]
    saturation_contrast = _saturation_contrast(axes)

    is_light = value >= thresholds["light_cutoff"]
    is_deep = value <= thresholds["deep_cutoff"]
    is_high_saturation = chroma >= thresholds["high_saturation_cutoff"]
    is_low_saturation = chroma <= thresholds["low_saturation_cutoff"]
    is_lowest_saturation = chroma <= thresholds["lowest_saturation_cutoff"]
    is_high_contrast = contrast >= thresholds["high_contrast_cutoff"]
    is_low_contrast = contrast <= thresholds["low_contrast_cutoff"]
    is_extreme_contrast = contrast >= thresholds["extreme_contrast_cutoff"]

    if hue >= 0:
        if is_light:
            if is_high_saturation and is_high_contrast:
                return "bright_spring"
            if is_low_saturation or is_low_contrast:
                return "soft_warm_spring"
            return "light_spring"

        if is_lowest_saturation or (is_low_saturation and is_low_contrast):
            return "soft_autumn"
        if is_low_saturation and not is_deep:
            return "light_autumn"
        if is_deep and (is_high_saturation or saturation_contrast >= 0):
            return "deep_autumn"
        if is_high_saturation and is_high_contrast:
            return "bright_spring"
        return "soft_autumn"

    if is_deep and is_extreme_contrast:
        return "deep_winter"
    if is_high_saturation and is_high_contrast:
        return "bright_winter"
    if is_lowest_saturation or (is_low_saturation and is_low_contrast):
        return "soft_summer"
    if is_light and not is_high_contrast:
        return "light_summer"
    if contrast < thresholds["high_contrast_cutoff"]:
        return "cool_summer"
    if hue <= thresholds["extreme_cool_cutoff"] and not is_low_saturation:
        return "cool_winter"
    if is_deep:
        return "deep_winter"
    return "cool_winter"


def eye_feature_axes(features: EyeFeatures) -> dict[str, Any]:
    """Map pupil observations to secondary calibration axes.

    Pupil color/clarity calibrates eye contrast and clear-vs-muddy quality.
    Only face and eye inputs are used for classification.
    """
    axes = {"hue": 0.0, "value": 0.0, "chroma": 0.0, "contrast": 0.0}

    pupil_color_map = {
        "black": {"value": -0.08, "contrast": 0.20, "chroma": 0.08, "hue": -0.02},
        "dark_brown": {"value": -0.04, "contrast": 0.12, "chroma": 0.04, "hue": 0.03},
        "medium_brown": {"value": 0.02, "contrast": -0.05, "chroma": -0.02, "hue": 0.05},
        "light_brown": {"value": 0.12, "contrast": -0.16, "chroma": -0.06, "hue": 0.08},
        "gray_brown": {"value": 0.02, "contrast": -0.08, "chroma": -0.08, "hue": -0.06},
        "uncertain": {},
    }
    pupil_clarity_map = {
        "clear_high_contrast": {"contrast": 0.28, "chroma": 0.16},
        "medium": {"contrast": 0.0, "chroma": 0.0},
        "soft_muddy": {"contrast": -0.25, "chroma": -0.22},
        "uncertain": {},
    }
    for partial in (pupil_color_map[features.pupilColor], pupil_clarity_map[features.pupilClarity]):
        for key, value in partial.items():
            axes[key] += value

    return {
        "axes": {key: _clamp(value) for key, value in axes.items()},
        "inputs": features.model_dump(),
        "notes": [
            "pupilColor/pupilClarity calibrate eye contrast and clear-muddy quality",
            "only face and eye inputs are used for classification",
        ],
    }


def _build_result(
    source: str,
    questionnaire_axes: dict[str, float] | None,
    photo_axes: dict[str, float] | None,
    lab: LabMetrics | None,
    eye_features: EyeFeatures,
    secondary_checks: SecondaryChecks | None,
    trace_extra: dict[str, Any],
) -> DiagnosisResult:
    base_axes = _fuse_axes(questionnaire_axes, photo_axes)
    boundary_context = _boundary_context(base_axes)
    _validate_eye_features_for_boundary(boundary_context, eye_features)

    calibration = eye_feature_axes(eye_features)
    calibrated_axes = _apply_eye_calibration(base_axes, calibration)
    calibrated_axes = _apply_secondary_checks(calibrated_axes, secondary_checks)

    initial_type = classify_kci_type(calibrated_axes)
    type_code = _lock_boundary_type(initial_type, base_axes, calibrated_axes, calibration, boundary_context)
    profile = KCI_TYPES[type_code]
    boundary_checks = _boundary_checks(type_code, calibrated_axes, boundary_context)
    confidence = _confidence(calibrated_axes, boundary_checks, calibration)
    dimensions = {
        "hue": "warm" if calibrated_axes["hue"] >= 0 else "cool",
        "value": _value_label(calibrated_axes["value"]),
        "chroma": _chroma_label(calibrated_axes["chroma"]),
        "contrast": "high" if calibrated_axes["contrast"] >= 0 else "low",
    }
    return DiagnosisResult(
        typeCode=type_code,
        typeName=f"{profile['nameEn']} / {profile['nameZh']}",
        family=profile["family"],
        confidence=round(confidence, 4),
        source=source,  # type: ignore[arg-type]
        axisScores=AxisScores(
            hueWarmCool=round(calibrated_axes["hue"], 4),
            valueLightDeep=round(calibrated_axes["value"], 4),
            chromaBrightSoft=round(calibrated_axes["chroma"], 4),
            contrastHighLow=round(calibrated_axes["contrast"], 4),
        ),
        dimensions=dimensions,
        lab=LabMetricsPayload(**lab.api_payload()) if lab else None,
        eyeFeatureCalibration=calibration,
        boundaryChecks=boundary_checks,
        typeProfile=profile,
        trace={
            "priority": [
                "face_warm_cool_by_Lab_b_axis",
                "face_value_by_Lab_L_axis",
                "saturation_and_pixel_std_contrast",
                "pupil_color_and_clarity_boundary_lock",
            ],
            "forbiddenSkinInputs": ["body_skin", "arm_skin", "neck_skin"],
            "baseAxesBeforeEyeCalibration": base_axes,
            "calibratedAxes": calibrated_axes,
            "initialTypeBeforeBoundaryLock": initial_type,
            "boundaryContext": boundary_context,
            "questionnaireAxes": questionnaire_axes,
            "photoAxes": photo_axes,
            **trace_extra,
        },
    )


def _apply_eye_calibration(base_axes: dict[str, float], calibration: dict[str, Any]) -> dict[str, float]:
    eye_axes = calibration["axes"]
    adjusted = dict(base_axes)
    adjusted["value"] = _clamp(adjusted["value"] + eye_axes["value"] * 0.18)
    adjusted["chroma"] = _clamp(adjusted["chroma"] + eye_axes["chroma"] * 0.36)
    adjusted["contrast"] = _clamp(adjusted["contrast"] + eye_axes["contrast"] * 0.58)

    # Face b* remains primary. Eye color can only复核冷暖 near the face b*
    # boundary and cannot overturn a stable warm/cool face reading.
    if abs(base_axes["hue"]) < 0.28:
        adjusted["hue"] = _clamp(adjusted["hue"] + eye_axes["hue"] * 0.18)
    return adjusted


def _lock_boundary_type(
    initial_type: str,
    base_axes: dict[str, float],
    calibrated_axes: dict[str, float],
    calibration: dict[str, Any],
    boundary_context: dict[str, bool],
) -> str:
    if boundary_context["soft_summer_vs_soft_autumn"]:
        locked_hue = base_axes["hue"] + calibration["axes"]["hue"] * 0.35
        return "soft_autumn" if locked_hue >= 0 else "soft_summer"

    if boundary_context["bright_spring_vs_bright_winter"]:
        locked_hue = base_axes["hue"] + calibration["axes"]["hue"] * 0.35
        return "bright_spring" if locked_hue >= 0 else "bright_winter"

    return initial_type


def _boundary_context(axes: dict[str, float]) -> dict[str, bool]:
    hue_abs = abs(axes["hue"])
    return {
        "soft_summer_vs_soft_autumn": axes["chroma"] <= -0.35 and hue_abs < 0.36,
        "bright_spring_vs_bright_winter": _saturation_contrast(axes) >= 0.35 and hue_abs < 0.36,
    }


def _validate_eye_features_for_boundary(boundary_context: dict[str, bool], features: EyeFeatures) -> None:
    if not any(boundary_context.values()):
        return
    missing = []
    if features.pupilColor == "uncertain":
        missing.append("pupilColor")
    if features.pupilClarity == "uncertain":
        missing.append("pupilClarity")
    if missing:
        raise ValueError(
            "Boundary diagnosis requires pupil color and pupil clarity from the face/eye photo; "
            f"uncertain fields: {', '.join(missing)}."
        )


def _fuse_axes(questionnaire_axes: dict[str, float] | None, photo_axes: dict[str, float] | None) -> dict[str, float]:
    if questionnaire_axes is None and photo_axes is None:
        raise ValueError("Either questionnaire or photo axes are required.")
    if questionnaire_axes is None:
        return dict(photo_axes or {})
    if photo_axes is None:
        return dict(questionnaire_axes)

    fused: dict[str, float] = {}
    for axis in ("hue", "value", "chroma", "contrast"):
        photo_weight = 0.64
        survey_weight = 0.36
        fused[axis] = _clamp(photo_axes[axis] * photo_weight + questionnaire_axes[axis] * survey_weight)
    return fused


def _apply_secondary_checks(axes: dict[str, float], checks: SecondaryChecks | None) -> dict[str, float]:
    adjusted = dict(axes)
    if not checks:
        return adjusted
    if checks.coolWarmCheck == "warm_yellow":
        adjusted["hue"] = _clamp(adjusted["hue"] + 0.12)
    elif checks.coolWarmCheck == "cool_pink_blue":
        adjusted["hue"] = _clamp(adjusted["hue"] - 0.12)
    if checks.yellowBlueBaseCheck == "yellow_clear":
        adjusted["hue"] = _clamp(adjusted["hue"] + 0.16)
    elif checks.yellowBlueBaseCheck == "blue_pink_clear":
        adjusted["hue"] = _clamp(adjusted["hue"] - 0.16)
    return adjusted


def _boundary_checks(type_code: str, axes: dict[str, float], boundary_context: dict[str, bool]) -> list[BoundaryCheckPayload]:
    checks: list[BoundaryCheckPayload] = []

    if type_code in {"soft_summer", "soft_autumn"} or boundary_context["soft_summer_vs_soft_autumn"]:
        checks.append(
            BoundaryCheckPayload(
                code="soft_summer_vs_soft_autumn",
                required=boundary_context["soft_summer_vs_soft_autumn"],
                reason="柔夏/柔秋为低饱和临界边界；面部b*临界时必须结合瞳色清浊锁定。",
                options=["soft_summer", "soft_autumn"],
            )
        )

    if type_code in {"bright_spring", "bright_winter"} or boundary_context["bright_spring_vs_bright_winter"]:
        checks.append(
            BoundaryCheckPayload(
                code="bright_spring_vs_bright_winter",
                required=boundary_context["bright_spring_vs_bright_winter"],
                reason="亮春/亮冬为高饱和高对比临界边界；面部b*临界时必须结合瞳色与眼部清晰度完成最终判定。",
                options=["bright_spring", "bright_winter"],
            )
        )
    return checks


def _confidence(axes: dict[str, float], boundary_checks: list[BoundaryCheckPayload], calibration: dict[str, Any]) -> float:
    base = (abs(axes["hue"]) * 0.42) + (abs(axes["value"]) * 0.22) + (abs(axes["chroma"]) * 0.18) + (abs(axes["contrast"]) * 0.18)
    penalty = 0.08 if any(check.required for check in boundary_checks) else 0.0
    inputs = calibration["inputs"]
    if any(inputs[key] == "uncertain" for key in ("pupilColor", "pupilClarity")):
        penalty += 0.08
    return max(0.0, min(0.98, base - penalty))


def _signed(positive: float, negative: float) -> float:
    total = positive + negative
    if total <= 0:
        return 0.0
    return _clamp((positive - negative) / total)


def _value_label(value: float) -> str:
    if value >= DEFAULT_THRESHOLDS["light_cutoff"]:
        return "light"
    if value <= DEFAULT_THRESHOLDS["deep_cutoff"]:
        return "deep"
    return "middle"


def _chroma_label(chroma: float) -> str:
    if chroma >= DEFAULT_THRESHOLDS["high_saturation_cutoff"]:
        return "bright"
    if chroma <= DEFAULT_THRESHOLDS["low_saturation_cutoff"]:
        return "soft"
    return "middle"


def _saturation_contrast(axes: dict[str, float]) -> float:
    return _clamp((axes["chroma"] * 0.62) + (axes["contrast"] * 0.38))


def _clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))
