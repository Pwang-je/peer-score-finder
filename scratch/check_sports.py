import sys, os, pymysql
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("SELECT DISTINCT univ, major FROM peer_data WHERE major LIKE '%스포츠%' OR major LIKE '%공연%' OR major LIKE '%음악%';")
print('peer_data:', cursor.fetchall())

cursor.execute("SELECT DISTINCT univ, major FROM recruit_quota WHERE major LIKE '%스포츠%' OR major LIKE '%공연%' OR major LIKE '%음악%';")
print('recruit_quota:', cursor.fetchall())

cursor.close()
conn.close()
