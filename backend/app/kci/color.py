import math
from dataclasses import dataclass
from io import BytesIO
from statistics import fmean, pstdev


# 分型判定依据：韩国KFP研究院 KCI十二分型发明专利 专利号 10-2019-0081876
# 肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
# 色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
# 判定优先级：冷暖(b轴) → 明度(L) → 饱和度/对比度(柔/亮)
# 体系说明：韩式KCI体系，非欧美十二季色彩体系，分型逻辑独立


@dataclass(frozen=True)
class LabMetrics:
    l_mean: float
    a_mean: float
    b_mean: float
    chroma_mean: float
    contrast_l: float
    sample_pixels: int

    def api_payload(self) -> dict:
        return {
            "lMean": round(self.l_mean, 4),
            "aMean": round(self.a_mean, 4),
            "bMean": round(self.b_mean, 4),
            "chromaMean": round(self.chroma_mean, 4),
            "contrastL": round(self.contrast_l, 4),
            "samplePixels": self.sample_pixels,
        }


def srgb_to_lab(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert sRGB to CIE1976 L*a*b* using D65 reference white.

    RGB is never used for direct skin-tone classification. Uploaded image
    pixels are decoded to CIE XYZ/Lab first, then KCI axes are calculated.
    """
    x, y, z = _srgb_to_xyz(r, g, b)
    return _xyz_to_lab(x, y, z)


def image_bytes_to_lab_metrics(
    image_bytes: bytes,
    normalized_rois: list[tuple[float, float, float, float]] | None = None,
) -> LabMetrics:
    """Return Lab metrics from forehead + left/right jaw skin ROIs.

    Default ROI policy follows the requested KFP-KCI measurement shape:
    forehead + left jaw + right jaw, averaged in CIE1976 L*a*b* under D65.
    If frontend face landmarks are available, pass normalized ROI boxes.
    """
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("Pillow is required for photo analysis. Install backend requirements.") from exc

    try:
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
    except Exception as exc:
        raise ValueError("Uploaded content is not a readable image.") from exc

    image.thumbnail((720, 720))
    width, height = image.size
    if width < 80 or height < 80:
        raise ValueError("Image is too small for forehead and jaw ROI sampling.")

    roi_specs = normalized_rois or [
        (0.35, 0.18, 0.30, 0.14),  # forehead
        (0.20, 0.64, 0.18, 0.18),  # left jaw
        (0.62, 0.64, 0.18, 0.18),  # right jaw
    ]
    rois = [_roi_box(width, height, *roi_spec) for roi_spec in roi_specs]

    lab_values: list[tuple[float, float, float]] = []
    for box in rois:
        crop = image.crop(box)
        pixels = _image_pixels(crop)
        step = max(1, len(pixels) // 5000)
        for red, green, blue in pixels[::step]:
            if _is_extreme_shadow_or_highlight(red, green, blue):
                continue
            lab = srgb_to_lab(red, green, blue)
            if _is_plausible_skin_lab(lab):
                lab_values.append(lab)

    if len(lab_values) < 120:
        raise ValueError(
            "Not enough usable skin pixels. Use a front-facing bare-face photo under D65 6500K-like natural light."
        )

    l_values = [lab[0] for lab in lab_values]
    a_values = [lab[1] for lab in lab_values]
    b_values = [lab[2] for lab in lab_values]
    chroma_values = [math.hypot(lab[1], lab[2]) for lab in lab_values]
    return LabMetrics(
        l_mean=fmean(l_values),
        a_mean=fmean(a_values),
        b_mean=fmean(b_values),
        chroma_mean=fmean(chroma_values),
        contrast_l=pstdev(l_values),
        sample_pixels=len(lab_values),
    )


def _roi_box(width: int, height: int, x: float, y: float, roi_width: float, roi_height: float) -> tuple[int, int, int, int]:
    x1 = x
    y1 = y
    x2 = x + roi_width
    y2 = y + roi_height
    if x2 <= x1 or y2 <= y1 or x1 < 0 or y1 < 0 or x2 > 1 or y2 > 1:
        raise ValueError("ROI coordinates must stay inside the image using normalized x/y/width/height values.")
    return (
        max(0, min(width - 1, int(width * x1))),
        max(0, min(height - 1, int(height * y1))),
        max(1, min(width, int(width * x2))),
        max(1, min(height, int(height * y2))),
    )


def _is_extreme_shadow_or_highlight(red: int, green: int, blue: int) -> bool:
    return max(red, green, blue) > 248 or min(red, green, blue) < 18


def _image_pixels(image) -> list[tuple[int, int, int]]:
    if hasattr(image, "get_flattened_data"):
        return list(image.get_flattened_data())
    return list(image.getdata())


def _is_plausible_skin_lab(lab: tuple[float, float, float]) -> bool:
    l_value, a_value, b_value = lab
    chroma = math.hypot(a_value, b_value)
    return 28.0 <= l_value <= 92.0 and -2.0 <= a_value <= 34.0 and 3.0 <= b_value <= 40.0 and chroma <= 52.0


def _srgb_to_xyz(red: int, green: int, blue: int) -> tuple[float, float, float]:
    srgb = [red / 255.0, green / 255.0, blue / 255.0]
    linear = [_inverse_compand(channel) for channel in srgb]
    red_linear, green_linear, blue_linear = linear
    x = red_linear * 0.4124564 + green_linear * 0.3575761 + blue_linear * 0.1804375
    y = red_linear * 0.2126729 + green_linear * 0.7151522 + blue_linear * 0.0721750
    z = red_linear * 0.0193339 + green_linear * 0.1191920 + blue_linear * 0.9503041
    return x * 100.0, y * 100.0, z * 100.0


def _xyz_to_lab(x: float, y: float, z: float) -> tuple[float, float, float]:
    white_x, white_y, white_z = 95.047, 100.000, 108.883
    fx = _lab_f(x / white_x)
    fy = _lab_f(y / white_y)
    fz = _lab_f(z / white_z)
    l_value = 116.0 * fy - 16.0
    a_value = 500.0 * (fx - fy)
    b_value = 200.0 * (fy - fz)
    return l_value, a_value, b_value


def _inverse_compand(channel: float) -> float:
    if channel <= 0.04045:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def _lab_f(value: float) -> float:
    epsilon = 216.0 / 24389.0
    kappa = 24389.0 / 27.0
    if value > epsilon:
        return value ** (1.0 / 3.0)
    return (kappa * value + 16.0) / 116.0
