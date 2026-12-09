"""Feature engineering for alternative credit scoring.

Computes interpretable cash-flow, balance, bill-timeliness, volatility,
diversity, and data-sufficiency features from a user's transaction history.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Any
import numpy as np
import pandas as pd

from app.config import LOW_BALANCE_THRESHOLD

FEATURE_COLUMNS: list[str] = [
    "income_regularity_cv",
    "avg_income_gap_days",
    "avg_monthly_balance",
    "min_monthly_balance",
    "low_balance_days",
    "bill_timeliness_ratio",
    "expense_to_income_ratio",
    "savings_rate",
    "weekly_cashflow_volatility",
    "txn_diversity_score",
    "counterparty_stability",
    "months_of_data",
    "txn_count",
]


def extract_features_from_transactions(
    transactions: Iterable[Mapping[str, Any]] | pd.DataFrame,
    low_balance_threshold: float = LOW_BALANCE_THRESHOLD,
) -> dict[str, float]:
    """Compute all 13 credit features from a single user's transactions."""
    if isinstance(transactions, pd.DataFrame):
        df = transactions.copy()
    else:
        df = pd.DataFrame(list(transactions))

    if df.empty:
        return {
            "income_regularity_cv": 1.0,
            "avg_income_gap_days": 30.0,
            "avg_monthly_balance": 0.0,
            "min_monthly_balance": 0.0,
            "low_balance_days": 0,
            "bill_timeliness_ratio": 0.5,
            "expense_to_income_ratio": 1.0,
            "savings_rate": 0.0,
            "weekly_cashflow_volatility": 0.0,
            "txn_diversity_score": 0.0,
            "counterparty_stability": 0.0,
            "months_of_data": 0.0,
            "txn_count": 0,
        }

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df["amount"] = df["amount"].astype(float)
    df["running_balance"] = df["running_balance"].astype(float)

    txn_count = int(len(df))
    date_span_days = max(1, int((df["date"].max() - df["date"].min()).days) + 1)
    months_of_data = round(max(date_span_days / 30.0, 0.1), 2)

    # 1. Income regularity (monthly inflow CV & gaps between income events)
    income_df = df[(df["direction"] == "credit") & (df["category"] == "income")]
    if income_df.empty:
        income_df = df[df["direction"] == "credit"]

    if not income_df.empty:
        monthly_income = income_df.set_index("date")["amount"].resample("ME").sum()
        mean_inc = float(monthly_income.mean())
        if len(monthly_income) > 1 and mean_inc > 0:
            income_regularity_cv = float(monthly_income.std(ddof=0) / mean_inc)
        else:
            income_regularity_cv = 0.25 if mean_inc > 0 else 1.0

        inc_dates = income_df["date"].dt.normalize().drop_duplicates().sort_values()
        if len(inc_dates) > 1:
            gaps = inc_dates.diff().dropna().dt.days.astype(float)
            avg_income_gap_days = float(gaps.mean())
        else:
            avg_income_gap_days = float(date_span_days)
    else:
        income_regularity_cv = 1.0
        avg_income_gap_days = 45.0

    # 2. Monthly balance & low-balance days
    monthly_bal = df.set_index("date")["running_balance"].resample("ME").mean().dropna()
    avg_monthly_balance = float(monthly_bal.mean()) if not monthly_bal.empty else float(df["running_balance"].mean())
    min_monthly_balance = float(df["running_balance"].min())

    daily_min_bal = df.groupby(df["date"].dt.normalize())["running_balance"].min()
    low_balance_days = int((daily_min_bal < low_balance_threshold).sum())

    # 3. Bill-payment timeliness (utility & rent paid on or before due_date)
    bills = df[df["category"].isin(["utility", "rent"])].copy()
    if not bills.empty and "due_date" in bills.columns:
        bills_with_due = bills[bills["due_date"].notna() & (bills["due_date"].astype(str) != "")]
        if not bills_with_due.empty:
            due_dt = pd.to_datetime(bills_with_due["due_date"])
            on_time = (bills_with_due["date"] <= due_dt).sum()
            bill_timeliness_ratio = float(on_time / len(bills_with_due))
        else:
            bill_timeliness_ratio = 0.80
    else:
        bill_timeliness_ratio = 0.75

    # 4. Expense-to-income ratio & savings rate
    total_credit = float(df.loc[df["direction"] == "credit", "amount"].sum())
    total_debit = float(df.loc[df["direction"] == "debit", "amount"].sum())
    if total_credit > 0:
        expense_to_income_ratio = float(min(3.0, total_debit / total_credit))
        savings_rate = float(np.clip((total_credit - total_debit) / total_credit, -1.0, 1.0))
    else:
        expense_to_income_ratio = 2.0
        savings_rate = -1.0

    # 5. Weekly cash-flow volatility (std of weekly net cash flow)
    signed_amt = np.where(df["direction"] == "credit", df["amount"], -df["amount"])
    weekly_net = pd.Series(signed_amt, index=df["date"]).resample("W").sum()
    weekly_cashflow_volatility = float(weekly_net.std(ddof=0)) if len(weekly_net) > 1 else 0.0

    # 6. Transaction diversity (normalized Shannon entropy over categories) & counterparty stability
    cat_counts = df["category"].value_counts(normalize=True)
    if len(cat_counts) > 1:
        entropy = -float((cat_counts * np.log2(cat_counts)).sum())
        max_entropy = float(np.log2(len(cat_counts)))
        txn_diversity_score = float(entropy / max_entropy) if max_entropy > 0 else 0.0
    else:
        txn_diversity_score = 0.0

    cp_counts = df["counterparty_type"].value_counts()
    recurring_txns = int(cp_counts[cp_counts >= 2].sum())
    counterparty_stability = float(recurring_txns / txn_count) if txn_count > 0 else 0.0

    return {
        "income_regularity_cv": round(income_regularity_cv, 4),
        "avg_income_gap_days": round(avg_income_gap_days, 2),
        "avg_monthly_balance": round(avg_monthly_balance, 2),
        "min_monthly_balance": round(min_monthly_balance, 2),
        "low_balance_days": low_balance_days,
        "bill_timeliness_ratio": round(bill_timeliness_ratio, 4),
        "expense_to_income_ratio": round(expense_to_income_ratio, 4),
        "savings_rate": round(savings_rate, 4),
        "weekly_cashflow_volatility": round(weekly_cashflow_volatility, 2),
        "txn_diversity_score": round(txn_diversity_score, 4),
        "counterparty_stability": round(counterparty_stability, 4),
        "months_of_data": months_of_data,
        "txn_count": txn_count,
    }
