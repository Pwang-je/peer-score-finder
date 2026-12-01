import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("""
    SELECT DISTINCT exam_year, univ, COUNT(*) as cnt, AVG(avg_score) as curr_avg
    FROM student_past_exam_scores
    GROUP BY exam_year, univ
    ORDER BY exam_year, univ;
""")
rows = cursor.fetchall()
print(f"Total (exam_year, univ) combinations in DB: {len(rows)}")
for r in rows:
    print(f"{r['exam_year']} | {r['univ']} | count: {r['cnt']} | curr_avg: {r['curr_avg']}")

cursor.close()
conn.close()
