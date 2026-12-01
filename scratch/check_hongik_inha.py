import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

print("=== recruit_quota universities ===")
cursor.execute("SELECT DISTINCT univ, COUNT(*) as cnt FROM recruit_quota GROUP BY univ ORDER BY univ;")
for r in cursor.fetchall():
    print(r)

print("\n=== peer_data Hongik check ===")
cursor.execute("SELECT DISTINCT univ, COUNT(*) as cnt FROM peer_data WHERE univ LIKE '%홍익%' GROUP BY univ;")
for r in cursor.fetchall():
    print(r)

print("\n=== peer_data Inha check ===")
cursor.execute("SELECT DISTINCT univ, COUNT(*) as cnt FROM peer_data WHERE univ LIKE '%인하%' GROUP BY univ;")
for r in cursor.fetchall():
    print(r)

cursor.close()
conn.close()
