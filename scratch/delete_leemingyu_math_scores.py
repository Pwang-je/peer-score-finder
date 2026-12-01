import os
import pymysql
import sys
import json
from datetime import datetime, date

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return super().default(obj)

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# 1. 대상 레코드 조회
select_sql = """
    SELECT *
    FROM student_past_exam_scores
    WHERE student_name = '이민규' 
      AND (subject_type = '수학' OR math_score IS NOT NULL)
    ORDER BY id ASC;
"""
cursor.execute(select_sql)
math_records = cursor.fetchall()

print(f"발견된 이민규 수학 기출 성적: {len(math_records)}건")
for r in math_records:
    print(r)

# 2. 백업 파일 저장
backup_file = "backup_leemingyu_math_scores_deleted_20261130.json"
with open(backup_file, "w", encoding="utf-8") as f:
    json.dump(math_records, f, ensure_ascii=False, indent=2, cls=CustomEncoder)
print(f"백업 완료: {backup_file}")

# 3. 삭제 실행
delete_sql = """
    DELETE FROM student_past_exam_scores
    WHERE student_name = '이민규' 
      AND (subject_type = '수학' OR math_score IS NOT NULL);
"""
affected = cursor.execute(delete_sql)
conn.commit()
print(f"TiDB 삭제 완료: {affected}건 반영됨.")

# 4. 검증: 삭제 후 이민규 학생의 모든 남은 기출 성적 확인
cursor.execute("""
    SELECT id, student_name, univ, exam_year, subject_type, my_score, eng_score, math_score, created_at
    FROM student_past_exam_scores
    WHERE student_name = '이민규'
    ORDER BY id DESC;
""")
remaining = cursor.fetchall()
print(f"\n최종 이민규 학생의 남은 기출 성적: 총 {len(remaining)}건 (수학 점수 완전 배제 확인)")
for r in remaining:
    print(r)

cursor.close()
conn.close()
