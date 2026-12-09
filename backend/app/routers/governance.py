"""Governance endpoints: Audit log and Fairness/Bias report."""

from __future__ import annotations

import json
from fastapi import APIRouter, Query

from app.db import get_connection
from app.ml.scorer import load_model_bundle
from app.schemas import AuditLogItem

router = APIRouter(prefix="/api", tags=["governance"])


@router.get("/audit", response_model=list[AuditLogItem])
def get_audit_log(limit: int = Query(default=50, ge=1, le=200)) -> list[AuditLogItem]:
    """Return recent scoring events with inputs, outputs, and model version."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, timestamp, user_ref, source_type, model_version, score, risk_band, confidence, top_factors_json
            FROM audit_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        items: list[AuditLogItem] = []
        for r in rows:
            items.append(
                AuditLogItem(
                    id=r["id"],
                    timestamp=r["timestamp"],
                    user_ref=r["user_ref"],
                    source_type=r["source_type"],
                    model_version=r["model_version"],
                    score=r["score"],
                    risk_band=r["risk_band"],
                    confidence=r["confidence"],
                    top_factors=json.loads(r["top_factors_json"]),
                )
            )
        return items
    finally:
        conn.close()


@router.get("/fairness")
def get_fairness_report() -> dict:
    """Return synthetic population bias/fairness distribution report."""
    bundle = load_model_bundle()
    return {
        "model_version": bundle["model_version"],
        "roc_auc": bundle["roc_auc"],
        **bundle["fairness_report"],
    }
