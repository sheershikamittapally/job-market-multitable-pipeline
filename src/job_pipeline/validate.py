import pandas as pd


def check_primary_key(df: pd.DataFrame, columns) -> dict:
    """
    Checks whether `columns` forms a valid primary key:
    - no nulls
    - no duplicates
    Returns a small summary dict.
    """
    if isinstance(columns, str):
        columns = [columns]

    null_rows = df[columns].isnull().any(axis=1).sum()
    dup_rows = df.duplicated(subset=columns).sum()

    return {
        "key_columns": columns,
        "rows": len(df),
        "null_key_rows": int(null_rows),
        "duplicate_key_rows": int(dup_rows),
    }


def check_foreign_key_coverage(
    child_df: pd.DataFrame,
    child_col: str,
    parent_df: pd.DataFrame,
    parent_col: str,
) -> dict:
    """
    Checks how well child_df[child_col] matches parent_df[parent_col].
    Returns counts + coverage rate (ignores nulls in child).
    """
    child_nonnull = child_df[child_col].dropna()
    missing = (~child_nonnull.isin(parent_df[parent_col])).sum()
    total = len(child_nonnull)

    coverage = 1.0 if total == 0 else (1 - (missing / total))

    return {
        "child": child_col,
        "parent": parent_col,
        "child_nonnull_rows": int(total),
        "missing_parent_matches": int(missing),
        "coverage_rate": float(coverage),
    }