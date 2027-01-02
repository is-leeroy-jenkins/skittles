"""Inspect, read, and create Excel workbooks.

Purpose:
    Provides focused workbook helpers while keeping formula recalculation in Excel or
    LibreOffice, as described by the skill guide.
"""

from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from openpyxl import load_workbook


def throw_if(name: str, value: object) -> None:
    """Reject a required argument that is missing or blank.

    Purpose:
        Centralizes the required-value guard used by this module.

    Args:
        name (str): Argument name included in the error.
        value (object): Argument value to check.

    Returns:
        None: Raises when the required value is unusable.

    Raises:
        ValueError: The value is None, blank, or an empty collection.
    """
    if value is None or isinstance(value, str) and not value.strip():
        raise ValueError(f'Argument "{name}" cannot be empty.')
    if isinstance(value, (list, tuple, dict, set)) and not value:
        raise ValueError(f'Argument "{name}" cannot be empty.')


def inspect_workbook(file_path: str) -> List[Dict[str, Any]]:
    """Return sheet dimensions, merged ranges, and formula counts.

    Purpose:
        Inspects workbook structure without changing formulas or cell values.

    Args:
        file_path (str): Existing .xlsx or .xlsm file path.

    Returns:
        List[Dict[str, Any]]: One structure record for each worksheet.

    Raises:
        RuntimeError: Validation or workbook inspection fails.
    """
    try:
        throw_if("file_path", file_path)
        if not isinstance(file_path, str):
            raise TypeError("file_path must be a string.")
        source = Path(file_path)
        if source.suffix.lower() not in (".xlsx", ".xlsm"):
            raise ValueError("file_path must have an .xlsx or .xlsm extension.")
        if not source.is_file():
            raise FileNotFoundError(f"Workbook does not exist: {source}")

        workbook = load_workbook(source, data_only=False, read_only=False, keep_vba=source.suffix.lower() == ".xlsm")
        return [
            {
                "sheet_name": sheet.title,
                "max_row": sheet.max_row,
                "max_column": sheet.max_column,
                "formula_count": sum(cell.data_type == "f" for row in sheet.iter_rows() for cell in row),
                "merged_ranges": [str(merged_range) for merged_range in sheet.merged_cells.ranges],
            }
            for sheet in workbook.worksheets
        ]
    except Exception as error:
        raise RuntimeError(f"Unable to inspect workbook at {file_path!r}.") from error


def read_sheet(file_path: str, sheet_name: str) -> pd.DataFrame:
    """Read one worksheet into a DataFrame.

    Purpose:
        Loads the selected worksheet values without changing the source workbook.

    Args:
        file_path (str): Existing Excel workbook path.
        sheet_name (str): Exact worksheet name to read.

    Returns:
        pd.DataFrame: Worksheet values with the first row used as column labels.

    Raises:
        RuntimeError: Validation or worksheet reading fails.
    """
    try:
        throw_if("file_path", file_path)
        throw_if("sheet_name", sheet_name)
        if not isinstance(file_path, str) or not isinstance(sheet_name, str):
            raise TypeError("file_path and sheet_name must be strings.")
        df_data = pd.read_excel(file_path, sheet_name=sheet_name)
        return df_data
    except Exception as error:
        raise RuntimeError(f"Unable to read worksheet {sheet_name!r} from {file_path!r}.") from error


def write_workbook(file_path: str, sheet_name: str, df_data: pd.DataFrame) -> str:
    """Create a new workbook from a DataFrame without replacing an existing file.

    Purpose:
        Writes column labels and rows to a new worksheet. Formula-like strings are passed
        through to the Excel writer and must be reviewed as formulas before delivery.

    Args:
        file_path (str): New destination path ending in .xlsx.
        sheet_name (str): Worksheet name of 1 to 31 characters.
        df_data (pd.DataFrame): Data to write; its columns become worksheet headers.

    Returns:
        str: Destination path of the created workbook.

    Raises:
        RuntimeError: Validation or workbook writing fails.
    """
    try:
        throw_if("file_path", file_path)
        throw_if("sheet_name", sheet_name)
        throw_if("df_data", df_data)
        if not isinstance(file_path, str) or not isinstance(sheet_name, str):
            raise TypeError("file_path and sheet_name must be strings.")
        if not isinstance(df_data, pd.DataFrame):
            raise TypeError("df_data must be a pandas DataFrame.")
        if len(sheet_name) > 31 or any(character in sheet_name for character in "[]:*?/\\"):
            raise ValueError("sheet_name must be a valid Excel worksheet name.")

        destination = Path(file_path)
        if destination.suffix.lower() != ".xlsx":
            raise ValueError("file_path must have an .xlsx extension.")
        if destination.exists():
            raise FileExistsError(f"Refusing to replace existing workbook: {destination}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        df_data.to_excel(destination, sheet_name=sheet_name, index=False)
        return str(destination)
    except Exception as error:
        raise RuntimeError(f"Unable to create workbook at {file_path!r}.") from error
