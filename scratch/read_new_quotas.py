import pypdf
import sys

def parse_pdf_pages(pdf_path, max_pages=15):
    print(f"=== Reading {pdf_path} ===")
    reader = pypdf.PdfReader(pdf_path)
    print(f"Total pages: {len(reader.pages)}")
    
    for i in range(min(len(reader.pages), max_pages)):
        text = reader.pages[i].extract_text() or ""
        if any(keyword in text for keyword in ["모집인원", "모집단위", "선발인원", "전형별", "모집단위 및 모집인원", "일반편입"]):
            print(f"\n--- Page {i+1} (Keywords matched) ---")
            lines = text.split("\n")
            for line in lines[:50]:  # print first 50 lines of candidate page
                print(line)

parse_pdf_pages(r"C:\Users\Pwang-Home\Downloads\홍익대학교_2027학년도 편입학 모집요강_f.pdf")
print("\n" + "="*60 + "\n")
parse_pdf_pages(r"C:\Users\Pwang-Home\Downloads\2027학년도 인하대학교 편입학 모집요강.pdf")
