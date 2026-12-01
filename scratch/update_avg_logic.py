with open("backend/main.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. save_student_past_exam
target_1 = """    score_gap = None
    if data.avg_score is not None and data.avg_score > 0:
        score_gap = round(my_score - float(data.avg_score), 2)"""

replacement_1 = """    avg_score = data.avg_score
    if avg_score is None or avg_score <= 0:
        avg_score = get_official_past_exam_avg(data.univ, data.exam_year)

    score_gap = None
    if avg_score is not None and avg_score > 0:
        score_gap = round(my_score - float(avg_score), 2)"""

assert target_1 in code, "Target 1 not found"
code = code.replace(target_1, replacement_1, 1)

# 2. save_student_past_exams_batch
target_2 = """            score_gap = None
            if item.avg_score is not None and item.avg_score > 0:
                score_gap = round(my_score - float(item.avg_score), 2)"""

replacement_2 = """            avg_score = item.avg_score
            if avg_score is None or avg_score <= 0:
                avg_score = get_official_past_exam_avg(item.univ, item.exam_year)

            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - float(avg_score), 2)"""

assert target_2 in code, "Target 2 not found"
code = code.replace(target_2, replacement_2, 1)

# 3. upload_past_exam_excel (와이드형)
target_3 = """                eng_score = score if subj_type == "영어" else None
                math_score = score if subj_type == "수학" else None
                records.append((s_name, curr_u_name, yr_val, subj_type, score, None, None, eng_score, math_score, memo))"""

replacement_3 = """                eng_score = score if subj_type == "영어" else None
                math_score = score if subj_type == "수학" else None
                official_avg = get_official_past_exam_avg(curr_u_name, yr_val)
                gap = round(score - official_avg, 2) if official_avg else None
                records.append((s_name, curr_u_name, yr_val, subj_type, score, official_avg, gap, eng_score, math_score, memo))"""

assert target_3 in code, "Target 3 not found"
code = code.replace(target_3, replacement_3, 1)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Successfully updated default avg_score logic in backend/main.py!")
