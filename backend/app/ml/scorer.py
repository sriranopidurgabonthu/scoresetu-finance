"""Scoring, SHAP explainability, improvement roadmap, and lender decision support."""

from __future__ import annotations

from functools import lru_cache
from typing import Any
import joblib
import numpy as np
import pandas as pd

from app.config import MODEL_PATH, MODEL_VERSION, SCORE_MAX, SCORE_MIN
from app.features.extractor import FEATURE_COLUMNS
from app.ml.i18n import FEATURE_LABELS, format_factor_sentence, get_confidence_text
from app.schemas import (
    FactorContribution,
    FeatureVector,
    LenderSummary,
    RoadmapAction,
)


@lru_cache(maxsize=1)
def load_model_bundle() -> dict[str, Any]:
    """Load trained model, SHAP explainer, and fairness metadata from disk."""
    if not MODEL_PATH.exists():
        raise RuntimeError(
            f"Model artifact not found at {MODEL_PATH}. Run `python -m app.ml.train` first."
        )
    return joblib.load(MODEL_PATH)


def _risk_band(score: int) -> str:
    if score >= 720:
        return "Low"
    if score >= 560:
        return "Medium"
    return "High"


def _confidence_level(months: float, txn_count: int) -> str:
    if months < 2.0 or txn_count < 15:
        return "Low"
    if months < 4.0 or txn_count < 30:
        return "Medium"
    return "High"


def _build_roadmap(features: dict[str, float], lang: str = "en") -> list[RoadmapAction]:
    """Generate top 3 personalized improvement actions with estimated point gains."""
    candidates: list[RoadmapAction] = []

    if features["bill_timeliness_ratio"] < 0.95:
        gap = 0.95 - features["bill_timeliness_ratio"]
        gain = int(max(12, min(55, round(gap * 110))))
        candidates.append(
            RoadmapAction(
                action_id="bill_timeliness",
                title={
                    "en": "Pay utility & rent bills on or before due date",
                    "hi": "बिजली, फोन और किराया समय पर चुकाएं",
                    "te": "యుటిలిటీ మరియు అద్దె బిల్లులను గడువులోపు చెల్లించండి",
                }[lang],
                description={
                    "en": f"Raising on-time bill payments from {int(features['bill_timeliness_ratio']*100)}% to 95%+ builds strong repayment trust.",
                    "hi": f"समय पर बिल भुगतान {int(features['bill_timeliness_ratio']*100)}% से बढ़ाकर 95%+ करने से भरोसा मजबूत होता है।",
                    "te": f"సమయానికి బిల్లు చెల్లింపులను {int(features['bill_timeliness_ratio']*100)}% నుండి 95%+ కు పెంచడం నమ్మకాన్ని పెంచుతుంది.",
                }[lang],
                estimated_gain=gain,
                horizon="1–2 months",
            )
        )

    if features["min_monthly_balance"] < 2000 or features["low_balance_days"] > 5:
        gain = 28 if features["low_balance_days"] > 10 else 18
        candidates.append(
            RoadmapAction(
                action_id="balance_cushion",
                title={
                    "en": "Maintain a ₹2,000+ minimum balance cushion",
                    "hi": "कम से कम ₹2,000 का न्यूनतम शेष बनाए रखें",
                    "te": "కనీసం ₹2,000 నిల్వ భద్రతను నిర్వహించండి",
                }[lang],
                description={
                    "en": f"Reducing days below ₹500 (currently {int(features['low_balance_days'])} days) shows stronger liquidity.",
                    "hi": f"₹500 से कम शेष वाले दिन ({int(features['low_balance_days'])} दिन) कम करने से नकदी स्थिरता दिखती है।",
                    "te": f"₹500 కంటే తక్కువ నిల్వ రోజులను ({int(features['low_balance_days'])} రోజులు) తగ్గించడం స్థిరత్వాన్ని చూపుతుంది.",
                }[lang],
                estimated_gain=gain,
                horizon="1–3 months",
            )
        )

    if features["expense_to_income_ratio"] > 0.78:
        gain = int(max(15, min(42, round((features["expense_to_income_ratio"] - 0.72) * 80))))
        candidates.append(
            RoadmapAction(
                action_id="expense_ratio",
                title={
                    "en": "Trim discretionary outflows by 10–15%",
                    "hi": "गैर-जरूरी खर्चों में 10–15% की कमी करें",
                    "te": "అదనపు ఖర్చులను 10–15% తగ్గించండి",
                }[lang],
                description={
                    "en": f"Lowering your expense-to-income ratio from {int(features['expense_to_income_ratio']*100)}% toward 72% improves monthly savings.",
                    "hi": f"खर्च-से-आय अनुपात {int(features['expense_to_income_ratio']*100)}% से घटाकर 72% के करीब लाने से बचत बढ़ती है।",
                    "te": f"ఖర్చు-ఆదాయ నిష్పత్తిని {int(features['expense_to_income_ratio']*100)}% నుండి 72% వైపు తగ్గించడం పొదుపును పెంచుతుంది.",
                }[lang],
                estimated_gain=gain,
                horizon="2–3 months",
            )
        )

    if features["income_regularity_cv"] > 0.25:
        candidates.append(
            RoadmapAction(
                action_id="income_smoothing",
                title={
                    "en": "Route all gig/UPI earnings into one primary account",
                    "hi": "सभी UPI/गिग आय एक ही मुख्य खाते में प्राप्त करें",
                    "te": "అన్ని UPI/గిగ్ ఆదాయాలను ఒకే ప్రధాన ఖాతాలోకి పొందండి",
                }[lang],
                description={
                    "en": "Consolidating weekly payouts reduces apparent cash-flow volatility and improves income regularity.",
                    "hi": "सभी आय एक खाते में रखने से नकदी प्रवाह की अस्थिरता कम दिखती है।",
                    "te": "అన్ని ఆదాయాలను ఒకే ఖాతాలో ఉంచడం వలన నగదు ప్రవాహ స్థిరత్వం మెరుగుపడుతుంది.",
                }[lang],
                estimated_gain=22,
                horizon="2–4 months",
            )
        )

    if features["months_of_data"] < 4.0:
        candidates.append(
            RoadmapAction(
                action_id="data_depth",
                title={
                    "en": "Share 4–6 months of continuous UPI/bank statements",
                    "hi": "4–6 महीने का निरंतर बैंक/UPI विवरण साझा करें",
                    "te": "4–6 నెలల నిరంతర బ్యాంక్/UPI స్టేట్‌మెంట్‌లను పంచుకోండి",
                }[lang],
                description={
                    "en": "More transaction history raises model confidence and unlocks higher recommended credit limits.",
                    "hi": "अधिक इतिहास से मॉडल का विश्वास बढ़ता है और बेहतर ऋण सीमा मिलती है।",
                    "te": "ఎక్కువ చరిత్ర మోడల్ నమ్మకాన్ని పెంచుతుంది మరియు మెరుగైన రుణ పరిమితిని అందిస్తుంది.",
                }[lang],
                estimated_gain=16,
                horizon="Immediate (if available)",
            )
        )

    # Always return top 3 sorted by estimated gain
    candidates.sort(key=lambda a: a.estimated_gain, reverse=True)
    if len(candidates) < 3:
        candidates.append(
            RoadmapAction(
                action_id="maintain_discipline",
                title={
                    "en": "Keep consistent monthly savings & recurring utility payments",
                    "hi": "नियमित मासिक बचत और बिल भुगतान जारी रखें",
                    "te": "స్థిరమైన నెలవారీ పొదుపు మరియు బిల్లు చెల్లింపులను కొనసాగించండి",
                }[lang],
                description={
                    "en": "Sustaining your current positive cash-flow habits will gradually lift your score.",
                    "hi": "आपकी वर्तमान अच्छी वित्तीय आदतें धीरे-धीरे स्कोर को और बेहतर बनाएंगी।",
                    "te": "మీ ప్రస్తుత మంచి ఆర్థిక అలవాట్లు క్రమంగా మీ స్కోర్‌ను మరింత పెంచుతాయి.",
                }[lang],
                estimated_gain=10,
                horizon="3 months",
            )
        )
    return candidates[:3]


def _build_lender_summary(
    score: int,
    risk_band: str,
    confidence: str,
    features: dict[str, float],
    top_negative: list[FactorContribution],
) -> LenderSummary:
    """Create decision-support summary for lenders (human stays in the loop)."""
    if risk_band == "Low":
        limit = 50000 if features["avg_monthly_balance"] > 5000 else 30000
        tenure = 12
    elif risk_band == "Medium":
        limit = 20000 if features["avg_monthly_balance"] > 3000 else 12000
        tenure = 6
    else:
        limit = 5000
        tenure = 3

    if confidence == "Low":
        limit = min(limit, 8000)

    risk_flags: list[str] = []
    if confidence == "Low":
        risk_flags.append("Thin-file history (<2 months or <15 transactions)")
    if features["bill_timeliness_ratio"] < 0.75:
        risk_flags.append(f"Delayed bill/rent payments ({int(features['bill_timeliness_ratio']*100)}% on-time)")
    if features["low_balance_days"] > 10:
        risk_flags.append(f"Frequent low-balance days ({int(features['low_balance_days'])} days < ₹500)")
    if features["expense_to_income_ratio"] > 0.95:
        risk_flags.append(f"High expense-to-income ratio ({int(features['expense_to_income_ratio']*100)}%)")
    if features["income_regularity_cv"] > 0.40:
        risk_flags.append("High monthly income volatility")

    adverse_notice = None
    if score < 600:
        reasons = "; ".join(f.explanation for f in top_negative[:2])
        adverse_notice = (
            f"Adverse-Action Support Notice: Score ({score}/900) falls in the elevated-risk tier. "
            f"Key drivers: {reasons} Applicants may improve eligibility by raising on-time bill payments "
            f"and maintaining a minimum balance buffer over the next 60–90 days."
        )

    return LenderSummary(
        recommended_limit_inr=limit,
        recommended_tenure_months=tenure,
        confidence=confidence,  # type: ignore[arg-type]
        decision_framing="Decision-support estimate only. Final underwriting approval remains with the lender.",
        risk_flags=risk_flags,
        adverse_action_notice=adverse_notice,
    )


def score_features(
    features: dict[str, float] | FeatureVector,
    lang: str = "en",
) -> dict[str, Any]:
    """Run ML scoring + SHAP point attribution + roadmap + lender summary."""
    bundle = load_model_bundle()
    model = bundle["model"]
    explainer = bundle["explainer"]

    feat_dict = features.model_dump() if isinstance(features, FeatureVector) else dict(features)
    X_row = pd.DataFrame([[feat_dict[col] for col in FEATURE_COLUMNS]], columns=FEATURE_COLUMNS)

    prob = float(model.predict_proba(X_row)[0, 1])
    score = int(np.clip(round(SCORE_MIN + (SCORE_MAX - SCORE_MIN) * prob), SCORE_MIN, SCORE_MAX))

    # Compute SHAP values in log-odds space and convert proportionally to 300-900 point space
    shap_vals = explainer.shap_values(X_row)
    if isinstance(shap_vals, list):
        shap_row = np.asarray(shap_vals[1][0], dtype=float)
        base_log_odds = float(np.asarray(explainer.expected_value[1]).item())
    else:
        arr = np.asarray(shap_vals, dtype=float)
        shap_row = arr[0] if arr.ndim == 2 else arr[0, :, 1]
        exp_val = explainer.expected_value
        base_log_odds = float(exp_val[1] if isinstance(exp_val, (list, np.ndarray)) and np.size(exp_val) > 1 else np.asarray(exp_val).item())

    base_prob = float(1.0 / (1.0 + np.exp(-base_log_odds)))
    base_score = int(round(SCORE_MIN + (SCORE_MAX - SCORE_MIN) * base_prob))
    total_delta = score - base_score
    shap_sum = float(np.sum(shap_row))

    if abs(shap_sum) > 1e-6:
        scale = total_delta / shap_sum
        # Keep scale sign positive so positive SHAP -> positive points
        if scale < 0:
            scale = 120.0
        raw_points = shap_row * scale
    else:
        raw_points = shap_row * 100.0

    l = lang if lang in ("en", "hi", "te") else "en"
    all_factors: list[FactorContribution] = []
    for idx, col in enumerate(FEATURE_COLUMNS):
        pts = int(round(float(raw_points[idx])))
        val = float(feat_dict[col])
        all_factors.append(
            FactorContribution(
                feature=col,
                label=FEATURE_LABELS[col][l],
                value=round(val, 4),
                points=pts,
                explanation=format_factor_sentence(col, val, pts, l),
            )
        )

    pos_factors = sorted([f for f in all_factors if f.points >= 0], key=lambda x: x.points, reverse=True)
    neg_factors = sorted([f for f in all_factors if f.points < 0], key=lambda x: x.points)

    # Ensure at least 3 positive/negative slots are gracefully populated if needed
    top_positive = pos_factors[:3]
    top_negative = neg_factors[:3]

    risk_band = _risk_band(score)
    confidence = _confidence_level(feat_dict["months_of_data"], int(feat_dict["txn_count"]))
    confidence_reason = get_confidence_text(
        confidence, feat_dict["months_of_data"], int(feat_dict["txn_count"]), l
    )

    roadmap = _build_roadmap(feat_dict, l)
    lender_summary = _build_lender_summary(score, risk_band, confidence, feat_dict, top_negative)

    return {
        "score": score,
        "base_score": base_score,
        "risk_band": risk_band,
        "confidence": confidence,
        "confidence_reason": confidence_reason,
        "features": FeatureVector(**feat_dict),
        "top_positive": top_positive,
        "top_negative": top_negative,
        "all_factors": sorted(all_factors, key=lambda x: abs(x.points), reverse=True),
        "roadmap": roadmap,
        "lender_summary": lender_summary,
        "model_version": bundle.get("model_version", MODEL_VERSION),
    }
