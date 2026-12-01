import sys
import os
import pymysql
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
      AND subject_type = '영어'
      AND id >= 450005 AND id <= 450050
    ORDER BY id ASC;
"""
cursor.execute(select_sql)
targets = cursor.fetchall()

print(f"발견된 삭제 대상 레코드 수: {len(targets)}건")

if len(targets) != 46:
    print(f"경고: 예상된 46건과 일치하지 않습니다 ({len(targets)}건). 중단합니다.")
    cursor.close()
    conn.close()
    sys.exit(1)

# 2. 백업 파일 생성
backup_file = "backup_leemingyu_past_exam_english_deleted_20261130.json"
with open(backup_file, "w", encoding="utf-8") as f:
    json.dump(targets, f, ensure_ascii=False, indent=2, cls=CustomEncoder)
print(f"백업 완료: {backup_file} (총 {len(targets)}건)")

# 3. 삭제 실행
delete_sql = """
    DELETE FROM student_past_exam_scores
    WHERE student_name = '이민규' 
      AND subject_type = '영어'
      AND id >= 450005 AND id <= 450050;
"""
affected = cursor.execute(delete_sql)
conn.commit()
print(f"TiDB 삭제 완료: {affected}건 반영됨.")

# 4. 검증: 삭제 후 이민규 학생의 남아있는 기출성적 확인
cursor.execute("""
    SELECT id, student_name, univ, exam_year, subject_type, my_score, created_at
    FROM student_past_exam_scores
    WHERE student_name = '이민규'
    ORDER BY id DESC;
""")
remaining = cursor.fetchall()
print(f"\n현재 이민규 학생의 남은 기출 성적: 총 {len(remaining)}건")
for r in remaining:
    print(r)

cursor.close()
conn.close()
