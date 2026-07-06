from __future__ import annotations

from datetime import datetime
from statistics import fmean
from typing import Annotated, Any
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel, ValidationError

from app.kci.color import LabMetrics, image_bytes_to_lab_metrics
from app.kci.constants import KCI_TYPES
from app.kci.engine import diagnose_from_photo
from app.models import DiagnosisResult, EyeFeatures


# 分型依据：KFP 10-2019-0081876发明专利，面部LAB+瞳色判定体系
# 采样规范：面部多点取均值，瞳色辅助校准，躯干皮肤不参与运算
# 肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
# 色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
# 判定优先级：面部冷暖(b轴) → 面部明度(L) → 饱和度/对比度 → 瞳色二次校验锁定12亚型


frontend_router = APIRouter()

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png"}

# Frontend contract examples contained several non-KCI legacy IDs. They are
# accepted only as API aliases; diagnosis, storage, and recommendation rules
# always use the canonical Korean KFP-KCI 12 type codes below.
LEGACY_TYPE_ALIASES = {
    "warm_spring": "light_spring",
    "soft_spring": "soft_warm_spring",
    "bright_summer": "light_summer",
    "bright_autumn": "light_autumn",
    "warm_autumn": "deep_autumn",
}

KOREAN_NAMES = {
    "light_spring": "봄 라이트",
    "bright_spring": "봄 브라이트",
    "soft_warm_spring": "봄 소프트 웜",
    "light_autumn": "가을 라이트",
    "soft_autumn": "가을 소프트",
    "deep_autumn": "가을 딥",
    "light_summer": "여름 라이트",
    "soft_summer": "여름 소프트",
    "cool_summer": "여름 쿨",
    "bright_winter": "겨울 브라이트",
    "cool_winter": "겨울 쿨",
    "deep_winter": "겨울 딥",
}

SWATCH_HEX = {
    "light_spring": "#FDE8D0",
    "bright_spring": "#FF6B6B",
    "soft_warm_spring": "#F9D4C1",
    "light_autumn": "#F0C896",
    "soft_autumn": "#D4C4A0",
    "deep_autumn": "#8B6914",
    "light_summer": "#F2D1E0",
    "soft_summer": "#E0D8CF",
    "cool_summer": "#D8DDE8",
    "bright_winter": "#C2185B",
    "cool_winter": "#C8D8E8",
    "deep_winter": "#2E3440",
}

COLOR_HEX = {
    "奶油白": "#FFFDD0",
    "浅蜜桃": "#FFD6C2",
    "清透杏": "#F4C7A1",
    "嫩黄绿": "#C9E89B",
    "浅珊瑚": "#FF8A7A",
    "番茄红": "#E53935",
    "亮珊瑚": "#FF6B6B",
    "清亮黄绿": "#B7E35E",
    "亮金橙": "#FF9F1C",
    "高明度湖绿": "#35C7B7",
    "奶杏": "#F6D8B7",
    "柔珊瑚": "#EFA18A",
    "鼠尾草绿": "#9CAF88",
    "暖雾粉": "#D8A39D",
    "浅驼": "#C6A27E",
    "燕麦": "#D8C7A1",
    "奶茶": "#C9A27F",
    "浅橄榄": "#A3A66A",
    "柔杏": "#E6B98A",
    "灰橄榄": "#8E8F64",
    "陶土": "#B5694D",
    "雾驼": "#B8A184",
    "蘑菇棕": "#A89583",
    "干玫瑰棕": "#A66F68",
    "咖啡": "#5B3A29",
    "橄榄绿": "#6B8E6B",
    "铁锈红": "#B7410E",
    "深驼": "#8A5A37",
    "南瓜棕": "#B86B25",
    "雾粉": "#D8A7B1",
    "浅薰衣草": "#D7C6EE",
    "冷雾蓝": "#AFC8D8",
    "珍珠灰": "#D8D8D2",
    "浅玫瑰": "#E7A8BC",
    "灰粉": "#C89AA2",
    "雾蓝": "#94AABD",
    "灰薰衣草": "#B8A9C9",
    "冷豆沙": "#A9707B",
    "蓝灰": "#7B9EA8",
    "冷玫瑰": "#C04B7A",
    "柔海军蓝": "#405A7A",
    "薰衣草蓝": "#9CA8D8",
    "冷酒粉": "#9F5F75",
    "蓝调正红": "#C2183A",
    "宝石蓝": "#0057B8",
    "冷玫红": "#C2185B",
    "高饱和紫": "#6A1B9A",
    "冰白": "#F5FBFF",
    "纯白": "#FFFFFF",
    "纯黑": "#000000",
    "宝蓝": "#0047AB",
    "冷红": "#B00020",
    "蓝紫": "#4B3F8F",
    "黑": "#111111",
    "深莓": "#5A1E3A",
    "午夜蓝": "#191970",
    "冷酒红": "#6D1A36",
    "墨绿": "#1F4D3A",
    "冰蓝": "#D7F0FF",
    "灰紫": "#9A8FA8",
    "厚重酒红": "#5B0F22",
    "冷蓝灰": "#6E8797",
    "灰雾粉": "#C4A0A8",
    "浊米棕": "#A89378",
    "冷浆果紫": "#7A3B68",
    "暗海军蓝": "#1D3557",
    "高饱和玫红": "#D81B60",
    "紫蓝": "#4D4AA8",
    "冷白": "#F2F8FF",
    "荧光粉": "#FF4FC3",
    "冰紫": "#E6E6FA",
    "冷灰粉": "#BCA8B1",
    "亮玫红": "#D81B60",
    "高纯白": "#FAFAFA",
    "冰粉": "#FFB6C1",
    "浅灰蓝": "#A8BAC8",
    "荧光紫": "#B026FF",
    "橙棕": "#A85F2A",
    "姜黄": "#D6A100",
    "厚重咖啡": "#3E2723",
    "亮橘红": "#F4511E",
    "陶土橘": "#C76B45",
    "暖驼": "#B08968",
    "金棕": "#8B6914",
    "鲜橙红": "#FF4500",
    "橙": "#F57C00",
    "黄棕": "#A87900",
    "暖米": "#EAD7BD",
    "番茄红": "#E53935",
    "珊瑚橘": "#FF7F50",
    "暖杏": "#F4A460",
    "金黄": "#FFD700",
    "浅杏": "#F7CFA5",
    "奶油黄": "#FFF4A3",
    "橘红": "#FF4F00",
    "暖调自然色": "#D4A574",
    "暖杏色": "#E8C4A0",
    "冷调自然色": "#D7C4BD",
    "冷玫瑰粉": "#C97C95",
    "珊瑚色": "#FF6B6B",
    "砖红色": "#E07A5F",
    "金色": "#DAA520",
    "暖棕": "#8B6914",
    "蜜桃": "#FDDCBD",
}

LEGACY_TASKS: dict[str, dict[str, Any]] = {}


class AnalysisStartRequest(BaseModel):
    task_id: str
    pupil_color: str | None = None
    pupil_clarity: str | None = None
    pupilColor: str | None = None
    pupilClarity: str | None = None


@frontend_router.get("/health")
def frontend_health() -> dict[str, Any]:
    return {"code": 0, "data": {"status": "ok", "system": "KFP-KCI-12"}}


@frontend_router.post("/upload")
async def upload_photos(
    photos: Annotated[list[UploadFile], File(description="3-5 bare-face JPG/PNG photos.")],
    user_id: Annotated[str, Form(description="Frontend user identifier.")],
    pupil_color: Annotated[str | None, Form(description="Optional pupil color from face/eye photo.")] = None,
    pupil_clarity: Annotated[str | None, Form(description="Optional eye clarity/contrast from face/eye photo.")] = None,
) -> dict[str, Any]:
    if not 3 <= len(photos) <= 5:
        raise HTTPException(status_code=400, detail="photos must contain 3 to 5 bare-face images.")

    photo_bytes: list[bytes] = []
    for photo in photos:
        if photo.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(status_code=400, detail=f"{photo.filename or 'photo'} must be JPG or PNG.")
        content = await photo.read()
        if not content:
            raise HTTPException(status_code=400, detail=f"{photo.filename or 'photo'} is empty.")
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=400, detail=f"{photo.filename or 'photo'} exceeds 10MB.")
        photo_bytes.append(content)

    task_id = f"task_{datetime.now().strftime('%Y%m%d')}_{uuid4().hex[:8]}"
    LEGACY_TASKS[task_id] = {
        "task_id": task_id,
        "user_id": user_id,
        "status": "uploaded",
        "photos": photo_bytes,
        "uploaded_count": len(photo_bytes),
        "pupil_color": pupil_color,
        "pupil_clarity": pupil_clarity,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    return {
        "code": 0,
        "data": {
            "task_id": task_id,
            "uploaded_count": len(photo_bytes),
            "status": "uploaded",
            "message": "照片上传成功，等待分析",
        },
    }


@frontend_router.post("/analysis/start")
def start_analysis(payload: AnalysisStartRequest) -> dict[str, Any]:
    task = _get_task(payload.task_id)
    task["status"] = "processing"

    eye_features = _eye_features_from_payload(task, payload)
    try:
        diagnosis = _diagnose_uploaded_photos(task["photos"], eye_features)
    except ValueError as exc:
        if "Boundary diagnosis requires" in str(exc):
            task["status"] = "needs_eye_features"
            task["message"] = str(exc)
            return {
                "code": 0,
                "data": {
                    "task_id": payload.task_id,
                    "status": "needs_eye_features",
                    "required": ["pupil_color", "pupil_clarity"],
                    "message": "面部LAB处于KCI易错边界，需要补充瞳色与眼部清晰度后才能锁定12亚型。",
                },
            }
        task["status"] = "failed"
        task["message"] = str(exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    task["status"] = "completed"
    task["diagnosis"] = diagnosis
    task["result"] = _analysis_result_payload(payload.task_id, diagnosis)
    return {"code": 0, "data": {"task_id": payload.task_id, "status": "processing", "estimated_time": 0}}


@frontend_router.get("/analysis/result")
def get_analysis_result(task_id: Annotated[str, Query(description="Upload task id.")]) -> dict[str, Any]:
    task = _get_task(task_id)
    status = task["status"]
    if status == "completed":
        return {"code": 0, "data": {"task_id": task_id, "status": "completed", "result": task["result"]}}
    if status == "needs_eye_features":
        return {
            "code": 0,
            "data": {
                "task_id": task_id,
                "status": "needs_eye_features",
                "required": ["pupil_color", "pupil_clarity"],
                "message": task.get("message"),
            },
        }
    if status == "failed":
        return {"code": 1, "data": {"task_id": task_id, "status": "failed", "message": task.get("message")}}
    progress = 0.65 if status == "processing" else 0.0
    return {"code": 0, "data": {"task_id": task_id, "status": status, "progress": progress}}


@frontend_router.get("/recommendations")
def get_recommendations(skin_type: Annotated[str, Query(description="KCI type code or legacy frontend alias.")]) -> dict[str, Any]:
    code = _canonical_type_code(skin_type)
    profile = KCI_TYPES[code]
    fit_swatches = _swatches(profile["fitColors"])
    avoid_swatches = _swatches(profile["avoidColors"])
    foundation_names = ["暖调自然色", "暖杏色"] if profile["family"] == "warm" else ["冷调自然色", "冷玫瑰粉"]
    return {
        "code": 0,
        "data": {
            "skin_type": code,
            "requested_skin_type": skin_type,
            "type_name_cn": f"{profile['nameZh']}型",
            "canonical_id": code,
            "cosmetics": [
                {
                    "category": "粉底液",
                    "color_swatches": _swatches(foundation_names),
                    "note": "按KCI冷暖基底选择粉底，避免用RGB肉眼直接判定。",
                },
                {
                    "category": "口红",
                    "color_swatches": fit_swatches[:3],
                    "note": profile["makeup"],
                },
                {
                    "category": "眼影",
                    "color_swatches": fit_swatches[2:5] if len(fit_swatches) >= 5 else fit_swatches,
                    "note": profile["makeup"],
                },
            ],
            "clothing": {
                "recommended_colors": fit_swatches,
                "avoid_colors": avoid_swatches,
                "fabric_advice": profile["styling"],
            },
            "hair": {"recommended": profile["hair"]},
            "jewelry": {"recommended": profile["jewelry"]},
            "crystals": [
                {"name": item["name"], "description": "作为前端色彩点缀展示，不参与KCI分型判定。", "accent_hex": item["hex"]}
                for item in fit_swatches[:3]
            ],
        },
    }


@frontend_router.get("/skin-types")
def list_skin_types() -> dict[str, Any]:
    return {"code": 0, "data": {"types": [_skin_type_list_item(code) for code in KCI_TYPES]}}


@frontend_router.get("/skin-types/{type_id}")
def get_skin_type_detail(type_id: str) -> dict[str, Any]:
    code = _canonical_type_code(type_id)
    return {"code": 0, "data": _skin_type_detail(code, requested_id=type_id)}


def _get_task(task_id: str) -> dict[str, Any]:
    task = LEGACY_TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Unknown task_id.")
    return task


def _eye_features_from_payload(task: dict[str, Any], payload: AnalysisStartRequest) -> EyeFeatures:
    pupil_color = payload.pupil_color or payload.pupilColor or task.get("pupil_color") or "uncertain"
    pupil_clarity = payload.pupil_clarity or payload.pupilClarity or task.get("pupil_clarity") or "uncertain"
    try:
        return EyeFeatures(pupilColor=pupil_color, pupilClarity=pupil_clarity)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail="Invalid pupil_color or pupil_clarity.") from exc


def _diagnose_uploaded_photos(photo_bytes: list[bytes], eye_features: EyeFeatures) -> DiagnosisResult:
    metrics = [_metrics_from_photo(content) for content in photo_bytes]
    averaged_metrics = _average_lab_metrics(metrics)
    return diagnose_from_photo(averaged_metrics, eye_features, None)


def _metrics_from_photo(content: bytes) -> LabMetrics:
    return image_bytes_to_lab_metrics(content)


def _average_lab_metrics(metrics: list[LabMetrics]) -> LabMetrics:
    total_pixels = sum(item.sample_pixels for item in metrics)
    if total_pixels <= 0:
        raise ValueError("No usable skin pixels in uploaded photos.")

    return LabMetrics(
        l_mean=sum(item.l_mean * item.sample_pixels for item in metrics) / total_pixels,
        a_mean=sum(item.a_mean * item.sample_pixels for item in metrics) / total_pixels,
        b_mean=sum(item.b_mean * item.sample_pixels for item in metrics) / total_pixels,
        chroma_mean=sum(item.chroma_mean * item.sample_pixels for item in metrics) / total_pixels,
        contrast_l=fmean(item.contrast_l for item in metrics),
        sample_pixels=total_pixels,
    )


def _analysis_result_payload(task_id: str, diagnosis: DiagnosisResult) -> dict[str, Any]:
    profile = diagnosis.typeProfile
    return {
        "task_id": task_id,
        "skin_type": diagnosis.typeCode,
        "canonical_id": diagnosis.typeCode,
        "type_name_cn": f"{profile['nameZh']}型",
        "type_name_en": profile["nameEn"],
        "type_name_kr": KOREAN_NAMES[diagnosis.typeCode],
        "kfp_code": diagnosis.typeCode,
        "confidence": diagnosis.confidence,
        "summary": _summary(diagnosis),
        "metrics": _metrics_payload(diagnosis),
        "undertone_analysis": _undertone_payload(diagnosis),
        "skin_details": _skin_details_payload(diagnosis),
        "lab": diagnosis.lab.model_dump() if diagnosis.lab else None,
        "boundary_checks": [item.model_dump() for item in diagnosis.boundaryChecks],
    }


def _skin_type_list_item(code: str) -> dict[str, Any]:
    profile = KCI_TYPES[code]
    return {
        "id": code,
        "canonical_id": code,
        "legacy_aliases": sorted(alias for alias, target in LEGACY_TYPE_ALIASES.items() if target == code),
        "name_cn": profile["nameZh"],
        "name_en": profile["nameEn"],
        "name_kr": KOREAN_NAMES[code],
        "kfp_code": code,
        "season": _season(code),
        "swatch_hex": SWATCH_HEX[code],
        "color_description": profile["visualFeatures"],
    }


def _skin_type_detail(code: str, requested_id: str | None = None) -> dict[str, Any]:
    profile = KCI_TYPES[code]
    return {
        "id": code,
        "requested_id": requested_id or code,
        "canonical_id": code,
        "legacy_aliases": sorted(alias for alias, target in LEGACY_TYPE_ALIASES.items() if target == code),
        "name_cn": f"{profile['nameZh']}型",
        "name_en": profile["nameEn"],
        "name_kr": KOREAN_NAMES[code],
        "kfp_code": code,
        "overview": f"{profile['threeDimensionalAttributes']}。{profile['visualFeatures']}",
        "characteristics": {
            "temperature": _characteristic("暖调 Warm" if profile["family"] == "warm" else "冷调 Cool", profile["family"]),
            "brightness": _characteristic(_value_cn(code), _value_level(code)),
            "saturation": _characteristic(_saturation_cn(code), _saturation_level(code)),
            "season": _characteristic(_season(code).title(), _season(code)),
        },
        "recommended_colors": _swatches(profile["fitColors"]),
        "avoid_colors": _swatches(profile["avoidColors"]),
        "makeup_tips": [
            {"category": "粉底", "tip": "依据面部Lab b*冷暖基底选择粉调或黄调粉底，禁止RGB肉眼直判。"},
            {"category": "口红", "tip": profile["makeup"]},
            {"category": "眼影", "tip": profile["makeup"]},
        ],
        "styling": profile["styling"],
        "hair": profile["hair"],
        "jewelry": profile["jewelry"],
        "academic_trace": {
            "patent": "KFP 10-2019-0081876",
            "doi": "10.52660/JKSC.2022.28.5.1084",
            "color_space": "CIE1976 L*a*b*, D65 6500K",
        },
    }


def _metrics_payload(diagnosis: DiagnosisResult) -> dict[str, Any]:
    return {
        "brightness": _axis_label("value", diagnosis.dimensions["value"]),
        "temperature": _axis_label("hue", diagnosis.dimensions["hue"]),
        "saturation": _axis_label("chroma", diagnosis.dimensions["chroma"]),
    }


def _undertone_payload(diagnosis: DiagnosisResult) -> dict[str, Any]:
    hue = diagnosis.axisScores.hueWarmCool
    family = diagnosis.family
    return {
        "position": round((hue + 1.0) / 2.0, 4),
        "warm_traits": _undertone_traits(family),
        "recommended_tones": _swatches(diagnosis.typeProfile["fitColors"]),
    }


def _skin_details_payload(diagnosis: DiagnosisResult) -> dict[str, str]:
    profile = diagnosis.typeProfile
    return {
        "skin_type": f"{profile['nameZh']}型 ({profile['nameEn']})",
        "undertone": "黄暖调 (Yellow-Warm)" if diagnosis.family == "warm" else "蓝粉冷调 (Blue/Pink-Cool)",
        "brightness_level": _value_cn(diagnosis.typeCode),
        "foundation_recommendation": "暖调自然色系" if diagnosis.family == "warm" else "冷调自然色系",
    }


def _canonical_type_code(type_id: str) -> str:
    code = LEGACY_TYPE_ALIASES.get(type_id, type_id)
    if code not in KCI_TYPES:
        raise HTTPException(status_code=404, detail="Unknown KCI skin type.")
    return code


def _swatches(names: list[str]) -> list[dict[str, str]]:
    return [{"name": name, "hex": COLOR_HEX.get(name, "#999999")} for name in names]


def _axis_label(axis: str, level: str) -> dict[str, str]:
    labels = {
        "hue": {"warm": "暖调", "cool": "冷调"},
        "value": {"light": "高", "middle": "中等", "deep": "低"},
        "chroma": {"bright": "高", "middle": "中等", "soft": "低"},
    }
    levels = {
        "hue": {"warm": "warm", "cool": "cool"},
        "value": {"light": "high", "middle": "medium", "deep": "low"},
        "chroma": {"bright": "high", "middle": "medium", "soft": "low"},
    }
    return {"label": labels[axis][level], "level": levels[axis][level]}


def _undertone_traits(family: str) -> list[str]:
    if family == "warm":
        return ["面部Lab b*轴偏黄暖底", "适合暖底妆容", "推荐暖调低/高饱和色按具体KCI亚型选择"]
    return ["面部Lab b*轴偏蓝粉冷底", "适合冷底妆容", "推荐冷调低/高饱和色按具体KCI亚型选择"]


def _summary(diagnosis: DiagnosisResult) -> str:
    profile = diagnosis.typeProfile
    return f"你的KCI分型为{profile['nameZh']}型，判定遵循面部b*冷暖、L*明度、饱和度/对比度与瞳色校准顺序。"


def _characteristic(label: str, level: str) -> dict[str, str]:
    return {"label": label, "level": level}


def _season(code: str) -> str:
    for season in ("spring", "summer", "autumn", "winter"):
        if season in code:
            return season
    return "unknown"


def _value_level(code: str) -> str:
    if code.startswith("light_"):
        return "high"
    if code.startswith("deep_"):
        return "low"
    return "medium"


def _value_cn(code: str) -> str:
    if code.startswith("light_"):
        return "浅明度 (Light)"
    if code.startswith("deep_"):
        return "深明度 (Deep)"
    return "中明度 (Medium)"


def _saturation_level(code: str) -> str:
    if code.startswith("bright_"):
        return "high"
    if code.startswith("soft_"):
        return "low"
    return "medium"


def _saturation_cn(code: str) -> str:
    if code.startswith("bright_"):
        return "高饱和 (Bright)"
    if code.startswith("soft_"):
        return "低饱和 (Soft)"
    return "中等饱和 (Medium)"
