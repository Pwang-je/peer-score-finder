import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("SELECT DISTINCT univ FROM recruit_quota WHERE univ LIKE '%홍익%';")
print("recruit_quota:", cursor.fetchall())

cursor.execute("SELECT DISTINCT univ FROM student_applications WHERE univ LIKE '%홍익%';")
print("student_applications:", cursor.fetchall())

cursor.execute("SELECT DISTINCT univ FROM univ_eligibility WHERE univ LIKE '%홍익%';")
print("univ_eligibility:", cursor.fetchall())

cursor.close()
conn.close()
