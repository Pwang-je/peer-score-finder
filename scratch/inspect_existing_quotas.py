import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

print("=== 인하대학교 recruit_quota ===")
cursor.execute("SELECT major, department, college, general_quota, bachelor_quota, rural_quota, specialized_quota, is_new_quota FROM recruit_quota WHERE univ = '인하대학교'")
for r in cursor.fetchall()[:15]:
    print(r)

print("\n=== 홍익대학교(서울) recruit_quota ===")
cursor.execute("SELECT major, department, college, general_quota, bachelor_quota, rural_quota, specialized_quota, is_new_quota FROM recruit_quota WHERE univ = '홍익대학교(서울)'")
for r in cursor.fetchall():
    print(r)

print("\n=== 홍익대학교(세종) recruit_quota ===")
cursor.execute("SELECT major, department, college, general_quota, bachelor_quota, rural_quota, specialized_quota, is_new_quota FROM recruit_quota WHERE univ = '홍익대학교(세종)'")
for r in cursor.fetchall()[:10]:
    print(r)

cursor.close()
conn.close()
