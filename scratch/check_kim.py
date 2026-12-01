import pymysql

DB_CONFIG = {
    'host': 'gateway01.ap-northeast-1.prod.aws.tidbcloud.com',
    'port': 4000,
    'user': '3BAijZ6wxqbmp3n.root',
    'password': 'BDs2xnssZHYNtQS2',
    'database': 'peer_data',
    'charset': 'utf8mb4',
    'ssl': {'ca': None}
}

conn = pymysql.connect(**DB_CONFIG)
cursor = conn.cursor(pymysql.cursors.DictCursor)

cursor.execute("DESCRIBE peer_data;")
for col in cursor.fetchall():
    print(f"  {col['Field']}: {col['Type']}")

print("\n--- 1. 항공대 관련 합격생 중 '김현수' 검색 ---")
cursor.execute("""
    SELECT * FROM peer_data 
    WHERE (univ LIKE '%항공%' OR univ LIKE '%한국항공%') 
      AND (name LIKE '%김현수%' OR student_name LIKE '%김현수%')
""") if False else None

# 컬럼명에 따라 조회
cursor.execute("SELECT * FROM peer_data WHERE (univ LIKE '%항공%' OR univ LIKE '%한국항공%') LIMIT 1;")
sample = cursor.fetchone()
print("샘플 데이터 키:", list(sample.keys()) if sample else "None")

name_col = 'name' if sample and 'name' in sample else 'student_name'
major_col = 'major' if sample and 'major' in sample else 'dept'

cursor.execute(f"""
    SELECT * FROM peer_data 
    WHERE (univ LIKE '%항공%' OR univ LIKE '%한국항공%') 
      AND {name_col} LIKE '%김현수%'
""")
kim_rows = cursor.fetchall()
print(f"\n항공대 김현수 학생 레코드 ({len(kim_rows)}건):")
for r in kim_rows:
    print(r)

print("\n--- 2. 항공대 2025년도 AI융합대학 또는 AI 관련 레코드 ---")
cursor.execute(f"""
    SELECT year, univ, {name_col}, major, type, eng, math 
    FROM peer_data 
    WHERE (univ LIKE '%항공%' OR univ LIKE '%한국항공%') 
      AND (major LIKE '%AI%' OR major LIKE '%융합%')
    LIMIT 20
""")
for r in cursor.fetchall():
    print(r)

print("\n--- 3. 항공대 2025년도 전체 합격생 목록 ---")
cursor.execute(f"""
    SELECT year, univ, {name_col}, major, type, eng, math 
    FROM peer_data 
    WHERE (univ LIKE '%항공%' OR univ LIKE '%한국항공%') 
      AND year = 2025
""")
for r in cursor.fetchall():
    print(r)

conn.close()
