import sys, os, pymysql, json
from datetime import datetime, date

sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

class CustomEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return super().default(obj)

def get_db_univ_pattern(kw):
    if "한국외대" in kw or "외대" in kw:
        return "%한국외국어%"
    elif "서울여대" in kw:
        return "%서울여자%"
    elif "숙명여대" in kw:
        return "%숙명여자%"
    elif "덕성여대" in kw:
        return "%덕성여자%"
    elif "동덕여대" in kw:
        return "%동덕여자%"
    elif "항공대" in kw:
        return "%한국항공%"
    return f"%{kw}%"

target_averages = [
    (2022, "건국대", 48.1),
    (2022, "경기대", 53.4),
    (2022, "서울여대", 55.1),
    (2022, "단국대", 55.7),
    (2022, "동국대", 59.0),
    (2022, "명지대", 52.6),
    (2022, "숭실대", 52.6),
    (2022, "한국외대", 57.6),
    (2023, "홍익대", 55.4),
    (2023, "경기대", 62.1),
    (2023, "한국항공대", 53.8),
    (2023, "단국대", 57.1),
    (2023, "한국외대", 52.7),
    (2023, "인하대", 61.5),
    (2023, "건국대", 59.0),
    (2023, "세종대", 61.0),
    (2023, "서강대", 61.7),
    (2024, "서울여대", 54.8),
    (2024, "명지대", 58.5),
    (2024, "숭실대", 56.8),
    (2024, "단국대", 60.4),
    (2024, "동국대", 59.4),
    (2024, "한국외대", 55.0),
    (2024, "숙명여대", 52.5),
    (2024, "인하대", 64.9),
    (2024, "건국대", 62.2),
    (2025, "경희대", 59.3),
    (2025, "단국대", 67.6),
    (2025, "세종대", 59.1),
    (2025, "한국외대", 56.7),
    (2025, "아주대", 52.1),
    (2025, "명지대", 66.0),
    (2025, "숭실대", 66.5),
    (2025, "경기대", 61.5),
    (2025, "홍익대", 59.1),
    (2026, "건국대", 59.9),
    (2021, "국민대", 57.6),
    (2026, "한국외대", 62.8),
    (2026, "경희대", 64.9),
    (2026, "한국항공대", 50.9),
]

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

# 1. 대상 레코드 백업
backup_list = []
for yr, kw, new_avg in target_averages:
    pat = get_db_univ_pattern(kw)
    cursor.execute("""
        SELECT *
        FROM student_past_exam_scores
        WHERE exam_year = %s AND univ LIKE %s
    """, (yr, pat))
    rows = cursor.fetchall()
    backup_list.extend(rows)

backup_file = "backup_past_exam_averages_before_update_20261130.json"
with open(backup_file, "w", encoding="utf-8") as f:
    json.dump(backup_list, f, ensure_ascii=False, indent=2, cls=CustomEncoder)
print(f"기존 레코드 백업 완료: {backup_file} (총 {len(backup_list)}건)")

# 2. 업데이트 실행
total_updated = 0
for yr, kw, new_avg in target_averages:
    pat = get_db_univ_pattern(kw)
    update_sql = """
        UPDATE student_past_exam_scores
        SET avg_score = %s,
            score_gap = CASE 
                WHEN my_score IS NOT NULL THEN ROUND(my_score - %s, 2)
                ELSE NULL 
            END,
            updated_at = CURRENT_TIMESTAMP
        WHERE exam_year = %s AND univ LIKE %s;
    """
    affected = cursor.execute(update_sql, (new_avg, new_avg, yr, pat))
    total_updated += affected
    print(f"업데이트: {yr}년 {kw} ({pat}) -> {new_avg}점 (반영: {affected}건)")

conn.commit()
print(f"\n총 업데이트 반영 건수: {total_updated}건")

# 3. 검증
cursor.execute("""
    SELECT exam_year, univ, COUNT(*) as cnt, AVG(avg_score) as final_avg
    FROM student_past_exam_scores
    WHERE avg_score IS NOT NULL
    GROUP BY exam_year, univ
    ORDER BY exam_year, univ;
""")
print("\n=== 최종 업데이트 후 평균 점수 현황 ===")
for r in cursor.fetchall():
    print(f"{r['exam_year']} | {r['univ']} | 건수: {r['cnt']} | 평균: {r['final_avg']}")

cursor.close()
conn.close()
