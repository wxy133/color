from dataclasses import dataclass
from typing import Any


# 分型判定依据：韩国KFP研究院 KCI十二分型发明专利 专利号 10-2019-0081876
# 肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
# 色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
# 判定优先级：冷暖(b轴) → 明度(L) → 饱和度/对比度(柔/亮)
# 体系说明：韩式KCI体系，非欧美十二季色彩体系，分型逻辑独立


def _type(
    code: str,
    name_zh: str,
    name_en: str,
    family: str,
    attributes: str,
    visual: str,
    quantitative: str,
    boundary: str,
    fit_colors: list[str],
    avoid_colors: list[str],
    styling: str,
    makeup: str,
    hair: str,
    jewelry: str,
) -> dict[str, Any]:
    return {
        "code": code,
        "nameZh": name_zh,
        "nameEn": name_en,
        "family": family,
        "threeDimensionalAttributes": attributes,
        "visualFeatures": visual,
        "quantitativeFeatures": quantitative,
        "boundaryDifferentiation": boundary,
        "definition": attributes,
        "fitColors": fit_colors,
        "avoidColors": avoid_colors,
        "styling": styling,
        "makeup": makeup,
        "hair": hair,
        "jewelry": jewelry,
    }


KCI_TYPES: dict[str, dict[str, Any]] = {
    "light_spring": _type(
        "light_spring",
        "浅春",
        "Light Spring",
        "warm",
        "浅明度 + 中高饱和 + 低对比度 + 暖底",
        "暖白皮通透轻薄，易晒成浅蜜色，血管呈橄榄黄绿色；眉眼发色整体偏浅柔和。",
        "L偏高，b中等偏大，饱和度中等，像素标准差偏小。",
        "饱和度、对比度低于亮春；无灰蒙蒙雾感，区别柔春。",
        ["奶油白", "浅蜜桃", "清透杏", "嫩黄绿", "浅珊瑚"],
        ["纯黑", "灰紫", "厚重酒红", "冷蓝灰"],
        "轻、浅、通透的暖底配色，避免厚重暗色。",
        "蜜桃腮红、珊瑚唇、清透浅棕眼妆。",
        "蜂蜜茶棕、浅栗棕、柔暖棕。",
        "浅金、香槟金、暖白珍珠。",
    ),
    "bright_spring": _type(
        "bright_spring",
        "亮春",
        "Bright Spring",
        "warm",
        "中明度 + 高饱和 + 强对比度 + 暖底",
        "暖调透亮，瞳孔黑白分明，肤色发色反差明显，气色鲜活明艳。",
        "b值显著偏高，色度C高，像素标准差大。",
        "极易与亮冬混淆，依靠b轴大小区分冷暖。",
        ["番茄红", "亮珊瑚", "清亮黄绿", "亮金橙", "高明度湖绿"],
        ["灰雾粉", "浊米棕", "冷浆果紫", "暗海军蓝"],
        "高饱和暖亮色和清晰明暗关系；不得套用亮冬冷蓝底艳色。",
        "明亮珊瑚唇、清晰眼线、暖调高光。",
        "亮暖棕、焦糖棕、橙棕。",
        "亮金、抛光香槟金。",
    ),
    "soft_warm_spring": _type(
        "soft_warm_spring",
        "柔春",
        "Soft Warm Spring",
        "warm",
        "中明度 + 低饱和 + 朦胧浊调 + 暖底",
        "暖调但不通透鲜亮，自带轻微灰雾，色调介于春季与柔秋之间。",
        "春季内部饱和度最低，b略偏高，处于冷暖临界区间。",
        "暖底色区分柔秋；雾面浑浊感区分浅春、亮春。",
        ["奶杏", "柔珊瑚", "鼠尾草绿", "暖雾粉", "浅驼"],
        ["纯黑", "冰蓝", "高饱和玫红", "紫蓝"],
        "低饱和暖底、轻雾面，保持春季轻盈而不走鲜亮路线。",
        "奶茶杏、柔珊瑚、低对比暖棕。",
        "雾感暖棕、奶茶棕。",
        "哑光浅金、暖米色珍珠。",
    ),
    "light_autumn": _type(
        "light_autumn",
        "浅秋",
        "Light Autumn",
        "warm",
        "浅明度 + 偏低饱和暖调",
        "浅橄榄暖皮，自带暗沉灰调，色调比浅春暗沉，不适配鲜亮暖色。",
        "L中等偏高，b四季整体最高，饱和度偏低。",
        "明度浅于柔秋、浓秋；灰调重于浅春。",
        ["浅驼", "燕麦", "奶茶", "浅橄榄", "柔杏"],
        ["冷白", "荧光粉", "纯黑", "冰紫"],
        "浅暖、低饱和、自然灰调，避免鲜亮暖色。",
        "杏棕腮红、奶茶唇、柔雾底妆。",
        "浅栗棕、米棕、柔暖茶棕。",
        "亚光金、暖贝母。",
    ),
    "soft_autumn": _type(
        "soft_autumn",
        "柔秋",
        "Soft Autumn",
        "warm",
        "中明度 + 最低饱和度 + 浑浊暖调",
        "整体哑光朦胧浑浊，色调冷暖居中偏暖，是高频误判分型。",
        "色度全局最小，b略偏高，整体对比度极低。",
        "同低饱和形态，b偏大判定柔秋，b偏小判定柔夏。",
        ["灰橄榄", "陶土", "雾驼", "蘑菇棕", "干玫瑰棕"],
        ["冷灰粉", "冰蓝", "亮玫红", "高纯白"],
        "暖底、灰度、最低饱和，和柔夏的冷灰底严格分离。",
        "陶土腮红、奶茶棕唇、低亮度暖棕眼妆。",
        "雾棕、榛果棕、亚麻暖棕。",
        "古金、拉丝金、暖铜。",
    ),
    "deep_autumn": _type(
        "deep_autumn",
        "浓秋",
        "Deep Autumn",
        "warm",
        "深明度 + 浓郁高饱和暖色 + 深暖基底",
        "小麦、古铜深暖肤色，发色偏深棕厚重，适配浓郁大地色系。",
        "L偏低，b处于高位区间，色度偏高。",
        "秋季明度最深分型，厚重感区别浅秋、柔秋。",
        ["咖啡", "橄榄绿", "铁锈红", "深驼", "南瓜棕"],
        ["冰粉", "浅灰蓝", "荧光紫", "冷白"],
        "深暖、浓郁、厚重材质，适合大地色系。",
        "砖红、深南瓜、浓郁暖棕。",
        "深巧克力棕、咖啡棕。",
        "古金、铜金、暖琥珀。",
    ),
    "light_summer": _type(
        "light_summer",
        "浅夏",
        "Light Summer",
        "cool",
        "浅明度 + 低饱和清冷浅冷调",
        "冷调薄白皮，易泛红泛粉，血管蓝紫色，眉眼整体浅淡柔和。",
        "L偏高，b偏低，饱和度偏低。",
        "浅冷底色，对比度弱于冷夏。",
        ["雾粉", "浅薰衣草", "冷雾蓝", "珍珠灰", "浅玫瑰"],
        ["橙棕", "姜黄", "厚重咖啡", "亮橘红"],
        "浅冷、清淡、低对比，保持蓝粉底清爽感。",
        "玫瑰粉、淡莓、冷调高光。",
        "冷茶棕、浅灰棕。",
        "银、白金、冷白珍珠。",
    ),
    "soft_summer": _type(
        "soft_summer",
        "柔夏",
        "Soft Summer",
        "cool",
        "中明度 + 最低饱和 + 雾面冷浊调",
        "皮肤自带灰滤镜不通透，冷暖居中偏冷，最高频误判分型。",
        "色度极低，b小幅偏低。",
        "同低饱和形态，b偏小判定柔夏，b偏大判定柔秋。",
        ["灰粉", "雾蓝", "灰薰衣草", "冷豆沙", "蓝灰"],
        ["陶土橘", "暖驼", "金棕", "鲜橙红"],
        "冷底、灰度、雾面；和柔秋的暖黄底严格分离。",
        "冷豆沙、灰粉、低饱和玫瑰棕。",
        "冷雾棕、灰茶棕。",
        "哑光银、白金、灰珍珠。",
    ),
    "cool_summer": _type(
        "cool_summer",
        "冷夏",
        "Cool Summer",
        "cool",
        "中明度 + 中低饱和 + 强冷感、中等对比度",
        "瓷感冷白皮，排斥橘、黄所有暖色，五官立体感强于浅夏、柔夏。",
        "b明显偏低，对比度高于浅夏、柔夏。",
        "冷属性突出，对比强度大于另外两个夏季亚型。",
        ["冷玫瑰", "蓝灰", "柔海军蓝", "薰衣草蓝", "冷酒粉"],
        ["橙", "黄棕", "暖米", "番茄红"],
        "冷感明确但不使用冬季的极强锐利对比。",
        "冷玫瑰、浆果粉、灰棕眼影。",
        "冷棕、灰黑、蓝黑低光。",
        "银、白金、冷调宝石。",
    ),
    "bright_winter": _type(
        "bright_winter",
        "亮冬",
        "Bright Winter",
        "cool",
        "中明度 + 超高饱和冷色 + 极强对比",
        "冷白皮，瞳色黑白锐利，黑发肤色反差强烈，适配艳丽冷纯色。",
        "b偏低，色度C极高，像素标准差极大。",
        "形态近似亮春，仅依靠b轴偏移区分冷暖。",
        ["蓝调正红", "宝石蓝", "冷玫红", "高饱和紫", "冰白"],
        ["珊瑚橘", "奶茶", "灰雾棕", "暖杏"],
        "冷蓝粉底的高饱和高对比，不套用亮春暖黄底艳色。",
        "蓝调红唇、清晰眼线、冷调高光。",
        "蓝黑、冷深棕、高光冷黑。",
        "亮银、白金、钻感材质。",
    ),
    "cool_winter": _type(
        "cool_winter",
        "冷冬",
        "Cool Winter",
        "cool",
        "中偏深明度 + 极致冷调纯色、冷峻干净",
        "青白冷调，完全不耐暖色，色调干净无灰雾浑浊感。",
        "b全体系最低区间，饱和度中等。",
        "无雾浑浊感区别柔夏，饱和度低于亮冬。",
        ["纯白", "纯黑", "宝蓝", "冷红", "蓝紫"],
        ["暖米", "橘棕", "金黄", "陶土"],
        "极冷、干净、纯色块，适合明确边界和高洁净度。",
        "冷红、莓紫、干净底妆。",
        "自然黑、蓝黑、深冷棕。",
        "银、白金、铂金。",
    ),
    "deep_winter": _type(
        "deep_winter",
        "深冬",
        "Deep Winter",
        "cool",
        "深明度 + 极强明暗反差 + 浓郁冷底",
        "冷调深肤色/冷黑皮，黑发与肤色明暗落差极大，适配深色冷艳色彩。",
        "L全局偏低，对比度全局最高，b偏低。",
        "冬季明度最深分型，深邃厚重区别亮冬、冷冬。",
        ["黑", "深莓", "午夜蓝", "冷酒红", "墨绿"],
        ["浅杏", "奶油黄", "暖驼", "橘红"],
        "深冷、高明暗对比，颜色边界清楚。",
        "深莓、冷酒红、冷棕烟熏。",
        "蓝黑、深冷棕。",
        "白金、银、黑曜感材质。",
    ),
}


@dataclass(frozen=True)
class QuestionnaireOption:
    id: str
    label: str
    scores: dict[str, float]


@dataclass(frozen=True)
class QuestionnaireItem:
    id: str
    text: str
    axis: str
    options: tuple[QuestionnaireOption, ...]
    boundary: str | None = None


class Questionnaire:
    def __init__(self, items: tuple[QuestionnaireItem, ...]):
        self.items = items
        self.by_id = {item.id: item for item in items}

    def public_payload(self) -> dict[str, Any]:
        return {
            "id": "kfp-kci-21-axis-check",
            "title": "KFP-KCI 12分型 21题轴向测试",
            "sourceNotice": "题目用于前端自测交互和KCI三轴评分；如取得KFP-PCSDI授权原题，可直接替换本配置，接口不变。",
            "requiredAnswerCount": len(self.items),
            "items": [
                {
                    "id": item.id,
                    "text": item.text,
                    "axis": item.axis,
                    "boundary": item.boundary,
                    "options": [{"id": option.id, "label": option.label} for option in item.options],
                }
                for item in self.items
            ],
        }


def _opt(id_: str, label: str, **scores: float) -> QuestionnaireOption:
    return QuestionnaireOption(id_, label, scores)


QUESTIONNAIRE = Questionnaire(
    (
        QuestionnaireItem("q01", "素颜底色更接近？", "hue", (_opt("warm", "黄底/杏蜜桃感", warm=2.0), _opt("cool", "蓝粉底/玫瑰感", cool=2.0), _opt("uncertain", "不明显", warm=0.3, cool=0.3))),
        QuestionnaireItem("q02", "哪类白色更显气色？", "hue", (_opt("warm", "奶油白/暖白", warm=1.5), _opt("cool", "冷白/瓷白", cool=1.5), _opt("uncertain", "差异小", warm=0.2, cool=0.2))),
        QuestionnaireItem("q03", "饰品更适合？", "hue", (_opt("warm", "金色/香槟金", warm=1.4), _opt("cool", "银色/白金", cool=1.4), _opt("uncertain", "都可以", warm=0.2, cool=0.2))),
        QuestionnaireItem("q04", "唇色更贴脸？", "hue", (_opt("warm", "珊瑚/杏/橘棕", warm=1.5), _opt("cool", "玫瑰/豆沙/莓色", cool=1.5), _opt("uncertain", "取决于浓淡", warm=0.2, cool=0.2))),
        QuestionnaireItem("q05", "橙色、姜黄上身效果？", "hue", (_opt("warm", "显精神且融合", warm=1.2), _opt("cool", "发黄发脏", cool=1.2), _opt("uncertain", "不稳定", warm=0.1, cool=0.1))),
        QuestionnaireItem("q06", "蓝紫、冷玫色上身效果？", "hue", (_opt("cool", "更清透干净", cool=1.2), _opt("warm", "发灰发冷", warm=1.2), _opt("uncertain", "不稳定", warm=0.1, cool=0.1))),
        QuestionnaireItem("q07", "底妆最常见问题？", "hue", (_opt("warm", "粉调发灰", warm=1.2), _opt("cool", "黄调发土发暗", cool=1.2), _opt("uncertain", "主要是深浅问题", light=0.2, deep=0.2))),
        QuestionnaireItem("q08", "面部整体明度观感？", "value", (_opt("light", "轻浅透明", light=1.6, contrast_low=0.3), _opt("deep", "深厚轮廓强", deep=1.6, contrast_high=0.3), _opt("mid", "中等", light=0.3, deep=0.3))),
        QuestionnaireItem("q09", "接近黑色的深色上身？", "value", (_opt("deep", "能撑住显精神", deep=1.2, contrast_high=0.6), _opt("light", "压脸显沉", light=1.2, contrast_low=0.5), _opt("mid", "只能小面积", deep=0.2))),
        QuestionnaireItem("q10", "浅粉、浅蓝、浅杏上身？", "value", (_opt("light", "更轻盈干净", light=1.2), _opt("deep", "显寡淡", deep=1.0), _opt("mid", "需要搭配", contrast_high=0.2))),
        QuestionnaireItem("q11", "瞳色与肤色的明暗差？", "value", (_opt("deep", "差异明显", deep=1.1, contrast_high=1.0), _opt("light", "整体浅柔", light=1.1, contrast_low=0.8), _opt("mid", "中等", light=0.2, deep=0.2))),
        QuestionnaireItem("q12", "底妆完成感更适合？", "value", (_opt("light", "轻薄透亮", light=0.9), _opt("deep", "遮盖轮廓厚度", deep=0.9, contrast_high=0.3), _opt("mid", "自然中等", light=0.2, deep=0.2))),
        QuestionnaireItem("q13", "高对比黑白搭配？", "contrast", (_opt("high", "利落清晰", contrast_high=1.3, deep=0.3), _opt("low", "太硬抢脸", contrast_low=1.2, light=0.2), _opt("mid", "需降低面积", contrast_low=0.2))),
        QuestionnaireItem("q14", "同色系更适合？", "value", (_opt("light", "浅色淡色", light=1.2), _opt("deep", "深色浓色", deep=1.2), _opt("mid", "中间色", light=0.2, deep=0.2))),
        QuestionnaireItem("q15", "高饱和鲜艳色上身？", "chroma", (_opt("bright", "脸更亮精神强", bright=1.6, contrast_high=0.8), _opt("soft", "颜色抢脸显累", soft=1.3, contrast_low=0.4), _opt("mid", "小面积可以", bright=0.2, soft=0.2))),
        QuestionnaireItem("q16", "灰调雾面低饱和色上身？", "chroma", (_opt("soft", "融合高级", soft=1.5, contrast_low=0.6), _opt("bright", "显脏显暗", bright=1.2), _opt("mid", "看冷暖", warm=0.1, cool=0.1))),
        QuestionnaireItem("q17", "妆容边界更适合？", "contrast", (_opt("bright", "清晰眼线和唇色", bright=1.1, contrast_high=0.8), _opt("soft", "柔雾晕染", soft=1.1, contrast_low=0.8), _opt("mid", "适中", bright=0.2, soft=0.2))),
        QuestionnaireItem("q18", "纯色块与混灰色块？", "chroma", (_opt("bright", "纯净清亮", bright=1.3), _opt("soft", "掺灰低饱和", soft=1.3), _opt("mid", "都不能极端", bright=0.2, soft=0.2))),
        QuestionnaireItem("q19", "素颜色彩第一印象？", "chroma", (_opt("bright", "鲜明锐利有对比", bright=1.1, contrast_high=0.9), _opt("soft", "朦胧柔和雾面", soft=1.1, contrast_low=0.9), _opt("mid", "不极端", bright=0.2, soft=0.2))),
        QuestionnaireItem("q20", "柔夏/柔秋边界：哪组更贴脸？", "boundary", (_opt("soft_summer", "灰粉、雾蓝、冷豆沙", cool=1.6, soft=0.8), _opt("soft_autumn", "陶土、灰橄榄、雾驼", warm=1.6, soft=0.8), _opt("uncertain", "都一般", soft=0.4)), "soft_summer_vs_soft_autumn"),
        QuestionnaireItem("q21", "亮春/亮冬边界：哪组更贴脸？", "boundary", (_opt("bright_spring", "番茄红、亮珊瑚、清亮黄绿", warm=1.6, bright=0.8), _opt("bright_winter", "蓝调红、宝石蓝、冷玫红", cool=1.6, bright=0.8), _opt("uncertain", "只能小面积", bright=0.4)), "bright_spring_vs_bright_winter"),
    )
)


DEFAULT_THRESHOLDS: dict[str, float] = {
    # Lab calibration values are centralized here so official numeric cutoffs can
    # replace them without changing the KCI branch code.
    "lab_b_center": 15.5,
    "lab_b_band": 3.8,
    "lab_l_center": 63.0,
    "lab_l_band": 8.0,
    "chroma_center": 20.0,
    "chroma_band": 5.5,
    "contrast_l_center": 6.0,
    "contrast_l_band": 3.0,
    "light_cutoff": 0.38,
    "deep_cutoff": -0.38,
    "high_saturation_cutoff": 0.42,
    "low_saturation_cutoff": -0.38,
    "lowest_saturation_cutoff": -0.65,
    "high_contrast_cutoff": 0.42,
    "low_contrast_cutoff": -0.30,
    "extreme_contrast_cutoff": 0.62,
    "extreme_cool_cutoff": -0.62,
    "dimension_confidence_floor": 0.18,
}
