import sys
import os
import pymysql

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

print("=== 1. peer_data 에서 '이민규' 검색 ===")
cursor.execute("SELECT year, month, student_name, department, center, total_score, math_total FROM peer_data WHERE student_name LIKE '%민규%' ORDER BY student_name, year, month")
for r in cursor.fetchall():
    print(r)

print("\n=== 2. student_past_exam_scores 에서 '민규' 검색 ===")
cursor.execute("SELECT DISTINCT student_name, COUNT(*) as cnt FROM student_past_exam_scores WHERE student_name LIKE '%민규%' GROUP BY student_name")
for r in cursor.fetchall():
    print(r)

print("\n=== 3. student_application_strategy 등 다른 테이블 확인 ===")
cursor.execute("SHOW TABLES")
tables = [list(t.values())[0] for t in cursor.fetchall()]
for t in tables:
    try:
        cursor.execute(f"DESCRIBE `{t}`")
        cols = [c['Field'] for c in cursor.fetchall()]
        if 'student_name' in cols:
            cursor.execute(f"SELECT DISTINCT student_name FROM `{t}` WHERE student_name LIKE '%민규%'")
            rows = cursor.fetchall()
            if rows:
                print(f"Table {t}: {[r['student_name'] for r in rows]}")
    except Exception as e:
        pass

cursor.close()
conn.close()
