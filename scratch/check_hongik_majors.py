import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

print("=== Hongik majors in peer_data ===")
cursor.execute("SELECT univ, major, COUNT(*) as cnt FROM peer_data WHERE univ LIKE '%홍익%' GROUP BY univ, major ORDER BY univ, cnt DESC;")
for r in cursor.fetchall():
    print(r)

print("\n=== Current Hongik in recruit_quota ===")
cursor.execute("SELECT univ, major, department, college, general_quota, bachelor_quota, rural_quota, specialized_quota, is_new_quota FROM recruit_quota WHERE univ LIKE '%홍익%' ORDER BY univ, id;")
for r in cursor.fetchall():
    print(r)

cursor.close()
conn.close()
