import os
import pymysql
import sys

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# 1. student_past_exam_scores에서 이민규의 모든 수학 점수 확인
cursor.execute("""
    SELECT *
    FROM student_past_exam_scores
    WHERE student_name = '이민규' 
      AND (subject_type = '수학' OR math_score IS NOT NULL)
""")
math_past_scores = cursor.fetchall()
print(f"=== student_past_exam_scores 이민규 수학 점수: {len(math_past_scores)}건 ===")
for r in math_past_scores:
    print(r)

# 2. peer_data에서 이민규의 수학 점수 확인
cursor.execute("""
    SELECT *
    FROM peer_data
    WHERE student_name = '이민규' AND math_total IS NOT NULL
""")
math_peer_scores = cursor.fetchall()
print(f"\n=== peer_data 이민규 수학 점수: {len(math_peer_scores)}건 ===")
for r in math_peer_scores:
    print(r)

# 3. 혹시 다른 테이블에 이민규의 수학 관련 데이터가 있는지
cursor.execute("SHOW TABLES")
tables = [list(t.values())[0] for t in cursor.fetchall()]
for t in tables:
    try:
        cursor.execute(f"DESCRIBE `{t}`")
        cols = [c['Field'].lower() for c in cursor.fetchall()]
        if 'student_name' in cols and any('math' in c for c in cols):
            cursor.execute(f"SELECT * FROM `{t}` WHERE student_name = '이민규'")
            rows = cursor.fetchall()
            print(f"\nTable {t} with student_name & math col: {len(rows)}건")
            for r in rows:
                print(r)
    except Exception as e:
        pass

cursor.close()
conn.close()
