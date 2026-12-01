import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)

try:
    with conn.cursor() as cursor:
        # =====================================================================
        # 1. 가톨릭대학교 (Catholic University)
        # =====================================================================
        catholic_data = [
            # 신학대학
            {"major": "신학과", "dept": "인문", "college": "신학대학", "gen": 3, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            # 인문계열 (학사 2, 농어촌 1 / 인문+어문 일반 16)
            {"major": "국어국문학과", "dept": "인문", "college": "인문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 2, "rural": 1, "spe": 0},
            {"major": "철학과", "dept": "인문", "college": "인문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 2, "rural": 0, "spe": 0},
            {"major": "국사학과", "dept": "인문", "college": "인문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 2, "rural": 0, "spe": 0},
            # 어문계열 (학사 3 / 인문+어문 일반 16)
            {"major": "영어영문학부", "dept": "인문", "college": "어문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "중국언어문화학과", "dept": "인문", "college": "어문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "일어일본문화학과", "dept": "인문", "college": "어문계열", "gen": 0, "bac": 0, "gen_group": 16, "bac_group": 3, "rural": 0, "spe": 0},
            # 사회과학계열 (학사 3 / 사회+경영+국제 일반 13)
            {"major": "사회복지학과", "dept": "인문", "college": "사회과학계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "심리학과", "dept": "인문", "college": "사회과학계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "사회학과", "dept": "인문", "college": "사회과학계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 3, "rural": 0, "spe": 0},
            # 경영계열 (학사 3 / 사회+경영+국제 일반 13)
            {"major": "경영학과", "dept": "인문", "college": "경영계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "회계학과", "dept": "인문", "college": "경영계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 3, "rural": 0, "spe": 0},
            # 국제·법정경계열 (학사 4 / 사회+경영+국제 일반 13)
            {"major": "국제학부", "dept": "인문", "college": "국제·법정경계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "법학과", "dept": "인문", "college": "국제·법정경계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "경제학과", "dept": "인문", "college": "국제·법정경계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "행정학과", "dept": "인문", "college": "국제·법정경계열", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 4, "rural": 0, "spe": 0},
            # 생활과학계열 (학사 3 / 생활+자연+ICT+바이오 일반 17)
            {"major": "공간디자인·소비자학과", "dept": "인문", "college": "생활과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "의류학과", "dept": "인문", "college": "생활과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "아동학과", "dept": "인문", "college": "생활과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 3, "rural": 0, "spe": 0},
            {"major": "식품영양학과", "dept": "자연", "college": "생활과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 3, "rural": 0, "spe": 0},
            # 자연과학계열 (학사 2, 농어촌 2 / 생활+자연+ICT+바이오 일반 17)
            {"major": "화학과", "dept": "자연", "college": "자연과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 2, "rural": 0, "spe": 0},
            {"major": "수학과", "dept": "자연", "college": "자연과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 2, "rural": 0, "spe": 0},
            {"major": "물리학과", "dept": "자연", "college": "자연과학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 2, "rural": 2, "spe": 0},
            # ICT공학계열 (학사 5, 특성화 1 / 생활+자연+ICT+바이오 일반 17)
            {"major": "컴퓨터정보공학부", "dept": "자연", "college": "ICT공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "미디어기술콘텐츠학과", "dept": "자연", "college": "ICT공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "정보통신전자공학부", "dept": "자연", "college": "ICT공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 5, "rural": 0, "spe": 1},
            # 바이오융합공학계열 (학사 4 / 생활+자연+ICT+바이오 일반 17)
            {"major": "생명공학과", "dept": "자연", "college": "바이오융합공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "에너지환경공학과", "dept": "자연", "college": "바이오융합공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "바이오메디컬화학공학과", "dept": "자연", "college": "바이오융합공학계열", "gen": 0, "bac": 0, "gen_group": 17, "bac_group": 4, "rural": 0, "spe": 0},
            # 단독 모집단위
            {"major": "인공지능학과", "dept": "자연", "college": None, "gen": 8, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "데이터사이언스학과", "dept": "자연", "college": None, "gen": 4, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "바이오메디컬소프트웨어학과", "dept": "자연", "college": None, "gen": 3, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "약학과", "dept": "자연", "college": None, "gen": 5, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "간호학과", "dept": "자연", "college": None, "gen": 8, "bac": 4, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
        ]

        cursor.execute("DELETE FROM recruit_quota WHERE univ = '가톨릭대학교';")
        for d in catholic_data:
            cursor.execute("""
                INSERT INTO recruit_quota (
                    year, univ, department, major, general_quota, bachelor_quota,
                    rural_quota, specialized_quota, opportunity_quota, college,
                    bachelor_group_quota, general_group_quota, is_new_quota
                ) VALUES (
                    2026, '가톨릭대학교', %s, %s, %s, %s, %s, %s, 0, %s, %s, %s, 1
                );
            """, (d['dept'], d['major'], d['gen'], d['bac'], d['rural'], d['spe'], d['college'], d['bac_group'], d['gen_group']))

        # Update student_applications for 이은수
        cursor.execute("UPDATE student_applications SET major = '의류학과' WHERE univ = '가톨릭대학교' AND major LIKE '%의류%';")
        print("Updated Catholic University quotas and student application.")

        # =====================================================================
        # 2. 한국항공대학교 (Korea Aerospace University)
        # =====================================================================
        aerospace_data = [
            # 공과대학 (일반 31, 학사 4 통합선발)
            {"major": "우주공학전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "항공공학전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "기계공학전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "항공MRO전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "우주항공 신소재전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            {"major": "반도체 신소재전공", "dept": "자연", "college": "공과대학", "gen": 0, "bac": 0, "gen_group": 31, "bac_group": 4, "rural": 0, "spe": 0},
            # AI융합대학 (일반 22, 학사 5 통합선발, 재외국민 1)
            {"major": "인공지능전공", "dept": "자연", "college": "AI융합대학", "gen": 0, "bac": 0, "gen_group": 22, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "컴퓨터공학전공", "dept": "자연", "college": "AI융합대학", "gen": 0, "bac": 0, "gen_group": 22, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "반도체시스템전공", "dept": "자연", "college": "AI융합대학", "gen": 0, "bac": 0, "gen_group": 22, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "전자 및 항공전자전공", "dept": "자연", "college": "AI융합대학", "gen": 0, "bac": 0, "gen_group": 22, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "AI융합 ICT전공", "dept": "자연", "college": "AI융합대학", "gen": 0, "bac": 0, "gen_group": 22, "bac_group": 5, "rural": 0, "spe": 0},
            # 항공·경영대학 (일반 13, 학사 5 통합선발)
            {"major": "항공교통전공", "dept": "인문", "college": "항공·경영대학", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "물류전공", "dept": "인문", "college": "항공·경영대학", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "경영전공", "dept": "인문", "college": "항공·경영대학", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 5, "rural": 0, "spe": 0},
            {"major": "항공경영전공", "dept": "인문", "college": "항공·경영대학", "gen": 0, "bac": 0, "gen_group": 13, "bac_group": 5, "rural": 0, "spe": 0},
            # 단독 모집단위
            {"major": "스마트드론공학과", "dept": "자연", "college": None, "gen": 5, "bac": 1, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "AI자율주행시스템공학과", "dept": "자연", "college": None, "gen": 1, "bac": 1, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "자유전공학부(공학적성)", "dept": "자연", "college": None, "gen": 1, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
            {"major": "자유전공학부(이학/사회적성)", "dept": "인문", "college": None, "gen": 14, "bac": 0, "gen_group": 0, "bac_group": 0, "rural": 0, "spe": 0},
        ]

        cursor.execute("DELETE FROM recruit_quota WHERE univ = '한국항공대학교';")
        for d in aerospace_data:
            cursor.execute("""
                INSERT INTO recruit_quota (
                    year, univ, department, major, general_quota, bachelor_quota,
                    rural_quota, specialized_quota, opportunity_quota, college,
                    bachelor_group_quota, general_group_quota, is_new_quota
                ) VALUES (
                    2026, '한국항공대학교', %s, %s, %s, %s, %s, %s, 0, %s, %s, %s, 1
                );
            """, (d['dept'], d['major'], d['gen'], d['bac'], d['rural'], d['spe'], d['college'], d['bac_group'], d['gen_group']))

        print("Updated Korea Aerospace University quotas.")

        # =====================================================================
        # 3. 경기대학교 (Kyonggi University) - 학부 학사통합 정원 설정
        # =====================================================================
        kyonggi_updates = [
            ("글로벌어문학부", 4, ["독어독문전공", "프랑스어문전공", "일어일문전공", "중어중문전공", "러시아어문전공"]),
            ("공공안전학부", 3, ["범죄교정심리학전공", "경찰행정학전공"]),
            ("휴먼서비스학부", 2, ["사회복지학전공", "청소년학전공"]),
            ("공공인재학부", 2, ["행정학전공", "정치외교학전공"]),
            ("경제학부", 3, ["경제학전공", "응용통계학전공", "지식재산학전공"]),
            ("경영학부", 7, ["경영학전공", "회계세무학전공"]),
            ("AI컴퓨터공학부", 3, ["컴퓨터공학전공", "인공지능전공", "SW안전보안전공", "AI컴퓨터공학부 인공지능전공", "AI컴퓨터공학부 SW안전보안전공", "AI컴퓨터공학부 컴퓨터공학전공"]),
            ("바이오융합학부", 2, ["생명과학전공", "식품생물공학전공"]),
            ("전자공학부", 4, ["나노·반도체전공", "정보통신시스템전공", "전자공학부 나노·반도체전공", "전자공학부 정보통신시스템전공"]),
            ("신소재화학공학부", 4, ["신소재공학전공", "화학공학전공", "신소재화학공학부 신소재공학전공", "신소재화학공학부 화학공학전공"]),
            ("스마트시티공학부", 2, ["건축공학전공", "도시⋅교통공학전공", "스마트시티공학부 건축공학전공", "스마트시티공학부 도시⋅교통공학전공"]),
            ("호텔외식경영학부", 2, ["호텔경영전공", "외식·조리전공"]),
        ]

        for college_name, bac_group, major_names in kyonggi_updates:
            for m in major_names:
                cursor.execute("""
                    UPDATE recruit_quota 
                    SET college = %s, bachelor_group_quota = %s, bachelor_quota = 0
                    WHERE univ = '경기대학교' AND major = %s;
                """, (college_name, bac_group, m))

        print("Updated Kyonggi University quotas.")
        conn.commit()

finally:
    conn.close()
print("All grouping quota updates applied successfully!")
