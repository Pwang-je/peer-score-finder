import openpyxl
import pandas as pd

excel_path = r"C:\Users\Pwang-Home\Desktop\past_exam_all_years_template.xlsx"
print(f"Reading {excel_path}...")

try:
    xl = pd.ExcelFile(excel_path)
    print(f"Sheet names: {xl.sheet_names}")
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        print(f"\n--- Sheet: {sheet} (Shape: {df.shape}) ---")
        print(df.head())
        # search for 민규
        mask = df.astype(str).apply(lambda row: row.str.contains('민규').any(), axis=1)
        matches = df[mask]
        if not matches.empty:
            print(f"Found matches for 민규 in {sheet}:")
            print(matches)
except Exception as e:
    print(f"Error reading excel: {e}")
