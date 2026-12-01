import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("SELECT major, college, department, general_quota, bachelor_quota, rural_quota, specialized_quota FROM recruit_quota WHERE univ = '인하대학교' AND general_quota = 0 AND bachelor_quota = 0 AND rural_quota = 0 AND specialized_quota = 0;")
rows = cursor.fetchall()
print(f"Zero quota rows in Inha: {len(rows)}")
for r in rows:
    print(r)

cursor.close()
conn.close()
