"""Offline multilingual plain-language explanation templates (EN, HI, TE)."""

from __future__ import annotations

from typing import Literal

Lang = Literal["en", "hi", "te"]

FEATURE_LABELS: dict[str, dict[str, str]] = {
    "income_regularity_cv": {
        "en": "Income Regularity",
        "hi": "आय की नियमितता",
        "te": "ఆదాయ క్రమబద్ధత",
    },
    "avg_income_gap_days": {
        "en": "Income Cycle Interval",
        "hi": "आय का अंतराल",
        "te": "ఆదాయ విరామం",
    },
    "avg_monthly_balance": {
        "en": "Average Monthly Balance",
        "hi": "औसत मासिक शेष",
        "te": "సగటు నెలవారీ నిల్వ",
    },
    "min_monthly_balance": {
        "en": "Minimum Balance Cushion",
        "hi": "न्यूनतम शेष सुरक्षा",
        "te": "కనీస నిల్వ భద్రత",
    },
    "low_balance_days": {
        "en": "Low-Balance Days",
        "hi": "कम शेष वाले दिन",
        "te": "తక్కువ నిల్వ రోజులు",
    },
    "bill_timeliness_ratio": {
        "en": "Bill & Rent Timeliness",
        "hi": "बिल और किराया समयबद्धता",
        "te": "బిల్లు మరియు అద్దె సమయపాలన",
    },
    "expense_to_income_ratio": {
        "en": "Expense-to-Income Ratio",
        "hi": "खर्च-से-आय अनुपात",
        "te": "ఖర్చు-ఆదాయ నిష్పత్తి",
    },
    "savings_rate": {
        "en": "Monthly Savings Rate",
        "hi": "मासिक बचत दर",
        "te": "నెలవారీ పొదుపు రేటు",
    },
    "weekly_cashflow_volatility": {
        "en": "Weekly Cash-Flow Stability",
        "hi": "साप्ताहिक नकदी प्रवाह स्थिरता",
        "te": "వారపు నగదు ప్రవాహ స్థిరత్వం",
    },
    "txn_diversity_score": {
        "en": "Spending Category Diversity",
        "hi": "लेन-देन विविधता",
        "te": "లావాదేవీ వైవిధ్యం",
    },
    "counterparty_stability": {
        "en": "Recurring Counterparties",
        "hi": "नियमित संपर्क स्थिरता",
        "te": "పునరావృత లావాదేవీ స్థిరత్వం",
    },
    "months_of_data": {
        "en": "History Depth (Months)",
        "hi": "डेटा अवधि (महीने)",
        "te": "డేటా చరిత్ర (నెలలు)",
    },
    "txn_count": {
        "en": "Transaction Volume",
        "hi": "लेन-देन की संख्या",
        "te": "లావాదేవీల సంఖ్య",
    },
}


def format_factor_sentence(
    feature: str,
    value: float,
    points: int,
    lang: str = "en",
) -> str:
    """Return a plain-language sentence explaining a factor's point contribution."""
    l = lang if lang in ("en", "hi", "te") else "en"
    sign = f"+{points}" if points >= 0 else f"{points}"
    is_pos = points >= 0

    if feature == "bill_timeliness_ratio":
        pct = int(round(value * 100))
        if is_pos:
            return {
                "en": f"You paid {pct}% of your utility and rent bills on or before due dates ({sign} pts).",
                "hi": f"आपने अपने {pct}% बिजली/फोन बिल और किराया समय पर चुकाए ({sign} अंक)।",
                "te": f"మీరు {pct}% యుటిలిటీ మరియు అద్దె బిల్లులను గడువులోపు చెల్లించారు ({sign} పాయింట్లు).",
            }[l]
        return {
            "en": f"Only {pct}% of your bills were paid on time, which lowers reliability ({sign} pts).",
            "hi": f"केवल {pct}% बिल समय पर चुकाए गए, जिससे विश्वसनीयता कम हुई ({sign} अंक)।",
            "te": f"కేవలం {pct}% బిల్లులు మాత్రమే సమయానికి చెల్లించబడ్డాయి ({sign} పాయింట్లు).",
        }[l]

    if feature in ("income_regularity_cv", "avg_income_gap_days"):
        if feature == "avg_income_gap_days":
            days = int(round(value))
            if is_pos:
                return {
                    "en": f"Your income arrives on a steady ~{days}-day cycle ({sign} pts).",
                    "hi": f"आपकी आय लगभग हर {days} दिन में नियमित रूप से आती है ({sign} अंक)।",
                    "te": f"మీ ఆదాయం దాదాపు ప్రతి {days} రోజులకు క్రమంగా వస్తోంది ({sign} పాయింట్లు).",
                }[l]
            return {
                "en": f"Gaps between income inflows average {days} days, creating uncertainty ({sign} pts).",
                "hi": f"आय के बीच औसत {days} दिन का अंतराल अनिश्चितता बढ़ाता है ({sign} अंक)।",
                "te": f"ఆదాయాల మధ్య సగటున {days} రోజుల విరామం అనిశ్చితిని పెంచుతోంది ({sign} పాయింట్లు).",
            }[l]
        if is_pos:
            return {
                "en": f"Your monthly inflows are consistent (variation {value:.2f}) ({sign} pts).",
                "hi": f"आपकी मासिक आय में अच्छी स्थिरता है (विचलन {value:.2f}) ({sign} अंक)।",
                "te": f"మీ నెలవారీ ఆదాయం స్థిరంగా ఉంది (తేడా {value:.2f}) ({sign} పాయింట్లు).",
            }[l]
        return {
            "en": f"Irregular monthly income swings (variation {value:.2f}) increase repayment risk ({sign} pts).",
            "hi": f"मासिक आय में उतार-चढ़ाव ({value:.2f}) जोखिम बढ़ाता है ({sign} अंक)।",
            "te": f"నెలవారీ ఆదాయంలో హెచ్చుతగ్గులు ({value:.2f}) రిస్క్‌ను పెంచుతాయి ({sign} పాయింట్లు).",
        }[l]

    if feature in ("avg_monthly_balance", "min_monthly_balance"):
        amt = int(round(value))
        label = FEATURE_LABELS[feature][l]
        if is_pos:
            return {
                "en": f"Healthy {label.lower()} of ₹{amt:,} provides a strong repayment buffer ({sign} pts).",
                "hi": f"₹{amt:,} का अच्छा {label} भुगतान सुरक्षा देता है ({sign} अंक)।",
                "te": f"₹{amt:,} యొక్క బలమైన {label} తిరిగి చెల్లింపు భద్రతను ఇస్తుంది ({sign} పాయింట్లు).",
            }[l]
        return {
            "en": f"Low {label.lower()} (₹{amt:,}) leaves limited cushion for unexpected expenses ({sign} pts).",
            "hi": f"कम {label} (₹{amt:,}) अचानक खर्चों के लिए कम सुरक्षा छोड़ता है ({sign} अंक)।",
            "te": f"తక్కువ {label} (₹{amt:,}) అనుకోని ఖర్చులకు తక్కువ రక్షణను ఇస్తుంది ({sign} పాయింట్లు).",
        }[l]

    if feature == "low_balance_days":
        days = int(round(value))
        if is_pos:
            return {
                "en": f"Only {days} days spent below the ₹500 balance threshold ({sign} pts).",
                "hi": f"₹500 से कम शेष वाले दिन केवल {days} रहे ({sign} अंक)।",
                "te": f"₹500 కంటే తక్కువ నిల్వ ఉన్న రోజులు కేవలం {days} మాత్రమే ({sign} పాయింట్లు).",
            }[l]
        return {
            "en": f"Account dipped below ₹500 on {days} days, signaling tight liquidity ({sign} pts).",
            "hi": f"{days} दिनों तक खाता ₹500 से नीचे रहा, जो नकदी दबाव दिखाता है ({sign} अंक)।",
            "te": f"{days} రోజులు ఖాతా ₹500 కంటే తక్కువకు పడిపోయింది ({sign} పాయింట్లు).",
        }[l]

    if feature in ("expense_to_income_ratio", "savings_rate"):
        pct = int(round(value * 100))
        label = FEATURE_LABELS[feature][l]
        if is_pos:
            return {
                "en": f"Balanced {label.lower()} ({pct}%) supports steady debt servicing ({sign} pts).",
                "hi": f"संतुलित {label} ({pct}%) नियमित भुगतान में मदद करता है ({sign} अंक)।",
                "te": f"సమతుల్యమైన {label} ({pct}%) చెల్లింపు సామర్థ్యాన్ని బలపరుస్తుంది ({sign} పాయింట్లు).",
            }[l]
        return {
            "en": f"High spending relative to income ({label.lower()}: {pct}%) reduces buffer ({sign} pts).",
            "hi": f"आय की तुलना में अधिक खर्च ({label}: {pct}%) बचत कम करता है ({sign} अंक)।",
            "te": f"ఆదాయంతో పోలిస్తే ఎక్కువ ఖర్చు ({label}: {pct}%) మిగులును తగ్గిస్తుంది ({sign} పాయింట్లు).",
        }[l]

    # Generic fallback for volatility, diversity, counterparty stability, months, txn_count
    label = FEATURE_LABELS.get(feature, {}).get(l, feature)
    if is_pos:
        return {
            "en": f"Strong {label.lower()} ({value:.2f}) positively supports your credit profile ({sign} pts).",
            "hi": f"मजबूत {label} ({value:.2f}) आपके स्कोर को सकारात्मक सहारा देता है ({sign} अंक)।",
            "te": f"బలమైన {label} ({value:.2f}) మీ క్రెడిట్ ప్రొఫైల్‌కు మద్దతు ఇస్తుంది ({sign} పాయింట్లు).",
        }[l]
    return {
        "en": f"{label} ({value:.2f}) is currently weighing down your score ({sign} pts).",
        "hi": f"{label} ({value:.2f}) अभी आपके स्कोर पर नकारात्मक प्रभाव डाल रहा है ({sign} अंक)।",
        "te": f"{label} ({value:.2f}) ప్రస్తుతం మీ స్కోర్‌పై ప్రతికూల ప్రభావం చూపుతోంది ({sign} పాయింట్లు).",
    }[l]


def get_confidence_text(confidence: str, months: float, txn_count: int, lang: str = "en") -> str:
    """Return an honest, plain-language confidence explanation."""
    l = lang if lang in ("en", "hi", "te") else "en"
    if confidence == "Low":
        return {
            "en": f"Thin file ({months:.1f} months, {txn_count} txns). Confidence is low — upload 3+ months of statements for a firmer score.",
            "hi": f"कम डेटा ({months:.1f} महीने, {txn_count} लेन-देन)। विश्वास स्तर कम है — बेहतर सटीकता के लिए 3+ महीने का डेटा अपलोड करें।",
            "te": f"తక్కువ డేటా ({months:.1f} నెలలు, {txn_count} లావాదేవీలు). నమ్మకం తక్కువగా ఉంది — మెరుగైన స్కోర్ కోసం 3+ నెలల డేటాను అప్‌లోడ్ చేయండి.",
        }[l]
    if confidence == "Medium":
        return {
            "en": f"Moderate history ({months:.1f} months, {txn_count} txns). Adding 6 months of history will raise confidence.",
            "hi": f"मध्यम इतिहास ({months:.1f} महीने, {txn_count} लेन-देन)। 6 महीने का डेटा जोड़ने से विश्वास बढ़ेगा।",
            "te": f"మధ్యస్థ చరిత్ర ({months:.1f} నెలలు, {txn_count} లావాదేవీలు). 6 నెలల చరిత్రతో నమ్మకం పెరుగుతుంది.",
        }[l]
    return {
        "en": f"High confidence based on {months:.1f} months and {txn_count} verified transactions.",
        "hi": f"{months:.1f} महीने और {txn_count} लेन-देन के आधार पर उच्च विश्वास स्तर।",
        "te": f"{months:.1f} నెలలు మరియు {txn_count} లావాదేవీల ఆధారంగా అధిక నమ్మకం.",
    }[l]
