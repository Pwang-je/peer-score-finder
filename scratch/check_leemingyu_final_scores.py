import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("""
    SELECT univ, exam_year, subject_type, my_score, avg_score, score_gap
    FROM student_past_exam_scores
    WHERE student_name = '이민규' AND avg_score IS NOT NULL
    ORDER BY univ, exam_year;
""")
rows = cursor.fetchall()
print(f"이민규 학생 평균 등록된 기출 성적: {len(rows)}건")
for r in rows:
    gap_str = f"+{r['score_gap']}" if r['score_gap'] is not None and r['score_gap'] > 0 else str(r['score_gap'])
    print(f"{r['univ']} ({r['exam_year']}년) : 내점수 {r['my_score']}점 | 평균 {r['avg_score']}점 | 격차 {gap_str}점")

cursor.close()
conn.close()
