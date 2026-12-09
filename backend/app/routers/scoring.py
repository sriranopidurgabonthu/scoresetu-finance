"""Scoring, live what-if simulation, and CSV upload endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
import io
import json
import uuid
import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.db import get_connection
from app.features.extractor import FEATURE_COLUMNS, extract_features_from_transactions
from app.ml.scorer import score_features
from app.schemas import (
    FeatureVector,
    ScoreRequest,
    ScoreResponse,
    SimulateRequest,
    SimulateResponse,
    UploadResponse,
)

router = APIRouter(prefix="/api", tags=["scoring"])

REQUIRED_CSV_COLS = {"date", "amount", "direction", "category"}
ALLOWED_DIRECTIONS = {"credit", "debit"}


def _log_audit(
    user_ref: str,
    source_type: str,
    consent_granted: bool,
    result: dict,
) -> int:
    """Persist scoring event to SQLite audit_logs without storing raw account numbers."""
    conn = get_connection()
    try:
        ts = datetime.now(timezone.utc).isoformat()
        top_factors_summary = [
            {"feature": f.feature, "points": f.points}
            for f in (result["top_positive"] + result["top_negative"])
        ]
        cur = conn.execute(
            """
            INSERT INTO audit_logs (
                timestamp, user_ref, source_type, consent_granted,
                model_version, features_json, score, risk_band, confidence, top_factors_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ts,
                user_ref,
                source_type,
                1 if consent_granted else 0,
                result["model_version"],
                json.dumps(result["features"].model_dump()),
                result["score"],
                result["risk_band"],
                result["confidence"],
                json.dumps(top_factors_summary),
            ),
        )
        conn.commit()
        return int(cur.lastrowid or 0)
    finally:
        conn.close()


@router.post("/score", response_model=ScoreResponse)
def compute_score(req: ScoreRequest) -> ScoreResponse:
    """Compute explainable credit score for a demo persona or uploaded feature vector."""
    if not req.consent_granted:
        raise HTTPException(
            status_code=400,
            detail="Explicit user consent (consent_granted=true) is required before scoring.",
        )

    if req.persona_id:
        conn = get_connection()
        try:
            user_row = conn.execute(
                "SELECT id, masked_account FROM users WHERE id = ?",
                (req.persona_id,),
            ).fetchone()
            if not user_row:
                raise HTTPException(status_code=404, detail=f"Persona '{req.persona_id}' not found.")
            txn_rows = conn.execute(
                """
                SELECT date, amount, direction, category, counterparty_type, running_balance, due_date
                FROM transactions WHERE user_id = ? ORDER BY date ASC
                """,
                (req.persona_id,),
            ).fetchall()
            feats = extract_features_from_transactions([dict(r) for r in txn_rows])
            user_ref = f"{req.persona_id} ({user_row['masked_account']})"
            source_type = "persona"
        finally:
            conn.close()
    elif req.features is not None:
        feats = req.features.model_dump()
        user_ref = req.user_ref or f"upload_{uuid.uuid4().hex[:6]}"
        source_type = "csv_upload"
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either 'persona_id' or 'features' in the request body.",
        )

    result = score_features(feats, lang=req.lang)
    audit_id = _log_audit(user_ref, source_type, req.consent_granted, result)

    return ScoreResponse(
        user_ref=user_ref,
        audit_id=audit_id,
        **result,
    )


@router.post("/simulate", response_model=SimulateResponse)
def simulate_score(req: SimulateRequest) -> SimulateResponse:
    """Fast what-if recalculation with slider overrides (not written to audit log)."""
    base_dict = req.base_features.model_dump()
    base_res = score_features(base_dict, lang=req.lang)

    sim_dict = dict(base_dict)
    for k, v in req.overrides.items():
        if k in FEATURE_COLUMNS:
            sim_dict[k] = float(v)

    # Keep savings_rate consistent if expense_to_income_ratio was overridden
    if "expense_to_income_ratio" in req.overrides and "savings_rate" not in req.overrides:
        sim_dict["savings_rate"] = max(-1.0, min(1.0, round(1.0 - sim_dict["expense_to_income_ratio"], 4)))

    sim_res = score_features(sim_dict, lang=req.lang)

    return SimulateResponse(
        base_score=base_res["score"],
        simulated_score=sim_res["score"],
        delta=sim_res["score"] - base_res["score"],
        risk_band=sim_res["risk_band"],
        top_positive=sim_res["top_positive"],
        top_negative=sim_res["top_negative"],
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)) -> UploadResponse:
    """Parse & validate a transaction CSV, strip any account numbers, and return features."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file.")

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")

    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}") from exc

    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = REQUIRED_CSV_COLS - set(df.columns)
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"CSV is missing required columns: {sorted(missing)}. Required: date, amount, direction, category.",
        )

    # Never retain or log raw account numbers
    for sensitive_col in ("account_number", "account", "acct_no", "upi_id"):
        if sensitive_col in df.columns:
            df = df.drop(columns=[sensitive_col])

    if df.empty:
        raise HTTPException(status_code=400, detail="CSV contains no transaction rows.")

    try:
        df["date"] = pd.to_datetime(df["date"], errors="raise")
        df["amount"] = pd.to_numeric(df["amount"], errors="raise").abs()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid date or numeric amount in CSV: {exc}") from exc

    df["direction"] = df["direction"].astype(str).str.strip().str.lower()
    if not set(df["direction"].unique()).issubset(ALLOWED_DIRECTIONS):
        raise HTTPException(status_code=400, detail="Column 'direction' must contain only 'credit' or 'debit'.")

    df["category"] = df["category"].astype(str).str.strip().str.lower()
    if "counterparty_type" not in df.columns:
        df["counterparty_type"] = df["category"] + "_counterparty"
    if "due_date" not in df.columns:
        df["due_date"] = None

    df = df.sort_values("date")
    if "running_balance" not in df.columns:
        signed = df.apply(lambda r: r["amount"] if r["direction"] == "credit" else -r["amount"], axis=1)
        df["running_balance"] = 2000.0 + signed.cumsum()

    feats = extract_features_from_transactions(df)
    warnings: list[str] = []
    if feats["months_of_data"] < 2.0 or feats["txn_count"] < 15:
        warnings.append("Thin file detected (<2 months or <15 transactions). Confidence will be Low.")

    return UploadResponse(
        user_ref=f"csv_{uuid.uuid4().hex[:8]}",
        txn_count=int(feats["txn_count"]),
        months_of_data=float(feats["months_of_data"]),
        features=FeatureVector(**feats),
        warnings=warnings,
    )
