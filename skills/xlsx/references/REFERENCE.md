# XLSX Python Helper Reference

## scripts/workbook.py

- throw_if(name, value): Reject a missing or blank required value.
- inspect_workbook(file_path): Return worksheet dimensions, merged ranges, and formula counts.
- read_sheet(file_path, sheet_name): Read worksheet values into a pandas DataFrame.
- write_workbook(file_path, sheet_name, df_data): Create a new XLSX workbook from a DataFrame and refuse to overwrite an existing destination.

The writer does not calculate formulas. Recalculate and inspect the workbook in Excel or LibreOffice as directed in SKILL.md.
