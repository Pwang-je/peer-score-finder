import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

# 대학명 표준화 함수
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

total_matched_rows = 0
unmatched_targets = []

for yr, kw, avg in target_averages:
    pat = get_db_univ_pattern(kw)
    cursor.execute("""
        SELECT DISTINCT univ, COUNT(*) as cnt, AVG(avg_score) as curr_avg
        FROM student_past_exam_scores
        WHERE exam_year = %s AND univ LIKE %s
        GROUP BY univ
    """, (yr, pat))
    matched = cursor.fetchall()
    if not matched:
        print(f"[MISSING] {yr}년 {kw} (패턴: {pat}, {avg}점) -> DB에 일치하는 데이터 없음")
        unmatched_targets.append((yr, kw, avg))
    else:
        cnt_sum = sum(m['cnt'] for m in matched)
        univs_str = ", ".join([f"{m['univ']}({m['cnt']}건, 현재평균:{m['curr_avg']})" for m in matched])
        print(f"[OK] {yr}년 {kw} -> {avg}점 | 대상: {univs_str} (총 {cnt_sum}건)")
        total_matched_rows += cnt_sum

print(f"\n총 매칭된 레코드 수: {total_matched_rows}건")
print(f"미매칭 타겟 수: {len(unmatched_targets)}건")

cursor.close()
conn.close()
