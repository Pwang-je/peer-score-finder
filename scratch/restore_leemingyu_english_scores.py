import os
import pymysql
import sys
import json
from datetime import datetime

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

# 1. 백업 데이터 로드
backup_file = "backup_leemingyu_past_exam_english_deleted_20261130.json"
with open(backup_file, "r", encoding="utf-8") as f:
    records = json.load(f)

print(f"로드된 복구 대상 레코드: {len(records)}건")

# 2. TiDB 연결
config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# 3. INSERT 실행 (수학 점수 없음, subject_type='영어' 검증)
restored_count = 0
for r in records:
    if r.get('subject_type') != '영어':
        print(f"경고: 영어가 아닌 레코드 제외: {r}")
        continue
    
    # INSERT INTO student_past_exam_scores
    insert_sql = """
        INSERT INTO student_past_exam_scores
        (student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, percentile, is_unofficial, memo, eng_score, math_score)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            my_score = VALUES(my_score),
            avg_score = VALUES(avg_score),
            score_gap = VALUES(score_gap),
            percentile = VALUES(percentile),
            is_unofficial = VALUES(is_unofficial),
            memo = VALUES(memo),
            eng_score = VALUES(eng_score),
            math_score = VALUES(math_score),
            updated_at = CURRENT_TIMESTAMP;
    """
    params = (
        r['student_name'],
        r['univ'],
        r['exam_year'],
        r['subject_type'],
        r['my_score'],
        r.get('avg_score'),
        r.get('score_gap'),
        r.get('percentile', ''),
        r.get('is_unofficial', 1),
        r.get('memo', ''),
        r.get('eng_score'),
        None # math_score는 무조건 None
    )
    cursor.execute(insert_sql, params)
    restored_count += 1

conn.commit()
print(f"TiDB 복구 완료: {restored_count}건 반영됨.")

# 4. 검증: 현재 이민규 학생의 전체 기출 성적 확인
cursor.execute("""
    SELECT subject_type, COUNT(*) as cnt, MIN(exam_year) as min_yr, MAX(exam_year) as max_yr
    FROM student_past_exam_scores
    WHERE student_name = '이민규'
    GROUP BY subject_type;
""")
print("\n=== 이민규 학생 과목별 기출 성적 현황 ===")
for row in cursor.fetchall():
    print(row)

cursor.execute("""
    SELECT univ, exam_year, subject_type, my_score, eng_score, math_score
    FROM student_past_exam_scores
    WHERE student_name = '이민규'
    ORDER BY univ, exam_year;
""")
all_scores = cursor.fetchall()
print(f"\n총 등록된 기출 성적 건수: {len(all_scores)}건")
print("샘플 5건:")
for s in all_scores[:5]:
    print(s)

cursor.close()
conn.close()
