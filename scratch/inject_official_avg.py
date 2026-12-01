import os

with open("backend/main.py", "r", encoding="utf-8") as f:
    code = f.read()

official_map_code = '''
# 🏛️ 학교별/연도별 공식 기출고사 평균 점수 기준표 (관리자 확정)
OFFICIAL_PAST_EXAM_AVERAGES = {
    (2022, "건국"): 48.1,
    (2022, "경기"): 53.4,
    (2022, "서울여"): 55.1,
    (2022, "단국"): 55.7,
    (2022, "동국"): 59.0,
    (2022, "명지"): 52.6,
    (2022, "숭실"): 52.6,
    (2022, "외대"): 57.6,
    (2022, "한국외"): 57.6,
    (2023, "홍익"): 55.4,
    (2023, "경기"): 62.1,
    (2023, "항공"): 53.8,
    (2023, "한국항공"): 53.8,
    (2023, "단국"): 57.1,
    (2023, "외대"): 52.7,
    (2023, "한국외"): 52.7,
    (2023, "인하"): 61.5,
    (2023, "건국"): 59.0,
    (2023, "세종"): 61.0,
    (2023, "서강"): 61.7,
    (2024, "서울여"): 54.8,
    (2024, "명지"): 58.5,
    (2024, "숭실"): 56.8,
    (2024, "단국"): 60.4,
    (2024, "동국"): 59.4,
    (2024, "외대"): 55.0,
    (2024, "한국외"): 55.0,
    (2024, "숙명여"): 52.5,
    (2024, "인하"): 64.9,
    (2024, "건국"): 62.2,
    (2025, "경희"): 59.3,
    (2025, "단국"): 67.6,
    (2025, "세종"): 59.1,
    (2025, "외대"): 56.7,
    (2025, "한국외"): 56.7,
    (2025, "아주"): 52.1,
    (2025, "명지"): 66.0,
    (2025, "숭실"): 66.5,
    (2025, "경기"): 61.5,
    (2025, "홍익"): 59.1,
    (2026, "건국"): 59.9,
    (2021, "국민"): 57.6,
    (2026, "외대"): 62.8,
    (2026, "한국외"): 62.8,
    (2026, "경희"): 64.9,
    (2026, "항공"): 50.9,
    (2026, "한국항공"): 50.9,
}

def get_official_past_exam_avg(univ: str, year: int) -> Optional[float]:
    """대학명과 기출연도에 맞는 공식 평균 점수 반환 (없으면 None)"""
    if not univ or not year:
        return None
    for (yr, kw), avg in OFFICIAL_PAST_EXAM_AVERAGES.items():
        if yr == year and kw in univ:
            return avg
    return None
'''

target = "@app.post(\"/api/student-past-exams\")"
assert target in code, "Target endpoint not found"
new_code = code.replace(target, official_map_code + "\n\n" + target, 1)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(new_code)

print("Successfully injected OFFICIAL_PAST_EXAM_AVERAGES into backend/main.py!")
