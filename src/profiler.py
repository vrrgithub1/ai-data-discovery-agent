import pandas as pd


def _normalize_column_name(column: str) -> str:
    return "".join(character for character in str(column).lower() if character.isalnum())


def _column_lookup(df: pd.DataFrame) -> dict[str, str]:
    return {_normalize_column_name(column): str(column) for column in df.columns}


def _looks_like_date_column(normalized_name: str) -> bool:
    return "date" in normalized_name or "timestamp" in normalized_name or normalized_name.endswith(("at", "time"))


def _get_column(df: pd.DataFrame, column_lookup: dict[str, str], *names: str) -> str | None:
    for name in names:
        column = column_lookup.get(_normalize_column_name(name))
        if column is not None:
            return column
    return None


def _is_before_column(normalized_name: str) -> bool:
    return any(token in normalized_name for token in (
        "hire",
        "start",
        "begin",
        "create",
        "created",
        "order",
        "effective",
        "enrollment",
    ))


def _is_after_column(normalized_name: str) -> bool:
    return any(token in normalized_name for token in (
        "effective",
        "end",
        "expiry",
        "expire",
        "expiration",
        "termination",
        "terminated",
        "due",
        "renewal",
        "delivery",
    ))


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

# Candidate key checks (works for ANY uploaded CSV)
    key_checks = {}

    # 1. Generic single-column candidate keys (100% unique, 0 nulls)
    candidate_single_keys = [
        col for col in df.columns
        if df[col].is_unique and df[col].isna().sum() == 0
    ]
    key_checks["candidate_unique_columns"] = candidate_single_keys

    # 2. Benefits-specific checks (only run if those columns exist)
    if "employee_id" in df.columns:
        key_checks["employee_id_is_unique"] = bool(df["employee_id"].is_unique)
    if {"employee_id", "plan_type"}.issubset(df.columns):
        key_checks["employee_id_plus_plan_type_is_unique"] = bool(
            not df.duplicated(subset=["employee_id", "plan_type"]).any()
        )
        
    # Generic deterministic domain checks
    domain_flags = {}

    # Negative values are unusual for monetary, quantity, deduction, and count fields.
    for column in df.columns:
        numeric = pd.to_numeric(df[column], errors="coerce")
        if numeric.notna().sum() > 0 and pd.api.types.is_numeric_dtype(numeric):
            negative_count = int((numeric < 0).sum())
            if negative_count > 0:
                domain_flags[f"negative_values_{column}"] = negative_count

    date_columns = [
        column for column in df.columns
        if _looks_like_date_column(_normalize_column_name(column))
    ]

    # Mixed separators are a common indication that date parsing may be inconsistent.
    for column in date_columns:
        values = df[column].dropna().astype(str).str.strip()
        has_hyphen = values.str.contains("-", regex=False).any()
        has_slash = values.str.contains("/", regex=False).any()
        if has_hyphen and has_slash:
            domain_flags[f"mixed_date_formats_{column}"] = 1

    # Detect start/begin/effective-style dates occurring after end/due/expiry-style dates.
    before_columns = [
        column for column in date_columns
        if _is_before_column(_normalize_column_name(column))
    ]
    after_columns = [
        column for column in date_columns
        if _is_after_column(_normalize_column_name(column))
    ]
    for before_column in before_columns:
        before_dates = pd.to_datetime(df[before_column], errors="coerce", format="mixed")
        for after_column in after_columns:
            if before_column == after_column:
                continue
            after_dates = pd.to_datetime(df[after_column], errors="coerce", format="mixed")
            violation_count = int((after_dates.notna() & before_dates.notna() & (after_dates < before_dates)).sum())
            if violation_count > 0:
                domain_flags[
                    f"{after_column}_before_{before_column}"
                ] = violation_count


    # Preserve and extend the benefits-specific compatibility check.
    column_lookup = _column_lookup(df)

    coverage_tier = _get_column(df, column_lookup, "coverage_tier", "tier")
    dependent_count = _get_column(df, column_lookup, "dependent_count", "dependents")
    if coverage_tier is not None and dependent_count is not None:
        domain_flags["family_tier_zero_dependents"] = int(
            (
                df[coverage_tier].astype("string").str.strip().str.lower().eq("family")
                & pd.to_numeric(df[dependent_count], errors="coerce").fillna(-1).eq(0)
            ).sum()
        )

    return {
        "row_count": row_count,
        "column_count": len(df.columns),
        "duplicate_rows": int(df.duplicated().sum()),
        "key_checks": key_checks,
        "domain_flags": domain_flags,
        "columns": columns_profile,
    }