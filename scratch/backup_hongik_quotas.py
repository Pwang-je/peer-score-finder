import sys, os, pymysql, json
sys.path.append(os.path.abspath('backend'))
from tidb_db import DB_CONFIG

config = DB_CONFIG.copy()
config['database'] = 'peer_data'
conn = pymysql.connect(**config, cursorclass=pymysql.cursors.DictCursor)
cursor = conn.cursor()

cursor.execute("SELECT * FROM recruit_quota WHERE univ LIKE %s;", ('%홍익%',))
rows = cursor.fetchall()

# convert any non-serializable objects (like datetime) to string
for r in rows:
    for k, v in r.items():
        if hasattr(v, 'isoformat'):
            r[k] = v.isoformat()

backup_filename = "backup_hongik_recruit_quota_before_2027_update.json"
with open(backup_filename, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)

print(f"Backed up {len(rows)} Hongik recruit_quota records to {backup_filename}")

cursor.close()
conn.close()
