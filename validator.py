# validator.py

import pandas as pd
import numpy as np # Import numpy to potentially handle more types if needed, though int() cast is sufficient here.

def perform_basic_data_checks(df: pd.DataFrame) -> dict:
    """
    Performs basic structural and data quality checks on a DataFrame.
    This is a non-AI validation step, complementing the AI-driven analysis.

    Args:
        df (pd.DataFrame): The DataFrame to check (e.g., raw ESG metrics CSV).

    Returns:
        dict: A dictionary with basic data quality insights.
    """
    
    # Ensure all numerical results that might be numpy.int64 are converted to standard int
    missing_values = df.isnull().sum().to_dict()
    missing_values_serializable = {k: int(v) if isinstance(v, np.integer) else v for k, v in missing_values.items()}

    duplicate_rows_count = df.duplicated().sum()
    duplicate_rows_serializable = int(duplicate_rows_count) if isinstance(duplicate_rows_count, np.integer) else duplicate_rows_count

    checks_results = {
        "num_rows": len(df),
        "num_columns": len(df.columns),
        "missing_values_per_column": missing_values_serializable,
        "duplicate_rows": duplicate_rows_serializable,
        "column_data_types": {col: str(df[col].dtype) for col in df.columns}
    }
    
    if checks_results["duplicate_rows"] > 0:
        checks_results["status"] = "Warning: Duplicate rows found."
    elif any(checks_results["missing_values_per_column"].values()):
        checks_results["status"] = "Warning: Missing values found."
    else:
        checks_results["status"] = "Basic data checks passed."

    return checks_results