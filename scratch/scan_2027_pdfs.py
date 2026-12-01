import pypdf

def scan_pdf(pdf_path, name):
    print(f"\n==========================================")
    print(f"Scanning {name}: {pdf_path}")
    print(f"==========================================")
    reader = pypdf.PdfReader(pdf_path)
    print(f"Total pages: {len(reader.pages)}")
    for i, p in enumerate(reader.pages):
        text = p.extract_text() or ""
        # Check if page contains keywords
        if any(w in text for w in ["모집인원", "모집단위 및 모집인원", "선발인원"]):
            print(f"\n--- Page {i+1} ---")
            lines = [l.strip() for l in text.split("\n") if l.strip()]
            for l in lines[:40]:
                print(l)

scan_pdf(r"C:\Users\Pwang-Home\iCloudDrive\iCloud~com~mozkan~flashpdfsearch\27-모집요강\2027 홍익대학교 편입학모집요강.pdf", "홍익대학교")
scan_pdf(r"W:\메시지방\이상교육\06. 편입정보\0. 2027 모집요강\2027 인하대 편입모집요강.pdf", "인하대학교")
