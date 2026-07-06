# KFP-KCI 12 Type Backend

Backend-only API for an external WeChat-style H5 frontend.

## Endpoints

- `GET /api/v1/questionnaire`
- `POST /api/v1/diagnosis/questionnaire`
- `POST /api/v1/diagnosis/photo`
- `POST /api/v1/diagnosis/combined`
- `GET /api/v1/kci/types`
- `GET /api/v1/kci/types/{code}`
- `POST /api/v1/reports/pdf`

`POST /api/v1/diagnosis/photo-file` intentionally rejects final diagnosis because multipart image upload alone cannot carry the required eye features. Use `/diagnosis/photo` with `imageBase64` and `eyeFeatures`.

## Three-Factor Diagnosis

Photo diagnosis is implemented as a face + eye KFP-KCI path:

- Face Lab `b*`: warm/cool base from forehead + left/right jaw average.
- Face Lab `L*`: light/deep value from the same facial ROI set.
- Chroma + pixel standard deviation: bright/soft and contrast level.
- Pupil color/clarity from the face/eye photo: clear-vs-muddy contrast calibration and boundary locking.

Only face/eye inputs are accepted for classification. The frontend should collect a face/eye photo and optional face ROI boxes.

## Run

```powershell
cd D:\skin-tone-analysis\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Test

```powershell
cd D:\skin-tone-analysis
$env:PYTHONPATH = "backend"
python -m unittest discover -s backend/tests
```

## Required Code Provenance

```text
分型依据：KFP 10-2019-0081876发明专利，面部LAB+瞳色判定体系
采样规范：面部多点取均值，瞳色辅助校准，躯干皮肤不参与运算
肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
判定优先级：面部冷暖(b轴) → 面部明度(L) → 饱和度/对比度 → 瞳色二次校验锁定12亚型
```

The numeric cutoffs remain centralized in `app/kci/constants.py` so licensed official threshold tables can replace defaults without changing API contracts.
