import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("SELECT major, department, college, general_quota, bachelor_quota, rural_quota, specialized_quota FROM recruit_quota WHERE univ = '인하대학교' ORDER BY id;")
rows = cursor.fetchall()
print(f"Total Inha rows in DB: {len(rows)}")
for r in rows:
    print(r)

cursor.close()
conn.close()
