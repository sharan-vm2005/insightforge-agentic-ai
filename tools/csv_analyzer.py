import logging
from io import StringIO

import numpy as np
import pandas as pd

from schemas.report import DataAnalysis


logger = logging.getLogger(__name__)

MAX_CSV_SIZE = 5 * 1024 * 1024
MAX_ROWS = 100_000
MAX_COLUMNS = 100


def analyze_csv(csv_data: str) -> DataAnalysis:

    if not csv_data or not csv_data.strip():
        raise ValueError("CSV data cannot be empty")

    if len(csv_data.encode("utf-8")) > MAX_CSV_SIZE:
        raise ValueError("CSV size exceeds 5 MB")

    try:
        df = pd.read_csv(StringIO(csv_data),nrows=MAX_ROWS + 1)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("CSV file contains no data") from exc

    except pd.errors.ParserError as exc:
        raise ValueError("Invalid CSV format") from exc

    if df.empty:
        raise ValueError("CSV contains no data rows")

    if len(df) > MAX_ROWS:
        raise ValueError(
            "CSV exceeds maximum row limit"
        )

    if len(df.columns) > MAX_COLUMNS:
        raise ValueError("CSV exceeds maximum column limit")

    rows, columns = df.shape

    logger.info("Analyzing CSV: %d rows, %d columns",rows, columns)

    # Replace infinite numeric values
    df = df.replace([np.inf, -np.inf], np.nan)

    # Identify column types
    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    categorical_columns = df.select_dtypes(include=["object", "string", "category"]).columns.tolist()

    # Data quality analysis
    missing_values = {
        str(column): int(count)
        for column, count in df.isnull().sum().items()
    }

    duplicate_rows = int(df.duplicated().sum())

    total_missing = int(
        df.isnull().sum().sum()
    )

    metrics = {
        "total_rows": rows,
        "total_columns": columns,
        "duplicate_rows": duplicate_rows,
        "total_missing_values": total_missing,
        "missing_values_by_column": missing_values,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "numeric_statistics": {},
        "categorical_statistics": {}
    }

    insights = []

    # Numerical analysis
    for column in numeric_columns:

        series = df[column].dropna()

        if series.empty:
            continue

        metrics["numeric_statistics"][column] = {
            "count": int(series.count()),
            "sum": float(series.sum()),
            "mean": float(series.mean()),
            "median": float(series.median()),
            "min": float(series.min()),
            "max": float(series.max()),
            "std": (
                float(series.std())
                if len(series) > 1
                else None
            )
        }

        insights.append(
            f"{column}: average value is "
            f"{series.mean():,.2f}, with values "
            f"ranging from {series.min():,.2f} "
            f"to {series.max():,.2f}."
        )

    # Categorical analysis
    for column in categorical_columns:
        series = df[column].dropna()
        if series.empty:
            continue

        value_counts = series.value_counts().head(5)

        top_values = {
            str(value): int(count)
            for value, count in value_counts.items()
        }

        metrics["categorical_statistics"][column] = {
            "unique_values": int(series.nunique()),
            "top_values": top_values
        }

        insights.append(
            f"{column} contains "
            f"{series.nunique()} unique values."
        )

    # Data quality insights
    if duplicate_rows > 0:
        insights.append(
            f"Dataset contains {duplicate_rows} "
            "duplicate rows."
        )

    if total_missing > 0:
        insights.append(
            f"Dataset contains {total_missing} "
            "missing values."
        )

    summary = (
        f"Dataset contains {rows:,} rows and "
        f"{columns} columns. "
        f"Identified {len(numeric_columns)} numeric "
        f"columns and {len(categorical_columns)} "
        f"categorical columns."
    )

    return DataAnalysis(
        rows=rows,
        columns=columns,
        column_names=df.columns.tolist(),
        summary=summary,
        metrics=metrics,
        insights=insights
    )