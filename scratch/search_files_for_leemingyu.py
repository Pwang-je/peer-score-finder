import os
import pandas as pd
import openpyxl

data_dir = "data"
print("=== Searching for 이민규 in data directory ===")

for root, dirs, files in os.walk(data_dir):
    for f in files:
        if f.endswith(('.xlsx', '.xls', '.csv')):
            file_path = os.path.join(root, f)
            try:
                if f.endswith('.csv'):
                    try:
                        df = pd.read_csv(file_path, encoding='utf-8')
                    except UnicodeDecodeError:
                        df = pd.read_csv(file_path, encoding='cp949')
                else:
                    df = pd.read_excel(file_path)
                
                # '이민규' 검색
                mask = df.astype(str).apply(lambda row: row.str.contains('이민규').any(), axis=1)
                matches = df[mask]
                if not matches.empty:
                    print(f"\n[File: {file_path}] Found {len(matches)} rows:")
                    cols_to_show = [c for c in df.columns if any(k in str(c).lower() for k in ['년', 'year', '월', 'month', '이름', 'name', '계열', 'dept', '점수', 'score', '과목', 'subj', '학원', 'center', '지점'])]
                    if not cols_to_show:
                        cols_to_show = df.columns[:8]
                    print(matches[cols_to_show].head(10))
            except Exception as e:
                pass
