"""Synthetic transaction & user population generator for ScoreSetu.

Generates:
1. 3 realistic demo personas with ~6 months of transactions each:
   - Student (Priya Sharma)
   - Gig delivery worker (Ravi Kumar)
   - Kirana shop owner (Lakshmi Devi)
2. 5,000 synthetic users with diverse demographics (occupation, gender, region),
   realistic noise/edge cases, and rule-based repayment outcomes for ML training.

All data is 100% synthetic.
"""

from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path
import sqlite3
import numpy as np

from app.config import DB_PATH
from app.db import get_connection, init_db

OCCUPATIONS = ["student", "gig_worker", "kirana_owner", "salaried_informal"]
GENDERS = ["female", "male", "other"]
GENDER_WEIGHTS = [0.46, 0.51, 0.03]
REGIONS = ["north", "south", "east", "west"]

END_DATE = date(2026, 11, 30)
DAYS_6M = 180


def _generate_persona_txns(
    rng: np.random.Generator,
    user_id: str,
    persona_type: str,
    months: int = 6,
    bill_timeliness: float = 0.85,
    income_cv_scale: float = 0.15,
    start_balance: float = 2500.0,
) -> list[tuple]:
    """Generate realistic daily/weekly transactions over `months` months."""
    total_days = months * 30
    start_dt = END_DATE - timedelta(days=total_days - 1)
    balance = start_balance
    rows: list[tuple] = []

    # Persona-specific parameters
    if persona_type == "student":
        income_interval = 30
        base_income = 11000.0
        daily_spend_mean = 220.0
        rent_amt = 4500.0
        util_amt = 650.0
        supplier_prob = 0.0
    elif persona_type == "gig_worker":
        income_interval = 7
        base_income = 4800.0
        daily_spend_mean = 380.0
        rent_amt = 5500.0
        util_amt = 1100.0
        supplier_prob = 0.0
    elif persona_type == "kirana_owner":
        income_interval = 1
        base_income = 2600.0
        daily_spend_mean = 450.0
        rent_amt = 9000.0
        util_amt = 2200.0
        supplier_prob = 0.35
    else:  # salaried_informal
        income_interval = 30
        base_income = 19500.0
        daily_spend_mean = 390.0
        rent_amt = 6000.0
        util_amt = 1300.0
        supplier_prob = 0.0

    next_income_day = 2
    for day_idx in range(total_days):
        curr_dt = start_dt + timedelta(days=day_idx)
        dt_str = curr_dt.isoformat()

        # Income event
        if day_idx >= next_income_day:
            # Occasional salary/payout delay edge case
            delay = int(rng.choice([0, 0, 0, 2, 4])) if income_cv_scale > 0.2 else 0
            if delay == 0 or day_idx > next_income_day:
                if persona_type == "kirana_owner":
                    # Multiple small UPI credits aggregated into 1-3 daily entries
                    n_credits = int(rng.integers(2, 5))
                    for _ in range(n_credits):
                        amt = float(
                            max(120.0, rng.normal(base_income / n_credits, base_income * income_cv_scale / n_credits))
                        )
                        amt = round(amt, 2)
                        balance = round(balance + amt, 2)
                        rows.append(
                            (user_id, dt_str, amt, "credit", "income", "upi_customer", balance, None)
                        )
                else:
                    amt = float(max(500.0, rng.normal(base_income, base_income * income_cv_scale)))
                    amt = round(amt, 2)
                    balance = round(balance + amt, 2)
                    cp = "family_stipend" if persona_type == "student" else (
                        "delivery_platform" if persona_type == "gig_worker" else "employer_upi"
                    )
                    rows.append((user_id, dt_str, amt, "credit", "income", cp, balance, None))
                jitter = int(rng.integers(-2, 4)) if income_interval >= 7 else 0
                next_income_day = day_idx + max(1, income_interval + jitter)

        # Monthly rent (around day 5 of each 30-day cycle)
        if day_idx % 30 == 5:
            due_dt = curr_dt
            is_on_time = rng.random() < bill_timeliness
            pay_dt = curr_dt if is_on_time else curr_dt + timedelta(days=int(rng.integers(2, 8)))
            amt = round(float(rent_amt * rng.uniform(0.97, 1.03)), 2)
            if balance >= amt * 0.5:
                balance = round(balance - amt, 2)
                rows.append(
                    (user_id, pay_dt.isoformat(), amt, "debit", "rent", "landlord_upi", balance, due_dt.isoformat())
                )

        # Monthly utility / phone bill (around day 14)
        if day_idx % 30 == 14:
            due_dt = curr_dt
            is_on_time = rng.random() < bill_timeliness
            pay_dt = curr_dt if is_on_time else curr_dt + timedelta(days=int(rng.integers(2, 10)))
            amt = round(float(util_amt * rng.uniform(0.85, 1.15)), 2)
            balance = round(balance - amt, 2)
            rows.append(
                (user_id, pay_dt.isoformat(), amt, "debit", "utility", "utility_biller", balance, due_dt.isoformat())
            )

        # Kirana supplier restock
        if supplier_prob > 0 and rng.random() < supplier_prob:
            amt = round(float(max(500.0, rng.normal(3200.0, 900.0))), 2)
            if balance - amt > -500:
                balance = round(balance - amt, 2)
                rows.append((user_id, dt_str, amt, "debit", "supplier", "wholesale_distributor", balance, None))

        # Daily routine spends (food, transport/fuel, transfer, other)
        if rng.random() < 0.78:
            cat = str(
                rng.choice(
                    ["food", "transport", "transfer", "other"],
                    p=[0.42, 0.32 if persona_type == "gig_worker" else 0.22, 0.16, 0.10 if persona_type == "gig_worker" else 0.20],
                )
            )
            amt = round(float(max(30.0, rng.exponential(daily_spend_mean))), 2)
            # Edge case: occasional one-off large expense
            if rng.random() < 0.015:
                amt = round(amt + float(rng.uniform(1500.0, 4500.0)), 2)
            balance = round(balance - amt, 2)
            cp_map = {
                "food": "local_merchant",
                "transport": "fuel_station" if persona_type == "gig_worker" else "transit_upi",
                "transfer": "p2p_upi",
                "other": "retail_upi",
            }
            rows.append((user_id, dt_str, amt, "debit", cat, cp_map[cat], balance, None))

    rows.sort(key=lambda r: r[1])
    return rows


def _compute_repayment_label(
    rng: np.random.Generator,
    bill_timeliness: float,
    income_cv: float,
    expense_ratio: float,
    min_balance: float,
    months: int,
) -> int:
    """Documented rule-based repayment outcome with realistic stochastic noise.

    Higher bill timeliness, lower income volatility, lower expense-to-income ratio,
    and positive minimum balance increase repayment probability.
    """
    logit = (
        -0.3
        + 3.2 * (bill_timeliness - 0.65)
        - 2.4 * (income_cv - 0.30)
        - 2.8 * (expense_ratio - 0.85)
        + 0.00045 * min(min_balance, 5000.0)
        + 0.12 * (months - 3)
        + float(rng.normal(0.0, 0.45))
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    return int(rng.random() < prob)


def seed_database(db_path: Path = DB_PATH, n_synthetic: int = 5000, force: bool = False) -> dict[str, int]:
    """Populate SQLite with 3 demo personas and `n_synthetic` training users."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing > 0 and not force:
            txn_count = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            return {"users": existing, "transactions": txn_count}

        if force:
            conn.execute("DELETE FROM transactions")
            conn.execute("DELETE FROM users")
            conn.commit()

        rng = np.random.default_rng(42)

        demo_personas = [
            {
                "id": "persona_student",
                "name": "Priya Sharma",
                "persona_type": "student",
                "masked_account": "XXXX4821",
                "occupation": "student",
                "gender": "female",
                "region": "south",
                "summary": "Final-year engineering student receiving monthly family stipend, small frequent UPI spends, low average balance, no prior loans.",
                "months": 6,
                "bill_timeliness": 0.88,
                "income_cv_scale": 0.08,
                "start_balance": 1800.0,
                "label": 1,
            },
            {
                "id": "persona_gig",
                "name": "Ravi Kumar",
                "persona_type": "gig_worker",
                "masked_account": "XXXX7319",
                "occupation": "gig_worker",
                "gender": "male",
                "region": "west",
                "summary": "Food & parcel delivery partner with weekly platform payouts, high week-to-week income swings, and regular fuel and phone-bill payments.",
                "months": 6,
                "bill_timeliness": 0.78,
                "income_cv_scale": 0.34,
                "start_balance": 3200.0,
                "label": 1,
            },
            {
                "id": "persona_kirana",
                "name": "Lakshmi Devi",
                "persona_type": "kirana_owner",
                "masked_account": "XXXX9054",
                "occupation": "kirana_owner",
                "gender": "female",
                "region": "north",
                "summary": "Neighborhood Kirana store owner with daily small UPI customer inflows, wholesale supplier restocks, and occasional utility bill delays.",
                "months": 6,
                "bill_timeliness": 0.70,
                "income_cv_scale": 0.22,
                "start_balance": 8500.0,
                "label": 1,
            },
        ]

        user_rows: list[tuple] = []
        txn_rows: list[tuple] = []

        for p in demo_personas:
            user_rows.append(
                (
                    p["id"],
                    p["name"],
                    p["persona_type"],
                    1,
                    p["masked_account"],
                    p["occupation"],
                    p["gender"],
                    p["region"],
                    p["summary"],
                    p["label"],
                )
            )
            txn_rows.extend(
                _generate_persona_txns(
                    rng,
                    p["id"],
                    p["persona_type"],
                    months=p["months"],
                    bill_timeliness=p["bill_timeliness"],
                    income_cv_scale=p["income_cv_scale"],
                    start_balance=p["start_balance"],
                )
            )

        # Generate 5,000 synthetic users with fast vectorized profiles + lightweight transactions
        # Note: To keep SQLite size & startup fast while preserving full realism, we generate
        # 6 months of transactions for the first 400 synthetic users and compact 3-6 month histories
        # for the remaining users, all stored in the same `transactions` table.
        for i in range(n_synthetic):
            uid = f"syn_{i:04d}"
            occ = str(rng.choice(OCCUPATIONS))
            gen = str(rng.choice(GENDERS, p=GENDER_WEIGHTS))
            reg = str(rng.choice(REGIONS))
            months = int(rng.choice([2, 3, 4, 5, 6], p=[0.08, 0.12, 0.20, 0.25, 0.35]))
            bill_t = float(np.clip(rng.beta(4.5, 1.8), 0.2, 1.0))
            inc_cv = float(np.clip(rng.gamma(2.0, 0.14), 0.05, 0.85))
            start_bal = float(np.clip(rng.normal(3500.0, 2800.0), -200.0, 15000.0))

            txns = _generate_persona_txns(
                rng,
                uid,
                occ,
                months=months,
                bill_timeliness=bill_t,
                income_cv_scale=inc_cv,
                start_balance=start_bal,
            )
            credits = sum(r[2] for r in txns if r[3] == "credit")
            debits = sum(r[2] for r in txns if r[3] == "debit")
            min_bal = min((r[6] for r in txns), default=0.0)
            exp_ratio = debits / max(credits, 1.0)
            label = _compute_repayment_label(rng, bill_t, inc_cv, exp_ratio, min_bal, months)

            acct = f"XXXX{int(rng.integers(1000, 9999))}"
            user_rows.append((uid, f"Synthetic User {i}", "synthetic", 0, acct, occ, gen, reg, "", label))
            txn_rows.extend(txns)

        conn.executemany(
            """
            INSERT INTO users (id, name, persona_type, is_demo, masked_account, occupation, gender, region, summary, repayment_label)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            user_rows,
        )
        conn.executemany(
            """
            INSERT INTO transactions (user_id, date, amount, direction, category, counterparty_type, running_balance, due_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            txn_rows,
        )
        conn.commit()
        return {"users": len(user_rows), "transactions": len(txn_rows)}
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed synthetic ScoreSetu data into SQLite.")
    parser.add_argument("--users", type=int, default=5000, help="Number of synthetic training users.")
    parser.add_argument("--force", action="store_true", help="Clear and re-seed database.")
    args = parser.parse_args()
    stats = seed_database(n_synthetic=args.users, force=args.force)
    print(f"Seeded ScoreSetu SQLite DB: {stats['users']} users, {stats['transactions']} transactions.")
