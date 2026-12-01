with open("backend/main.py", "r", encoding="utf-8") as f:
    code = f.read()

target_single = """        data.student_name,
        data.univ,
        data.exam_year,
        subject_type,
        my_score,
        data.avg_score,
        score_gap,"""

replacement_single = """        data.student_name,
        data.univ,
        data.exam_year,
        subject_type,
        my_score,
        avg_score,
        score_gap,"""

assert target_single in code, "target_single not found"
code = code.replace(target_single, replacement_single, 1)

target_batch = """                data.student_name,
                item.univ,
                item.exam_year,
                subj,
                my_score,
                item.avg_score,
                score_gap,"""

replacement_batch = """                data.student_name,
                item.univ,
                item.exam_year,
                subj,
                my_score,
                avg_score,
                score_gap,"""

assert target_batch in code, "target_batch not found"
code = code.replace(target_batch, replacement_batch, 1)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Successfully replaced avg_score in parameters!")
