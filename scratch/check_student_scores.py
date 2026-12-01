import sys
import os
import pymysql
import json
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# 2026-11-29에 추가된 레코드들 (id: 450005 ~ 450050) 확인
cursor.execute("""
    SELECT *
    FROM student_past_exam_scores
    WHERE student_name = '이민규' AND id >= 450005 AND id <= 450050
    ORDER BY id ASC
""")
rows_29 = cursor.fetchall()
print(f"2026-11-29 English records count: {len(rows_29)}")
for r in rows_29[:15]:
    print(r)

# 2026-11-23 레코드들도 확인
cursor.execute("""
    SELECT *
    FROM student_past_exam_scores
    WHERE student_name = '이민규' AND id < 450000
    ORDER BY id ASC
""")
rows_23 = cursor.fetchall()
print(f"\n2026-11-23 records count: {len(rows_23)}")
for r in rows_23:
    print(r)

cursor.close()
conn.close()
