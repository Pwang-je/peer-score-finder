import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

# Data for Hongik University (Seoul) - 2027 모집요강
seoul_data = [
    # 자연 - 공과대학
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "전자·전기공학부", "gen": 10, "bac": 7, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "신소재·화공시스템공학부 신소재공학전공", "gen": 2, "bac": 2, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "신소재·화공시스템공학부 화학공학전공", "gen": 4, "bac": 3, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "컴퓨터공학과", "gen": 7, "bac": 5, "rural": 4, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "산업·데이터공학과", "gen": 15, "bac": 2, "rural": 0, "spec": 1},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "기계·시스템디자인공학과", "gen": 5, "bac": 5, "rural": 2, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "건설환경공학과", "gen": 2, "bac": 1, "rural": 1, "spec": 1},
    # 인문 - 경영대학
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "경영학부 경영학전공", "gen": 14, "bac": 9, "rural": 5, "spec": 0},
    # 인문 - 문과대학
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "영어영문학과", "gen": 0, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "독어독문학과", "gen": 0, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "불어불문학과", "gen": 0, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "국어국문학과", "gen": 0, "bac": 0, "rural": 1, "spec": 0},
    # 인문 - 법과대학
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "법학부", "gen": 8, "bac": 4, "rural": 0, "spec": 0},
    # 인문 - 경제학부
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "경제학부 경제학전공", "gen": 2, "bac": 1, "rural": 0, "spec": 0},
    # 자연 - 서울캠퍼스자율전공
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "서울캠퍼스자율전공(전자·전기공학부)", "gen": 0, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "서울캠퍼스자율전공(컴퓨터공학과)", "gen": 0, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "자연", "major": "서울캠퍼스자율전공(기계·시스템디자인공학과)", "gen": 0, "bac": 1, "rural": 0, "spec": 0},
    # 인문 - 서울캠퍼스자율전공
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(경영학부 경영학전공)", "gen": 0, "bac": 2, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(영어영문학과)", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(독어독문학과)", "gen": 2, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(불어불문학과)", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(국어국문학과)", "gen": 2, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "인문", "major": "서울캠퍼스자율전공(법학부)", "gen": 0, "bac": 1, "rural": 0, "spec": 0},
    # 예체능 - 공연예술학부
    {"univ": "홍익대학교(서울)", "department": "예체능", "major": "공연예술학부 뮤지컬전공", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "예체능", "major": "공연예술학부 실용음악전공(드럼)", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(서울)", "department": "예체능", "major": "공연예술학부 실용음악전공(작곡)", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
]

# Data for Hongik University (Sejong) - 2027 모집요강
sejong_data = [
    # 자연 - 과학기술대학
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "전자전기융합공학과", "gen": 6, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "소프트웨어융합학과", "gen": 6, "bac": 0, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "나노신소재학과", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "건축공학부 건축디자인전공(5년제)", "gen": 4, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "건축공학부 건축공학전공", "gen": 3, "bac": 0, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "기계정보공학과", "gen": 3, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "조선해양공학과", "gen": 4, "bac": 0, "rural": 2, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "바이오화학공학과", "gen": 5, "bac": 0, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "게임학부 게임소프트웨어전공(공학계)", "gen": 4, "bac": 1, "rural": 0, "spec": 0},
    # 인문 - 상경대학
    {"univ": "홍익대학교(세종)", "department": "인문", "major": "상경학부 회계학전공", "gen": 4, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "인문", "major": "상경학부 금융보험학전공", "gen": 1, "bac": 0, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "인문", "major": "상경학부 글로벌경영전공", "gen": 5, "bac": 2, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "인문", "major": "광고홍보학부", "gen": 10, "bac": 3, "rural": 0, "spec": 0},
    # 예체능 - 조형대학 / 게임학부
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "디자인컨버전스학부", "gen": 17, "bac": 5, "rural": 2, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "영상·애니메이션학부", "gen": 5, "bac": 3, "rural": 1, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "게임학부 게임그래픽디자인전공(미술계)", "gen": 2, "bac": 1, "rural": 2, "spec": 0},
    # 세종캠퍼스자율전공
    {"univ": "홍익대학교(세종)", "department": "자연", "major": "세종캠퍼스자율전공(게임학부 게임소프트웨어전공(공학계))", "gen": 3, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "인문", "major": "세종캠퍼스자율전공(광고홍보학부)", "gen": 9, "bac": 2, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "세종캠퍼스자율전공(디자인컨버전스학부)", "gen": 21, "bac": 4, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "세종캠퍼스자율전공(영상·애니메이션학부)", "gen": 11, "bac": 2, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "세종캠퍼스자율전공(게임학부 게임그래픽디자인전공(미술계))", "gen": 5, "bac": 1, "rural": 0, "spec": 0},
    {"univ": "홍익대학교(세종)", "department": "예체능", "major": "세종캠퍼스자율전공(산업스포츠학과)", "gen": 6, "bac": 0, "rural": 0, "spec": 0},
]

# Validation
seoul_gen = sum(d['gen'] for d in seoul_data)
seoul_bac = sum(d['bac'] for d in seoul_data)
seoul_rural = sum(d['rural'] for d in seoul_data)
seoul_spec = sum(d['spec'] for d in seoul_data)
print(f"Seoul validation: gen={seoul_gen} (exp 78), bac={seoul_bac} (exp 47), rural={seoul_rural} (exp 16), spec={seoul_spec} (exp 2)")
assert (seoul_gen, seoul_bac, seoul_rural, seoul_spec) == (78, 47, 16, 2), "Seoul totals mismatch!"

sejong_gen = sum(d['gen'] for d in sejong_data)
sejong_bac = sum(d['bac'] for d in sejong_data)
sejong_rural = sum(d['rural'] for d in sejong_data)
sejong_spec = sum(d['spec'] for d in sejong_data)
print(f"Sejong validation: gen={sejong_gen} (exp 135), bac={sejong_bac} (exp 26), rural={sejong_rural} (exp 11), spec={sejong_spec} (exp 0)")
assert (sejong_gen, sejong_bac, sejong_rural, sejong_spec) == (135, 26, 11, 0), "Sejong totals mismatch!"

all_data = seoul_data + sejong_data

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)

try:
    with conn.cursor() as cursor:
        # Delete existing 2026 records for Hongik Seoul and Sejong
        cursor.execute("DELETE FROM recruit_quota WHERE univ IN ('홍익대학교(서울)', '홍익대학교(세종)');")
        print(f"Deleted old recruit_quota rows for Hongik.")

        # Insert new records
        insert_sql = """
            INSERT INTO recruit_quota (
                year, univ, department, major, general_quota, bachelor_quota,
                rural_quota, specialized_quota, opportunity_quota, is_new_quota
            ) VALUES (
                2026, %s, %s, %s, %s, %s, %s, %s, 0, 1
            );
        """
        for d in all_data:
            cursor.execute(insert_sql, (
                d['univ'], d['department'], d['major'], d['gen'], d['bac'], d['rural'], d['spec']
            ))

        conn.commit()
        print(f"Successfully inserted {len(all_data)} rows for Hongik University (Seoul & Sejong) with is_new_quota=1.")

        # Verify DB values
        cursor.execute("""
            SELECT univ, 
                   COUNT(*) as cnt, 
                   SUM(general_quota) as gen, 
                   SUM(bachelor_quota) as bac, 
                   SUM(rural_quota) as rural, 
                   SUM(specialized_quota) as spec,
                   MAX(is_new_quota) as is_new
            FROM recruit_quota 
            WHERE univ LIKE '%홍익%' 
            GROUP BY univ;
        """)
        results = cursor.fetchall()
        for r in results:
            print("DB Result:", r)

finally:
    conn.close()
