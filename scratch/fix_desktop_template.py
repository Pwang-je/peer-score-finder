import openpyxl
import os

desktop_template = r"C:\Users\Pwang-Home\Desktop\past_exam_all_years_template.xlsx"
if os.path.exists(desktop_template):
    wb = openpyxl.load_workbook(desktop_template)
    ws = wb["기출성적입력"]
    # 6번째 행 (header: 1, 예시1: 2, 예시2: 3, 예시3: 4, 예시4(영어): 5, 예시4(수학): 6)
    row_val = [cell.value for cell in ws[6]]
    print("Row 6 in desktop template:", row_val)
    if row_val[0] is None and row_val[1] == "한양대학교" and row_val[2] == "수학":
        ws.delete_rows(6, 1)
        wb.save(desktop_template)
        print("Row 6 deleted successfully from desktop template!")
    else:
        print("Row 6 did not match, please inspect manually.")
