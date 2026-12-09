"""Persona endpoints for ScoreSetu demo profiles."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.db import get_connection
from app.features.extractor import extract_features_from_transactions
from app.schemas import FeatureVector, PersonaDetail, PersonaSummary, TransactionPreview

router = APIRouter(prefix="/api/personas", tags=["personas"])


@router.get("", response_model=list[PersonaSummary])
def list_personas() -> list[PersonaSummary]:
    """Return the 3 demo personas."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name, persona_type, masked_account, occupation, region, summary
            FROM users
            WHERE is_demo = 1
            ORDER BY id
            """
        ).fetchall()
        return [PersonaSummary(**dict(r)) for r in rows]
    finally:
        conn.close()


@router.get("/{persona_id}", response_model=PersonaDetail)
def get_persona(persona_id: str) -> PersonaDetail:
    """Return persona profile, engineered features, and recent transaction preview."""
    conn = get_connection()
    try:
        user_row = conn.execute(
            """
            SELECT id, name, persona_type, masked_account, occupation, region, summary
            FROM users
            WHERE id = ? AND is_demo = 1
            """,
            (persona_id,),
        ).fetchone()
        if not user_row:
            raise HTTPException(status_code=404, detail=f"Persona '{persona_id}' not found.")

        txn_rows = conn.execute(
            """
            SELECT date, amount, direction, category, counterparty_type, running_balance, due_date
            FROM transactions
            WHERE user_id = ?
            ORDER BY date ASC
            """,
            (persona_id,),
        ).fetchall()
        txns = [dict(r) for r in txn_rows]
        feats = extract_features_from_transactions(txns)
        preview = [TransactionPreview(**t) for t in txns[-20:][::-1]]

        return PersonaDetail(
            profile=PersonaSummary(**dict(user_row)),
            features=FeatureVector(**feats),
            transactions_preview=preview,
        )
    finally:
        conn.close()
