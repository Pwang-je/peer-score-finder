with open("backend/main.py", "r", encoding="utf-8") as f:
    code = f.read()

target = """            avg_score = None
            if avg_col and pd.notna(row[avg_col]):
                try: avg_score = float(re.sub(r"[^\\d.]", "", str(row[avg_col])))
                except Exception: pass
            
            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - avg_score, 2)"""

replacement = """            avg_score = None
            if avg_col and pd.notna(row[avg_col]):
                try: avg_score = float(re.sub(r"[^\\d.]", "", str(row[avg_col])))
                except Exception: pass
            
            if avg_score is None or avg_score <= 0:
                avg_score = get_official_past_exam_avg(curr_u_name, exam_year)

            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - avg_score, 2)"""

assert target in code, "Target not found"
code = code.replace(target, replacement, 1)

with open("backend/main.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Successfully updated single row upload official avg logic!")
