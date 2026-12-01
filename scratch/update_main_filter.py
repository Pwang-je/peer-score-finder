with open("backend/main.py", "r", encoding="utf-8") as f:
    content = f.read()

target = """    if is_wide_year_format:
        # 가로형 년도 컬럼 처리
        for _, row in df.iterrows():
            s_name = str(row[student_col]).strip() if student_col and pd.notna(row[student_col]) else ""
            if not s_name or s_name in ['nan', 'None']:
                s_name = (default_student or "").strip()
            if not s_name:
                skipped_count += 1
                continue

            # 🌟 템플릿의 [작성예시] 행은 DB 저장 시 자동 제외
            if any(kw in s_name for kw in ['[작성예시', '작성예시', '[예시', '예시1', '예시2', '예시3', '예시4', '홍길동', '이순신', '강감찬', '유관순']):
                continue"""

replacement = """    example_kws = ['[작성예시', '작성예시', '[예시', '예시1', '예시2', '예시3', '예시4', '홍길동', '이순신', '강감찬', '유관순', '영/수 분리 채점', '자연계열 수학만', '인문계열은 과목에', '통합/합산 점수']

    if is_wide_year_format:
        # 가로형 년도 컬럼 처리
        for _, row in df.iterrows():
            row_str = " ".join([str(v) for v in row.values if pd.notna(v)])
            # 🌟 템플릿의 [작성예시] 관련 행은 행 전체 내용(메모/가이드 등)을 포함하여 DB 저장 시 자동 제외
            if any(kw in row_str for kw in example_kws):
                continue

            raw_s = str(row[student_col]).strip() if student_col and pd.notna(row[student_col]) else ""
            if any(kw in raw_s for kw in example_kws):
                continue

            s_name = raw_s
            if not s_name or s_name in ['nan', 'None']:
                s_name = (default_student or "").strip()
            if not s_name:
                skipped_count += 1
                continue

            if any(kw in s_name for kw in example_kws):
                continue"""

assert target in content, "Target string not found in backend/main.py"
new_content = content.replace(target, replacement, 1)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(new_content)

print("Successfully updated backend/main.py!")
