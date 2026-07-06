-- 分型判定依据：韩国KFP研究院 KCI十二分型发明专利 专利号 10-2019-0081876
-- 肤色LAB实测阈值来源期刊：DOI:10.52660/JKSC.2022.28.5.1084
-- 色彩空间：CIE1976 L*a*b*，测量光源D65 6500K标准自然光
-- 判定优先级：冷暖(b轴) → 明度(L) → 饱和度/对比度(柔/亮)
-- 体系说明：韩式KCI体系，非欧美十二季色彩体系，分型逻辑独立

CREATE TABLE kci_color_types (
    code VARCHAR(40) PRIMARY KEY,
    name_zh VARCHAR(40) NOT NULL,
    name_en VARCHAR(80) NOT NULL,
    family VARCHAR(8) NOT NULL CHECK (family IN ('warm', 'cool')),
    definition TEXT NOT NULL,
    fit_colors JSONB NOT NULL,
    avoid_colors JSONB NOT NULL,
    styling TEXT NOT NULL,
    makeup TEXT NOT NULL,
    hair TEXT NOT NULL,
    jewelry TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT no_western_true_names CHECK (
        name_en NOT ILIKE '%true%' AND name_en NOT ILIKE '%neutral%'
    )
);

CREATE TABLE kci_questionnaire_items (
    id VARCHAR(16) PRIMARY KEY,
    ordinal SMALLINT NOT NULL UNIQUE CHECK (ordinal BETWEEN 1 AND 21),
    text TEXT NOT NULL,
    axis VARCHAR(20) NOT NULL CHECK (axis IN ('hue', 'value', 'chroma', 'contrast', 'boundary')),
    boundary VARCHAR(80),
    source_mode VARCHAR(40) NOT NULL DEFAULT 'configurable',
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE kci_questionnaire_options (
    id BIGSERIAL PRIMARY KEY,
    question_id VARCHAR(16) NOT NULL REFERENCES kci_questionnaire_items(id) ON DELETE CASCADE,
    option_id VARCHAR(40) NOT NULL,
    label TEXT NOT NULL,
    warm NUMERIC(6,3) NOT NULL DEFAULT 0,
    cool NUMERIC(6,3) NOT NULL DEFAULT 0,
    light NUMERIC(6,3) NOT NULL DEFAULT 0,
    deep NUMERIC(6,3) NOT NULL DEFAULT 0,
    bright NUMERIC(6,3) NOT NULL DEFAULT 0,
    soft NUMERIC(6,3) NOT NULL DEFAULT 0,
    contrast_high NUMERIC(6,3) NOT NULL DEFAULT 0,
    contrast_low NUMERIC(6,3) NOT NULL DEFAULT 0,
    UNIQUE (question_id, option_id)
);

CREATE TABLE diagnosis_sessions (
    id UUID PRIMARY KEY,
    client_id VARCHAR(120),
    source VARCHAR(20) NOT NULL CHECK (source IN ('questionnaire', 'photo', 'combined')),
    frontend_channel VARCHAR(40) NOT NULL DEFAULT 'wechat_h5_link',
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE diagnosis_answers (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES diagnosis_sessions(id) ON DELETE CASCADE,
    question_id VARCHAR(16) NOT NULL REFERENCES kci_questionnaire_items(id),
    option_id VARCHAR(40) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (session_id, question_id)
);

CREATE TABLE photo_lab_metrics (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES diagnosis_sessions(id) ON DELETE CASCADE,
    roi_policy VARCHAR(80) NOT NULL DEFAULT 'fixed_forehead_left_jaw_right_jaw',
    illuminant VARCHAR(20) NOT NULL DEFAULT 'D65_6500K',
    l_mean NUMERIC(8,4) NOT NULL,
    a_mean NUMERIC(8,4) NOT NULL,
    b_mean NUMERIC(8,4) NOT NULL,
    chroma_mean NUMERIC(8,4) NOT NULL,
    contrast_l NUMERIC(8,4) NOT NULL,
    sample_pixels INTEGER NOT NULL CHECK (sample_pixels > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE eye_feature_observations (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES diagnosis_sessions(id) ON DELETE CASCADE,
    pupil_color VARCHAR(40) NOT NULL CHECK (pupil_color IN ('black', 'dark_brown', 'medium_brown', 'light_brown', 'gray_brown', 'uncertain')),
    pupil_clarity VARCHAR(40) NOT NULL CHECK (pupil_clarity IN ('clear_high_contrast', 'medium', 'soft_muddy', 'uncertain')),
    role_note TEXT NOT NULL DEFAULT 'pupil color and clarity calibrate eye contrast and boundary checks; only face and eye inputs are classification inputs',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE diagnosis_results (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES diagnosis_sessions(id) ON DELETE CASCADE,
    type_code VARCHAR(40) NOT NULL REFERENCES kci_color_types(code),
    confidence NUMERIC(6,4) NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    hue_warm_cool NUMERIC(7,4) NOT NULL,
    value_light_deep NUMERIC(7,4) NOT NULL,
    chroma_bright_soft NUMERIC(7,4) NOT NULL,
    contrast_high_low NUMERIC(7,4) NOT NULL,
    eye_feature_calibration JSONB NOT NULL DEFAULT '{}'::jsonb,
    boundary_checks JSONB NOT NULL DEFAULT '[]'::jsonb,
    trace JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE report_exports (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES diagnosis_sessions(id) ON DELETE CASCADE,
    result_id BIGINT NOT NULL REFERENCES diagnosis_results(id) ON DELETE CASCADE,
    format VARCHAR(12) NOT NULL CHECK (format IN ('pdf')),
    patent_citation TEXT NOT NULL DEFAULT 'KFP KCI patent 10-2019-0081876',
    paper_citation TEXT NOT NULL DEFAULT 'JKSC DOI:10.52660/JKSC.2022.28.5.1084',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
