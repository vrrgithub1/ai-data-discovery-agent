import pandas as pd

from src.profiler import profile_dataframe


def test_profile_dataframe_preserves_benefits_domain_flags():
    df = pd.DataFrame({
        "employee_id": ["E-1", "E-2"],
        "plan_type": ["Medical", "Dental"],
        "coverage_tier": ["Family", "Employee Only"],
        "dependent_count": [0, 0],
        "hire_date": ["2025-01-01", "2024-01-01"],
        "effective_date": ["2024-12-31", "2025-01-01"],
        "employee_contribution": [-10.0, 20.0],
    })

    profile = profile_dataframe(df)

    assert profile["domain_flags"]["negative_contributions"] == 1
    assert profile["domain_flags"]["family_tier_zero_dependents"] == 1
    assert profile["domain_flags"]["effective_date_before_hire_date"] == 1


def test_profile_dataframe_detects_generic_domain_flags():
    df = pd.DataFrame({
        "account_id": ["A-1", "A-2"],
        "start_date": ["2025-01-10", "2025-02-01"],
        "due_date": ["2025-01-01", "2025-03-01"],
        "mixed_timestamp": ["2025-01-10", "01/20/2025"],
        "deduction": [-25.0, 40.0],
        "quantity": [-2, 5],
    })

    profile = profile_dataframe(df)

    assert profile["domain_flags"]["negative_values_deduction"] == 1
    assert profile["domain_flags"]["negative_values_quantity"] == 1
    assert profile["domain_flags"]["due_date_before_start_date"] == 1
    assert profile["domain_flags"]["mixed_date_formats_mixed_timestamp"] == 1
