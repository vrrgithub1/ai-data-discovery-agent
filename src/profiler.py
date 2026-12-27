import pandas as pd

def profile_dataframe(df: pd.DataFrame) -> dict:
    row_count = len(df)
    columns_profile = []

    for col in df.columns:
        series = df[col]
        null_count = int(series.isna().sum())
        unique_count = int(series.nunique(dropna=True))
        sample_vals = [str(v) for v in series.dropna().unique()[:5]]

        col_info = {
            "column": col,
            "dtype": str(series.dtype),
            "null_count": null_count,
            "null_pct": round((null_count / row_count) * 100, 2) if row_count else 0.0,
            "unique_count": unique_count,
            "uniqueness_pct": round((unique_count / row_count) * 100, 2) if row_count else 0.0,
            "sample_values": sample_vals,
        }

        if pd.api.types.is_numeric_dtype(series):
            col_info["min"] = float(series.min()) if not series.dropna().empty else None
            col_info["max"] = float(series.max()) if not series.dropna().empty else None
            col_info["negative_count"] = int((series < 0).sum())

        columns_profile.append(col_info)

    # Candidate key checks
    emp_id_unique = bool(df["employee_id"].is_unique) if "employee_id" in df.columns else False
    composite_unique = False
    if {"employee_id", "plan_type"}.issubset(df.columns):
        composite_unique = bool(not df.duplicated(subset=["employee_id", "plan_type"]).any())

    # Benefits-specific deterministic checks
    domain_flags = {}
    if "employee_contribution" in df.columns:
        domain_flags["negative_contributions"] = int((df["employee_contribution"] < 0).sum())
    if {"coverage_tier", "dependent_count"}.issubset(df.columns):
        domain_flags["family_tier_zero_dependents"] = int(
            ((df["coverage_tier"] == "Family") & (df["dependent_count"] == 0)).sum()
        )
    if {"hire_date", "effective_date"}.issubset(df.columns):
        hire_dt = pd.to_datetime(df["hire_date"], errors="coerce", format="mixed")
        eff_dt = pd.to_datetime(df["effective_date"], errors="coerce", format="mixed")
        domain_flags["effective_before_hire"] = int((eff_dt < hire_dt).sum())
    if "effective_date" in df.columns:
        s = df["effective_date"].dropna().astype(str)
        domain_flags["mixed_effective_date_formats"] = int(
            s.str.contains("-").any() and s.str.contains("/").any()
        )

    return {
        "row_count": row_count,
        "column_count": len(df.columns),
        "duplicate_rows": int(df.duplicated().sum()),
        "key_checks": {
            "employee_id_is_unique": emp_id_unique,
            "employee_id_plus_plan_type_is_unique": composite_unique,
        },
        "domain_flags": domain_flags,
        "columns": columns_profile,
    }