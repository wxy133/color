# Frontend Contract

Base URL in local development:

```text
http://127.0.0.1:8000/api/v1
```

## Principle

The diagnosis payload must be obtainable from a face/eye photo. Do not send non-face/body-region fields for color classification.

The backend path is:

```text
face ROI Lab b* -> face ROI Lab L* -> chroma/pixel contrast -> pupil color/clarity boundary check
```

## Fetch 21 Questions

```http
GET /questionnaire
```

Render `items[]` in order. Submit only `questionId` and selected `optionId`.

## Required Eye Features

All diagnosis endpoints require:

```json
{
  "eyeFeatures": {
    "pupilColor": "black",
    "pupilClarity": "clear_high_contrast"
  }
}
```

Allowed values:

- `pupilColor`: `black`, `dark_brown`, `medium_brown`, `light_brown`, `gray_brown`, `uncertain`
- `pupilClarity`: `clear_high_contrast`, `medium`, `soft_muddy`, `uncertain`

For soft summer/autumn and bright spring/winter boundary cases, `uncertain` eye values are rejected because final subtype locking needs pupil color and clarity.

## Questionnaire Diagnosis

```http
POST /diagnosis/questionnaire
Content-Type: application/json
```

```json
{
  "responses": [
    {"questionId": "q01", "optionId": "warm"},
    {"questionId": "q02", "optionId": "warm"}
  ],
  "eyeFeatures": {
    "pupilColor": "black",
    "pupilClarity": "clear_high_contrast"
  }
}
```

`responses` must contain exactly 21 answers.

## Photo Diagnosis

```http
POST /diagnosis/photo
Content-Type: application/json
```

```json
{
  "imageBase64": "data:image/jpeg;base64,...",
  "eyeFeatures": {
    "pupilColor": "black",
    "pupilClarity": "clear_high_contrast"
  },
  "rois": [
    {"name": "forehead", "x": 0.35, "y": 0.18, "width": 0.30, "height": 0.14},
    {"name": "left_jaw", "x": 0.20, "y": 0.64, "width": 0.18, "height": 0.18},
    {"name": "right_jaw", "x": 0.62, "y": 0.64, "width": 0.18, "height": 0.18}
  ]
}
```

`rois` is optional. If omitted, the backend samples fixed forehead + left/right jaw ROIs.

`/diagnosis/photo-file` is disabled for final diagnosis because a plain multipart image cannot carry the required eye features. Use `/diagnosis/photo`.

## Combined Diagnosis

```http
POST /diagnosis/combined
Content-Type: application/json
```

```json
{
  "responses": [
    {"questionId": "q01", "optionId": "warm"}
  ],
  "imageBase64": "data:image/jpeg;base64,...",
  "eyeFeatures": {
    "pupilColor": "black",
    "pupilClarity": "clear_high_contrast"
  }
}
```

## Result Shape

```json
{
  "typeCode": "bright_winter",
  "typeName": "Bright Winter / 亮冬",
  "family": "cool",
  "confidence": 0.82,
  "source": "photo",
  "axisScores": {
    "hueWarmCool": -0.24,
    "valueLightDeep": 0.03,
    "chromaBrightSoft": 0.76,
    "contrastHighLow": 0.81
  },
  "dimensions": {
    "hue": "cool",
    "value": "middle",
    "chroma": "bright",
    "contrast": "high"
  },
  "lab": {
    "lMean": 64.1,
    "aMean": 12.2,
    "bMean": 14.7,
    "chromaMean": 25.7,
    "contrastL": 8.9,
    "samplePixels": 4200
  },
  "eyeFeatureCalibration": {
    "axes": {
      "hue": -0.02,
      "value": -0.08,
      "chroma": 0.24,
      "contrast": 0.48
    },
    "inputs": {
      "pupilColor": "black",
      "pupilClarity": "clear_high_contrast"
    }
  },
  "boundaryChecks": [],
  "typeProfile": {},
  "trace": {}
}
```

## KCI Type Dictionary

```http
GET /kci/types
GET /kci/types/{code}
```

Valid `typeCode` values:

```text
light_spring
bright_spring
soft_warm_spring
light_autumn
soft_autumn
deep_autumn
light_summer
soft_summer
cool_summer
bright_winter
cool_winter
deep_winter
```

Do not add `True`, `Neutral`, or Western seasonal aliases in frontend copy.

## PDF Report

```http
POST /reports/pdf
Content-Type: application/json
```

Pass one diagnosis result object exactly as returned by a diagnosis endpoint:

```json
{
  "result": {
    "...": "diagnosis result payload"
  }
}
```

Response:

```text
Content-Type: application/pdf
```
