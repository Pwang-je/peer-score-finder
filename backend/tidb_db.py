import pymysql

# TiDB Cloud 접속 설정
DB_CONFIG = {
    'host': 'gateway01.ap-northeast-1.prod.aws.tidbcloud.com',
    'port': 4000,
    'user': '3BAijZ6wxqbmp3n.root',
    'password': 'BDs2xnssZHYNtQS2',
    'charset': 'utf8mb4',
    'ssl': {'ca': None}  # TiDB SSL 필수 옵션
}

def init_database():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        cursor = conn.cursor()
        print(" TiDB Cloud 접속 성공!")

        # peer_data 데이터베이스 생성
        cursor.execute("CREATE DATABASE IF NOT EXISTS peer_data CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        print(" peer_data 데이터베이스 생성 완료!")

        conn.commit()
        cursor.close()
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        init_database()
    except Exception as e:
        print(" 접속 실패 에러:", e)