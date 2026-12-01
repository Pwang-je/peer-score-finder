import os
import pandas as pd
import pymysql
import sys

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

print("=================================================================")
print("1. TiDB peer_data 에서 2026년도 '이민규' 확인")
print("=================================================================")
config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# peer_data 2026년
cursor.execute("""
    SELECT year, student_name, department, center, COUNT(*) as months_count, 
           GROUP_CONCAT(CONCAT(month, '월:', total_score) ORDER BY month SEPARATOR ', ') as scores,
           GROUP_CONCAT(CONCAT(month, '월(수학):', math_total) ORDER BY month SEPARATOR ', ') as math_scores
    FROM peer_data 
    WHERE student_name LIKE '%이민규%' OR student_name LIKE '%민규%'
    GROUP BY year, student_name, department, center
    ORDER BY year DESC, student_name;
""")
rows = cursor.fetchall()
for r in rows:
    print(r)

# peer_data 전체에서 연도 불문 '이민규'
cursor.execute("SELECT DISTINCT year, student_name, department, center FROM peer_data WHERE student_name = '이민규'")
print("\n[peer_data 이민규 전체 연도]:")
for r in cursor.fetchall():
    print(r)

cursor.close()
conn.close()

print("\n=================================================================")
print("2. 26_수학점수.xlsx 에서 '이민규' / '민규' 확인")
print("=================================================================")
math_26_path = "data/raw/math/26_수학점수.xlsx"
if os.path.exists(math_26_path):
    xl = pd.ExcelFile(math_26_path)
    print("Sheets in 26_수학점수.xlsx:", xl.sheet_names)
    for s in xl.sheet_names:
        df = pd.read_excel(math_26_path, sheet_name=s)
        mask = df.astype(str).apply(lambda row: row.str.contains('민규').any(), axis=1)
        m = df[mask]
        if not m.empty:
            print(f"Sheet {s} matches:")
            print(m)

print("\n=================================================================")
print("3. W 드라이브에서 2026 성적 / 명단 파일 검색")
print("=================================================================")
