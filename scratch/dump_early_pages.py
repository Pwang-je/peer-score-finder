import pypdf

def print_page_range(pdf_path, start_page, end_page, outfile):
    reader = pypdf.PdfReader(pdf_path)
    with open(outfile, "w", encoding="utf-8") as f:
        for p in range(start_page - 1, end_page):
            f.write(f"\n{'='*30} PAGE {p+1} {'='*30}\n")
            text = reader.pages[p].extract_text() or ""
            f.write(text)

# Let's inspect Hongik first
print_page_range(r"C:\Users\Pwang-Home\Downloads\홍익대학교_2027학년도 편입학 모집요강_f.pdf", 1, 10, "scratch/hongik_pages_1_10.txt")
print("Saved hongik_pages_1_10.txt")

# Let's inspect Inha pages 1-10
print_page_range(r"C:\Users\Pwang-Home\Downloads\2027학년도 인하대학교 편입학 모집요강.pdf", 1, 10, "scratch/inha_pages_1_10.txt")
print("Saved inha_pages_1_10.txt")
