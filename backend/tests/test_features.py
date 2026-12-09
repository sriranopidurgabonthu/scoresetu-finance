from app.features.extractor import FEATURE_COLUMNS, extract_features_from_transactions


def test_empty_transactions_returns_safe_defaults() -> None:
    feats = extract_features_from_transactions([])
    assert set(feats.keys()) == set(FEATURE_COLUMNS)
    assert feats["txn_count"] == 0
    assert feats["months_of_data"] == 0.0


def test_feature_extraction_on_sample_history() -> None:
    txns = [
        {
            "date": "2026-06-01",
            "amount": 10000.0,
            "direction": "credit",
            "category": "income",
            "counterparty_type": "employer_upi",
            "running_balance": 12000.0,
            "due_date": None,
        },
        {
            "date": "2026-06-05",
            "amount": 4000.0,
            "direction": "debit",
            "category": "rent",
            "counterparty_type": "landlord_upi",
            "running_balance": 8000.0,
            "due_date": "2026-06-05",
        },
        {
            "date": "2026-06-15",
            "amount": 800.0,
            "direction": "debit",
            "category": "utility",
            "counterparty_type": "utility_biller",
            "running_balance": 7200.0,
            "due_date": "2026-06-12",  # late
        },
        {
            "date": "2026-07-01",
            "amount": 10000.0,
            "direction": "credit",
            "category": "income",
            "counterparty_type": "employer_upi",
            "running_balance": 17200.0,
            "due_date": None,
        },
        {
            "date": "2026-07-05",
            "amount": 300.0,
            "direction": "debit",
            "category": "food",
            "counterparty_type": "local_merchant",
            "running_balance": 400.0,  # below 500 threshold
            "due_date": None,
        },
    ]
    feats = extract_features_from_transactions(txns)
    assert feats["txn_count"] == 5
    assert feats["bill_timeliness_ratio"] == 0.5  # 1 of 2 bills on time
    assert feats["low_balance_days"] == 1
    assert feats["avg_income_gap_days"] == 30.0
    assert feats["expense_to_income_ratio"] < 0.3
    assert feats["savings_rate"] > 0.7
