import pypdf

def find_quota_table_pages(pdf_path):
    print(f"\n==========================================")
    print(f"Analyzing {pdf_path}")
    print(f"==========================================")
    reader = pypdf.PdfReader(pdf_path)
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        # Look for table indicators like table of 모집인원 or 모집단위
        if "모집단위" in text and ("모집인원" in text or "일반편입" in text):
            # Check if there are department names or numbers
            print(f"\n>>> Page {i+1} <<<")
            lines = [line.strip() for line in text.split("\n") if line.strip()]
            for line in lines[:35]:
                print(line)

find_quota_table_pages(r"C:\Users\Pwang-Home\Downloads\홍익대학교_2027학년도 편입학 모집요강_f.pdf")
find_quota_table_pages(r"C:\Users\Pwang-Home\Downloads\2027학년도 인하대학교 편입학 모집요강.pdf")
