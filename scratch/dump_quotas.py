import pypdf

def dump_pages(pdf_path, pages, outfile):
    reader = pypdf.PdfReader(pdf_path)
    with open(outfile, "w", encoding="utf-8") as f:
        for p in pages:
            f.write(f"\n{'='*30} PAGE {p} {'='*30}\n")
            f.write(reader.pages[p-1].extract_text() or "")

# Hongik: pages 3, 4, 5, 6, 7
dump_pages(r"C:\Users\Pwang-Home\iCloudDrive\iCloud~com~mozkan~flashpdfsearch\27-모집요강\2027 홍익대학교 편입학모집요강.pdf", range(3, 8), "scratch/hongik_quota_dump.txt")
print("Saved hongik_quota_dump.txt")

# Inha: pages 2, 3, 4, 5, 6
dump_pages(r"W:\메시지방\이상교육\06. 편입정보\0. 2027 모집요강\2027 인하대 편입모집요강.pdf", range(2, 7), "scratch/inha_quota_dump.txt")
print("Saved inha_quota_dump.txt")
