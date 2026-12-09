"""Model training, SHAP explainer setup, and synthetic fairness audit."""

from __future__ import annotations

import argparse
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
import shap

from app.config import DB_PATH, MODEL_PATH, MODEL_VERSION, SCORE_MAX, SCORE_MIN
from app.db import get_connection
from app.features.extractor import FEATURE_COLUMNS, extract_features_from_transactions


def _load_training_dataframe(db_path: Path = DB_PATH) -> pd.DataFrame:
    """Load users and compute feature matrix from SQLite transactions."""
    conn = get_connection(db_path)
    try:
        users_df = pd.read_sql_query(
            "SELECT id, persona_type, is_demo, occupation, gender, region, repayment_label FROM users",
            conn,
        )
        txns_df = pd.read_sql_query(
            "SELECT user_id, date, amount, direction, category, counterparty_type, running_balance, due_date FROM transactions",
            conn,
        )
    finally:
        conn.close()

    records: list[dict] = []
    grouped = txns_df.groupby("user_id", sort=False)
    for row in users_df.itertuples(index=False):
        if row.id in grouped.groups:
            user_txns = grouped.get_group(row.id)
            feats = extract_features_from_transactions(user_txns)
        else:
            feats = extract_features_from_transactions([])
        feats["user_id"] = row.id
        feats["occupation"] = row.occupation
        feats["gender"] = row.gender
        feats["region"] = row.region
        feats["repayment_label"] = row.repayment_label
        feats["is_demo"] = row.is_demo
        records.append(feats)

    return pd.DataFrame(records)


def _compute_fairness_report(df: pd.DataFrame, scores: np.ndarray) -> dict:
    """Compare score distributions across synthetic occupation, gender, and region groups."""
    eval_df = df.copy()
    eval_df["score"] = scores
    overall_mean = round(float(eval_df["score"].mean()), 1)

    groups_report: dict[str, list[dict]] = {}
    max_gap = 0.0

    for col in ("occupation", "gender", "region"):
        rows: list[dict] = []
        means: list[float] = []
        for val, grp in eval_df.groupby(col):
            mean_s = round(float(grp["score"].mean()), 1)
            high_rate = round(float((grp["score"] >= 720).mean() * 100), 1)
            means.append(mean_s)
            rows.append(
                {
                    "group": str(val),
                    "count": int(len(grp)),
                    "mean_score": mean_s,
                    "low_risk_pct": high_rate,
                }
            )
        gap = round(max(means) - min(means), 1) if len(means) > 1 else 0.0
        if col in ("gender", "region"):
            max_gap = max(max_gap, gap)
        groups_report[col] = rows

    # Note: occupation differences reflect underlying cash-flow behaviors, whereas
    # gender and region parity gaps should remain small (< 25 pts).
    gender_means = [r["mean_score"] for r in groups_report["gender"]]
    region_means = [r["mean_score"] for r in groups_report["region"]]
    gender_gap = round(max(gender_means) - min(gender_means), 1) if len(gender_means) > 1 else 0.0
    region_gap = round(max(region_means) - min(region_means), 1) if len(region_means) > 1 else 0.0

    status = "PASS" if max(gender_gap, region_gap) < 25.0 else "REVIEW"
    return {
        "overall_mean": overall_mean,
        "gender_gap_pts": gender_gap,
        "region_gap_pts": region_gap,
        "status": status,
        "groups": groups_report,
    }


def train_and_save_model(db_path: Path = DB_PATH, model_path: Path = MODEL_PATH) -> dict:
    """Train GradientBoostingClassifier, build SHAP TreeExplainer, and save bundle."""
    df = _load_training_dataframe(db_path)
    train_df = df[df["is_demo"] == 0].copy()

    X = train_df[FEATURE_COLUMNS].astype(float)
    y = train_df["repayment_label"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = GradientBoostingClassifier(
        n_estimators=120,
        learning_rate=0.06,
        max_depth=3,
        random_state=42,
    )
    model.fit(X_train, y_train)

    test_probs = model.predict_proba(X_test)[:, 1]
    auc = round(float(roc_auc_score(y_test, test_probs)), 4)

    explainer = shap.TreeExplainer(model)

    all_probs = model.predict_proba(X)[:, 1]
    all_scores = np.round(SCORE_MIN + (SCORE_MAX - SCORE_MIN) * all_probs).astype(int)
    fairness_report = _compute_fairness_report(train_df, all_scores)

    # Save feature medians for reference & simulation baselines
    feature_medians = {col: round(float(X[col].median()), 4) for col in FEATURE_COLUMNS}

    model_path.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "model": model,
        "explainer": explainer,
        "feature_columns": FEATURE_COLUMNS,
        "feature_medians": feature_medians,
        "model_version": MODEL_VERSION,
        "roc_auc": auc,
        "fairness_report": fairness_report,
    }
    joblib.dump(bundle, model_path)
    return {"roc_auc": auc, "fairness_status": fairness_report["status"], "n_samples": len(train_df)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train ScoreSetu ML model and SHAP explainer.")
    args = parser.parse_args()
    res = train_and_save_model()
    print(f"Trained ScoreSetu model: AUC={res['roc_auc']}, samples={res['n_samples']}, fairness={res['fairness_status']}")
