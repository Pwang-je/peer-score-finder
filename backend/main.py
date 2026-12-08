from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import io
import queue
import threading
import time
import pandas as pd
import pymysql
import re
import numpy as np
from sklearn.neighbors import NearestNeighbors
from pydantic import BaseModel
from typing import Optional, List


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# TiDB Cloud DB 설정
DB_CONFIG = {
    'host': 'gateway01.ap-northeast-1.prod.aws.tidbcloud.com',
    'port': 4000,
    'user': '3BAijZ6wxqbmp3n.root',
    'password': 'BDs2xnssZHYNtQS2',
    'db': 'peer_data',
    'charset': 'utf8mb4',
    'ssl': {'ca': None},
    'connect_timeout': 10,
    'read_timeout': 30,
    'write_timeout': 30,
}


class _PooledConnection:
    """Thread-safe wrapper returning PyMySQL connection to pool on close()."""

    def __init__(self, pool, raw_conn):
        self._pool = pool
        self._conn = raw_conn
        self._returned = False
        self.last_used = time.monotonic()

    def cursor(self, *args, **kwargs):
        return self._conn.cursor(*args, **kwargs)

    def commit(self):
        return self._conn.commit()

    def rollback(self):
        return self._conn.rollback()

    def ping(self, reconnect=True):
        return self._conn.ping(reconnect=reconnect)

    def close(self):
        if self._returned:
            return
        self._returned = True
        self._pool._checkin(self._conn)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            try:
                self._conn.rollback()
            except Exception:
                pass
        self.close()

    def __getattr__(self, name):
        return getattr(self._conn, name)


class _TiDBConnectionPool:
    def __init__(self, max_size: int = 12, idle_ping_seconds: float = 20.0):
        self._max_size = max_size
        self._idle_ping_seconds = idle_ping_seconds
        self._pool: queue.LifoQueue = queue.LifoQueue(maxsize=max_size)
        self._lock = threading.Lock()
        self._created = 0

    def _new_raw_connection(self):
        return pymysql.connect(**DB_CONFIG)

    def checkout(self) -> _PooledConnection:
        while True:
            try:
                raw_conn, returned_at = self._pool.get_nowait()
            except queue.Empty:
                break

            try:
                if not getattr(raw_conn, "open", False):
                    raise pymysql.err.OperationalError("closed")
                if time.monotonic() - returned_at >= self._idle_ping_seconds:
                    raw_conn.ping(reconnect=True)
                return _PooledConnection(self, raw_conn)
            except Exception:
                try:
                    raw_conn.close()
                except Exception:
                    pass
                with self._lock:
                    if self._created > 0:
                        self._created -= 1

        raw_conn = self._new_raw_connection()
        with self._lock:
            self._created += 1
        return _PooledConnection(self, raw_conn)

    def _checkin(self, raw_conn):
        try:
            if not getattr(raw_conn, "open", False):
                raise RuntimeError("closed")
            try:
                raw_conn.rollback()
            except Exception:
                pass
            self._pool.put_nowait((raw_conn, time.monotonic()))
        except Exception:
            try:
                raw_conn.close()
            except Exception:
                pass
            with self._lock:
                if self._created > 0:
                    self._created -= 1


DB_POOL = _TiDBConnectionPool(max_size=12, idle_ping_seconds=20.0)


# DB 연결 헬퍼 함수 (커넥션 풀에서 재사용)
def get_db_connection():
    return DB_POOL.checkout()

ALLOWED_STUDENTS = [
    "강승현", "고시후", "권도윤", "김가연_1", "김도현", "김민결", "김민재",
    "김병준", "김보승", "김서현", "김수겸", "김승은", "김승재", "김시윤", "김아진",
    "김예은", "김정섭", "김준호", "김지훈", "김진", "김진욱", "김태규", "김현빈",
    "류화윤", "문건호", "문빈", "박도현", "박선민", "박성호", "박우영", "박유경",
    "박진헌", "방지영", "서하늘", "석유나", "성현서", "신재원", "심재인", "양은채", "유지원",
    "윤정한", "윤태경", "이규민", "이금담", "이민규", "이상호", "이솔", "이승찬",
    "이유림", "이은수", "이준기", "이혁재", "임우진", "임재민", "임채영",
    "임태경", "임하준", "장율", "전승현", "전준형", "정시웅", "정연우", "정예림",
    "정의준", "조은서", "조인엽", "조하율", "조혜란", "최상균", "최연준",
    "최윤지", "하민정", "하승민", "한지윤", "홍승훈", "홍시은", "홍채이", "황혜영"
]

INVALID_VALUES = ['미기재', '', ' ', '-', 'nan', 'NaN', 'None', 'null', 'NULL']


def _query_to_df(query: str, params=None) -> pd.DataFrame:
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            cols = [desc[0] for desc in (cursor.description or [])]
        return pd.DataFrame(rows, columns=cols)
    finally:
        conn.close()


def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.str.strip()
    rename_dict = {}
    for c in df.columns:
        c_low = c.lower()
        if "student" in c_low or "이름" in c:
            rename_dict[c] = "student_name"
        elif c_low in ["year", "연도", "년도"]:
            rename_dict[c] = "year"
        elif c_low in ["month", "월"]:
            rename_dict[c] = "month"
        elif c_low in ["department", "계열"]:
            rename_dict[c] = "department"
        elif c_low in ["major", "학과"]:
            rename_dict[c] = "major"
        elif c_low in ["univ", "대학"]:
            rename_dict[c] = "univ"
        elif c_low in ["center", "분원"]:
            rename_dict[c] = "center"
    df = df.rename(columns=rename_dict)

    for col in ['department', 'major', 'univ', 'center']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace(INVALID_VALUES, np.nan)

    return df


def get_db_data(month: int, is_natural: bool = False):
    if is_natural:
        query = """
            SELECT year, student_name, total_score, grammar, vocabulary, logic, reading, math_total, univ, major, department 
            FROM peer_data 
            WHERE month = %s AND year < 2026 
              AND department LIKE '%%자연%%'
              AND univ != '' AND univ IS NOT NULL
        """
    else:
        query = """
            SELECT year, student_name, total_score, grammar, vocabulary, logic, reading, math_total, univ, major, department 
            FROM peer_data 
            WHERE month = %s AND year < 2026 
              AND (department LIKE '%%인문%%' OR (department NOT LIKE '%%자연%%' AND department != ''))
              AND univ != '' AND univ IS NOT NULL
        """
    df = _query_to_df(query, (month,))

    # 문자열 컬럼만 공백 채우기
    str_cols = ['student_name', 'univ', 'major', 'department']
    for c in str_cols:
        if c in df.columns:
            df[c] = df[c].fillna("")

    # 숫자 컬럼은 float 변환 (수학 점수 유실 방지)
    num_cols = ['total_score', 'grammar', 'vocabulary', 'logic', 'reading', 'math_total']
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')

    return df


def get_all_months_data(is_natural: bool = False):
    if is_natural:
        query = """
            SELECT student_name, month, total_score, math_total
            FROM peer_data
            WHERE year < 2026
              AND department LIKE '%자연%'
              AND univ != '' AND univ IS NOT NULL
        """
    else:
        query = """
            SELECT student_name, month, total_score, math_total
            FROM peer_data
            WHERE year < 2026
              AND (department LIKE '%인문%' OR (department NOT LIKE '%자연%' AND department != ''))
              AND univ != '' AND univ IS NOT NULL
        """
    df = _query_to_df(query)
    return df.fillna("")


def get_my_all_months_data(student_name: str):
    query = """
        SELECT month, total_score, math_total
        FROM peer_data
        WHERE year = 2026 AND student_name = %s
    """
    df = _query_to_df(query, (student_name,))
    return df.fillna("")


# =====================================================================
# 엑셀 사전 검증(Dry-run) 및 적재 API
# =====================================================================
@app.post("/api/upload/validate")
async def validate_excel(file: UploadFile = File(...)):
    contents = await file.read()
    filename = file.filename.lower()

    if filename.endswith(".csv"):
        try:
            df = pd.read_csv(io.BytesIO(contents), encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(io.BytesIO(contents), encoding="cp949")
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(io.BytesIO(contents))
    else:
        raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다. .xlsx 또는 .csv 파일을 업로드해 주세요.")

    df = normalize_df(df)
    total_rows = len(df)
    issues = {
        "duplicates": [],
        "missing_department": 0,
        "missing_major": 0,
        "auto_fixable_department": 0
    }

    if 'year' in df.columns and 'month' in df.columns and 'student_name' in df.columns:
        dup_mask = df.duplicated(subset=['year', 'month', 'student_name'], keep=False)
        if dup_mask.any():
            dup_df = df[dup_mask]
            for (yr, mo, name), group in dup_df.groupby(['year', 'month', 'student_name']):
                centers = group['center'].dropna().unique().tolist() if 'center' in group.columns else []
                depts = group['department'].dropna().unique().tolist() if 'department' in group.columns else []
                issues["duplicates"].append({
                    "year": int(yr),
                    "month": int(mo),
                    "name": str(name),
                    "count": len(group),
                    "centers": centers,
                    "departments": depts
                })

    if 'student_name' in df.columns and 'department' in df.columns:
        dept_missing_mask = df['department'].isna()
        issues["missing_department"] = int(dept_missing_mask.sum())

        valid_depts = df.dropna(subset=['department'])
        student_dept_map = valid_depts.groupby('student_name')['department'].agg(
            lambda x: x.mode().iloc[0] if not x.empty else np.nan
        ).to_dict()

        can_fix_count = df[dept_missing_mask & df['student_name'].isin(student_dept_map)].shape[0]
        issues["auto_fixable_department"] = int(can_fix_count)

    if 'major' in df.columns:
        issues["missing_major"] = int(df['major'].isna().sum())

    return {
        "filename": file.filename,
        "total_rows": total_rows,
        "duplicate_count": len(issues["duplicates"]),
        "issues": issues
    }


@app.post("/api/upload/commit")
async def commit_excel(
        file: UploadFile = File(...),
        resolve_duplicates_with_center: bool = Form(True),
        auto_fill_missing: bool = Form(True)
):
    contents = await file.read()
    filename = file.filename.lower()

    if filename.endswith(".csv"):
        try:
            df = pd.read_csv(io.BytesIO(contents), encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(io.BytesIO(contents), encoding="cp949")
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        df = pd.read_excel(io.BytesIO(contents))
    else:
        raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다.")

    df = normalize_df(df)

    if auto_fill_missing:
        for col in ['department', 'major', 'univ']:
            if col in df.columns and 'student_name' in df.columns:
                valid_records = df.dropna(subset=[col])
                if not valid_records.empty:
                    info_map = valid_records.groupby('student_name')[col].agg(
                        lambda x: x.mode().iloc[0] if not x.empty else np.nan
                    ).to_dict()
                    df[col] = df[col].fillna(df['student_name'].map(info_map))
        df = df.fillna("")

    if resolve_duplicates_with_center and 'center' in df.columns:
        dup_mask = df.duplicated(subset=['year', 'month', 'student_name'], keep=False)
        if dup_mask.any():
            def make_unique_name(row):
                if dup_mask[row.name] and row.get('center') and row['center'] != '미기재':
                    return f"{row['student_name']}_{row['center']}"
                return row['student_name']

            df['student_name'] = df.apply(make_unique_name, axis=1)

    rows_to_insert = []
    for _, row in df.iterrows():
        s_name = str(row.get('student_name', '')).strip()
        s_year = str(row.get('year', '')).strip()
        if not s_name or not s_year:
            continue

        math_val = None
        raw_m = row.get('math_total', None)
        if raw_m is not None and str(raw_m).strip() != "" and not pd.isna(raw_m):
            try:
                math_val = float(raw_m)
            except ValueError:
                math_val = None

        rows_to_insert.append((
            int(row['year']),
            int(row['month']),
            s_name,
            float(row.get('total_score', 0)) if row.get('total_score', '') != "" else 0.0,
            float(row.get('grammar', 0)) if row.get('grammar', '') != "" else 0.0,
            float(row.get('vocabulary', 0)) if row.get('vocabulary', '') != "" else 0.0,
            float(row.get('logic', 0)) if row.get('logic', '') != "" else 0.0,
            float(row.get('reading', 0)) if row.get('reading', '') != "" else 0.0,
            math_val,
            str(row.get('univ', '')).strip(),
            str(row.get('major', '')).strip(),
            str(row.get('department', '')).strip()
        ))

    if not rows_to_insert:
        return {"status": "error", "message": "업로드할 유효한 데이터가 없습니다."}

    sql = """
          INSERT INTO peer_data (year, month, student_name, total_score, grammar, vocabulary, logic, reading,
                                 math_total, univ, major, department)
          VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
          ON DUPLICATE KEY UPDATE
              total_score = CASE WHEN VALUES(total_score) > 0 THEN VALUES(total_score) ELSE total_score END,
              grammar = CASE WHEN VALUES(grammar) > 0 THEN VALUES(grammar) ELSE grammar END,
              vocabulary = CASE WHEN VALUES(vocabulary) > 0 THEN VALUES(vocabulary) ELSE vocabulary END,
              logic = CASE WHEN VALUES(logic) > 0 THEN VALUES(logic) ELSE logic END,
              reading = CASE WHEN VALUES(reading) > 0 THEN VALUES(reading) ELSE reading END,
              math_total = CASE WHEN VALUES(math_total) IS NOT NULL AND VALUES(math_total) > 0 THEN VALUES(math_total) ELSE math_total END,
              univ = CASE WHEN VALUES(univ) != '' THEN VALUES(univ) ELSE univ END,
              major = CASE WHEN VALUES(major) != '' THEN VALUES(major) ELSE major END,
              department = CASE WHEN VALUES(department) != '' THEN VALUES(department) ELSE department END
          """

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.executemany(sql, rows_to_insert)
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    global PAST_FULL_RECORDS_CACHE, PAST_ADMISSIONS_CACHE
    PAST_FULL_RECORDS_CACHE = None
    PAST_ADMISSIONS_CACHE = None
    DEPT_CACHE.clear()

    return {
        "status": "success",
        "message": f"총 {len(rows_to_insert)}건의 데이터가 정제되어 안전하게 DB에 적재되었습니다.",
        "count": len(rows_to_insert)
    }


@app.post("/upload-scores")
async def upload_scores(file: UploadFile = File(...)):
    return await commit_excel(file=file, resolve_duplicates_with_center=True, auto_fill_missing=True)


@app.get("/all-students-2026")
def get_all_students_2026():
    if ALLOWED_STUDENTS:
        return sorted(list(set(ALLOWED_STUDENTS)))

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = """
            SELECT DISTINCT student_name
            FROM peer_data
            WHERE year = 2026 AND student_name != '' AND student_name IS NOT NULL
            ORDER BY student_name ASC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        return [row[0] for row in rows]
    except Exception as e:
        print("학생 목록 조회 에러:", e)
        return []
    finally:
        conn.close()



# 🌟 재원생 계열 종합 판정 헬퍼 (peer_data, 기출고사 과목, 지원원서 모집요강 연동)
def check_student_is_natural(student_name: str, conn=None) -> bool:
    close_conn = False
    if conn is None:
        conn = get_db_connection()
        close_conn = True
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        # 1) peer_data 계열 및 수학점수
        cursor.execute("""
            SELECT department, math_total
            FROM peer_data
            WHERE year = 2026 AND student_name = %s
        """, (student_name,))
        p_rows = cursor.fetchall()
        has_explicit_humanities = False
        for r in p_rows:
            dept_val = str(r.get('department') or '')
            if '자연' in dept_val:
                return True
            if '인문' in dept_val:
                has_explicit_humanities = True
            m_val = r.get('math_total')
            if m_val is not None and str(m_val).strip() not in ['', 'None', 'nan', 'null', '-', '0']:
                try:
                    if float(m_val) > 0:
                        return True
                except ValueError:
                    pass

        # 2) 기출고사 응시 과목 및 점수 (수학 또는 영+수 응시 여부)
        cursor.execute("""
            SELECT subject_type, math_score
            FROM student_past_exam_scores
            WHERE student_name = %s
        """, (student_name,))
        ex_rows = cursor.fetchall()
        for r in ex_rows:
            st = str(r.get('subject_type') or '')
            if '수' in st or '영수' in st:
                return True
            m_sc = r.get('math_score')
            if m_sc is not None and str(m_sc).strip() not in ['', 'None', 'nan', 'null', '-', '0']:
                try:
                    if float(m_sc) > 0:
                        return True
                except ValueError:
                    pass

        # peer_data에 인문계열이 명시되어 있고 수학 성적/기출 응시 이력이 없다면,
        # 영어전형·교차지원 자연계 학과 지원만으로 자연계열로 오판하지 않는다.
        if has_explicit_humanities:
            return False

        # 3) 지원 원서 학과의 모집요강 계열 확인 (peer_data에 계열 정보가 없을 때 보조 판정)
        cursor.execute("""
            SELECT q.department
            FROM student_applications a
            INNER JOIN recruit_quota q ON a.year = q.year AND a.univ = q.univ AND a.major = q.major
            WHERE a.year = 2026 AND a.student_name = %s
        """, (student_name,))
        app_rows = cursor.fetchall()
        for r in app_rows:
            if '자연' in str(r.get('department') or ''):
                return True

        return False
    except Exception as e:
        print("check_student_is_natural 에러:", e)
        return False
    finally:
        if close_conn:
            conn.close()


# 2026 재원생 성적 조회 및 자연/인문 자동 판정 API

@app.get("/get-student-score")
def get_student_score(student_name: str, month: int):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 1. 자연계 이력 확인 (연중 수학 점수 존재 여부 또는 계열 확인)
        check_query = """
            SELECT math_total, department
            FROM peer_data
            WHERE year = 2026 AND student_name = %s
        """
        cursor.execute(check_query, (student_name,))
        all_records = cursor.fetchall()

        has_math_history = False
        is_dept_natural = False

        for r in all_records:
            m_val = r.get('math_total')
            if m_val is not None and str(m_val).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    if float(m_val) > 0:
                        has_math_history = True
                except ValueError:
                    pass
            dept = str(r.get('department') or '')
            if '자연' in dept:
                is_dept_natural = True

        # 2. 해당 월 성적 조회 (가장 최근 등록된 유효 행 조회)
        query = """
            SELECT grammar, vocabulary, logic, reading, total_score, math_total, department
            FROM peer_data
            WHERE year = 2026 AND student_name = %s AND month = %s
            ORDER BY (CASE WHEN total_score IS NOT NULL AND total_score > 0 THEN 1 ELSE 0 END) DESC
            LIMIT 1
        """
        cursor.execute(query, (student_name, month))
        result = cursor.fetchone()

        if result:
            curr_dept = str(result.get('department') or '')
            is_natural = has_math_history or is_dept_natural or ('자연' in curr_dept)
            if not is_natural:
                is_natural = check_student_is_natural(student_name, conn)

            # 수학 점수 정밀 파싱
            raw_math = result.get('math_total')
            if raw_math is not None and str(raw_math).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    result['math_total'] = float(raw_math)
                except ValueError:
                    result['math_total'] = '-'
            else:
                result['math_total'] = '-'

            # 영어 영역 점수 숫자화
            for k in ['grammar', 'vocabulary', 'logic', 'reading', 'total_score']:
                val = result.get(k)
                if val is not None and str(val).strip() not in ['', 'None', 'nan', 'null', '-']:
                    try:
                        result[k] = float(val)
                    except ValueError:
                        result[k] = '-'
                else:
                    result[k] = '-'

            return {
                "status": "success",
                "data": result,
                "is_natural": is_natural
            }
        else:
            is_natural = has_math_history or is_dept_natural
            if not is_natural:
                is_natural = check_student_is_natural(student_name, conn)
            return {
                "status": "empty",
                "message": f"{student_name} 학생은 {month}월 데이터가 없습니다.",
                "is_natural": is_natural
            }
    except Exception as e:
        print("get-student-score 에러:", e)
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


# 2026 재원생 1월~10월 월별 성적 및 요약 조회 API
@app.get("/api/student-monthly-scores")
def get_student_monthly_scores(student_name: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        query = """
            SELECT month, total_score, math_total, department
            FROM peer_data
            WHERE year = 2026 AND student_name = %s
            ORDER BY month ASC, (CASE WHEN total_score IS NOT NULL AND total_score > 0 THEN 1 ELSE 0 END) DESC
        """
        cursor.execute(query, (student_name,))
        rows = cursor.fetchall()

        month_map = {}
        has_math_history = False
        is_dept_natural = False

        for r in rows:
            m = r.get("month")
            if not m or m in month_map:
                continue

            dept = str(r.get("department") or "")
            if "자연" in dept:
                is_dept_natural = True

            raw_eng = r.get("total_score")
            eng_val = None
            if raw_eng is not None and str(raw_eng).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_eng)
                    if num > 0:
                        eng_val = num
                except ValueError:
                    pass

            raw_math = r.get("math_total")
            math_val = None
            if raw_math is not None and str(raw_math).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_math)
                    if num > 0:
                        math_val = num
                        has_math_history = True
                except ValueError:
                    pass

            month_map[int(m)] = {
                "eng": eng_val,
                "math": math_val
            }

        is_natural = has_math_history or is_dept_natural
        if not is_natural:
            is_natural = check_student_is_natural(student_name, conn)

        # 1월부터 10월까지 점수 리스트 구성
        monthly_scores = []
        eng_scores_list = []
        math_scores_list = []
        latest_month = None
        latest_eng = None
        latest_math = None

        for m in range(1, 12):
            data = month_map.get(m, {"eng": None, "math": None})
            eng = data["eng"]
            math = data["math"]

            if eng is not None:
                eng_scores_list.append(eng)
                latest_month = m
                latest_eng = eng
            if math is not None:
                math_scores_list.append(math)
                if eng is None:
                    latest_month = m
                latest_math = math

            monthly_scores.append({
                "month": m,
                "eng": eng,
                "math": math
            })

        avg_eng = round(sum(eng_scores_list) / len(eng_scores_list), 1) if eng_scores_list else None
        avg_math = round(sum(math_scores_list) / len(math_scores_list), 1) if math_scores_list else None
        max_eng = max(eng_scores_list) if eng_scores_list else None
        max_math = max(math_scores_list) if math_scores_list else None
        tested_months = [m["month"] for m in monthly_scores if m["eng"] is not None or m["math"] is not None]

        return {
            "status": "success",
            "student_name": student_name,
            "is_natural": is_natural,
            "monthly_scores": monthly_scores,
            "summary": {
                "avg_eng": avg_eng,
                "avg_math": avg_math,
                "max_eng": max_eng,
                "max_math": max_math,
                "latest_month": latest_month,
                "latest_eng": latest_eng,
                "latest_math": latest_math,
                "test_count": len(tested_months),
                "tested_months": tested_months
            }
        }
    except Exception as e:
        print("get_student_monthly_scores 에러:", e)
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()



# 과거 전체 합격생 세부 성적 캐시 (월별 1:1 다차원 매칭용)
PAST_FULL_RECORDS_CACHE = None

def get_cached_past_full_records():
    global PAST_FULL_RECORDS_CACHE
    if PAST_FULL_RECORDS_CACHE is not None:
        return PAST_FULL_RECORDS_CACHE

    conn = get_db_connection()
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT year, student_name, month, grammar, vocabulary, logic, reading, total_score, math_total, department, univ, major
            FROM peer_data
            WHERE year < 2026 
              AND univ != '' AND univ IS NOT NULL AND univ NOT IN ('학교모름', '미기재', '기타')
              AND major != '' AND major IS NOT NULL AND major NOT IN ('None', 'nan', '미기재')
            ORDER BY year DESC, student_name ASC, month ASC
        """)
        rows = cursor.fetchall()
        from collections import defaultdict
        students = defaultdict(lambda: {
            'year': None,
            'student_name': '',
            'univ': '',
            'major': '',
            'department': '',
            'is_natural': False,
            'months': {}
        })
        for r in rows:
            key = (r['year'], r['student_name'])
            s = students[key]
            s['year'] = r['year']
            s['student_name'] = r['student_name']
            s['univ'] = r['univ']
            s['major'] = r['major']
            s['department'] = r.get('department') or ''

            dept = str(r.get('department') or '')
            if '자연' in dept:
                s['is_natural'] = True
            m_val = r.get('math_total')
            if m_val is not None and str(m_val).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    if float(m_val) > 0:
                        s['is_natural'] = True
                except ValueError:
                    pass

            m = r.get('month')
            if m:
                month_data = {}
                for k in ['grammar', 'vocabulary', 'logic', 'reading', 'total_score', 'math_total']:
                    val = r.get(k)
                    if val is not None and str(val).strip() not in ['', 'None', 'nan', 'null', '-']:
                        try:
                            month_data[k] = float(val)
                        except ValueError:
                            month_data[k] = None
                    else:
                        month_data[k] = None
                s['months'][int(m)] = month_data

        PAST_FULL_RECORDS_CACHE = students
        return students
    finally:
        conn.close()


# KNN 및 실제 응시 월 기반 종합 합격 예측 API
@app.get("/predict")
def predict_university(
        month: int,
        grammar: float,
        vocabulary: float,
        logic: float,
        reading: float,
        student_name: str,
        math_total: float = 0.0,
        is_natural: bool = False,
        w_grammar: float = 1.0,
        w_vocabulary: float = 1.0,
        w_logic: float = 1.0,
        w_reading: float = 1.0,
        w_math: float = 2.0
):
    df_raw = get_db_data(month, is_natural=is_natural)
    if df_raw.empty:
        track_name = "자연계열" if is_natural else "인문계열"
        return {"status": "error", "message": f"{month}월의 {track_name} 합격생 데이터가 없습니다."}

    # 1. 2026 재원생인 경우, 실제 응시한 모든 월(month)의 세부 성적 조회
    is_existing_student = (student_name and student_name != "직접입력수험생")
    my_all_records = {}

    if is_existing_student:
        conn = get_db_connection()
        try:
            cursor = conn.cursor(pymysql.cursors.DictCursor)
            cursor.execute("""
                SELECT month, grammar, vocabulary, logic, reading, total_score, math_total, department
                FROM peer_data
                WHERE year = 2026 AND student_name = %s
                ORDER BY month ASC
            """, (student_name,))
            s_rows = cursor.fetchall()
            for r in s_rows:
                m = r.get('month')
                m_dict = {}
                has_any = False
                for k in ['grammar', 'vocabulary', 'logic', 'reading', 'total_score', 'math_total']:
                    val = r.get(k)
                    if val is not None and str(val).strip() not in ['', 'None', 'nan', 'null', '-']:
                        try:
                            m_dict[k] = float(val)
                            has_any = True
                        except ValueError:
                            m_dict[k] = None
                    else:
                        m_dict[k] = None
                if m and has_any:
                    my_all_records[int(m)] = m_dict
        finally:
            conn.close()

    target_tested_months = sorted(list(my_all_records.keys()))
    match_mode = "multi_month" if (is_existing_student and len(target_tested_months) >= 2) else "single_month"

    # 2. 매칭 실행: 다중 응시 월 매칭 vs 단일 월 KNN 매칭
    if match_mode == "multi_month":
        # 🌟 실제 응시한 모든 월 성적 기반 다차원 매칭
        past_students = get_cached_past_full_records()
        target_months_set = set(target_tested_months)
        matched_candidates = []

        for (p_year, p_name), p_info in past_students.items():
            # 계열 필터링 (자연계열이면 자연계열만, 인문계열이면 인문계열만)
            if p_info['is_natural'] != is_natural:
                continue

            p_months_dict = p_info['months']
            p_months_set = set(p_months_dict.keys())
            overlap_months = target_months_set.intersection(p_months_set)
            if not overlap_months:
                continue

            sum_diff = 0.0
            for m in overlap_months:
                t_m = my_all_records[m]
                p_m = p_months_dict[m]

                # 세부 영역별 가중치 적용 오차
                # 문법
                if t_m['grammar'] is not None and p_m['grammar'] is not None:
                    sum_diff += abs(t_m['grammar'] - p_m['grammar']) * w_grammar
                # 어휘
                if t_m['vocabulary'] is not None and p_m['vocabulary'] is not None:
                    sum_diff += abs(t_m['vocabulary'] - p_m['vocabulary']) * w_vocabulary
                # 논리
                if t_m['logic'] is not None and p_m['logic'] is not None:
                    sum_diff += abs(t_m['logic'] - p_m['logic']) * w_logic
                # 독해
                if t_m['reading'] is not None and p_m['reading'] is not None:
                    sum_diff += abs(t_m['reading'] - p_m['reading']) * w_reading
                # 총점 보정
                if t_m['total_score'] is not None and p_m['total_score'] is not None:
                    sum_diff += abs(t_m['total_score'] - p_m['total_score']) * 0.3

                # 수학 (자연계열)
                if is_natural:
                    if t_m['math_total'] is not None and p_m['math_total'] is not None:
                        sum_diff += abs(t_m['math_total'] - p_m['math_total']) * w_math
                    elif t_m['math_total'] is not None or p_m['math_total'] is not None:
                        sum_diff += 20.0 * w_math

            missing_months = len(target_months_set - overlap_months)
            cnt_diff = abs(len(p_months_set) - len(target_months_set))
            avg_overlap_diff = sum_diff / len(overlap_months)
            total_dist = avg_overlap_diff + (missing_months * 8.0) + (cnt_diff * 1.2)

            # 대표 기준 월(month) 점수 (없으면 가장 가까운 월 점수)
            rep_score = p_months_dict.get(month)
            if not rep_score:
                closest_m = min(p_months_dict.keys(), key=lambda x: abs(x - month))
                rep_score = p_months_dict[closest_m]

            matched_candidates.append({
                'year': p_year,
                'student_name': p_name,
                'univ': p_info['univ'],
                'major': p_info['major'],
                'department': p_info['department'],
                'grammar': rep_score.get('grammar') or 0.0,
                'vocabulary': rep_score.get('vocabulary') or 0.0,
                'logic': rep_score.get('logic') or 0.0,
                'reading': rep_score.get('reading') or 0.0,
                'total_score': rep_score.get('total_score') or 0.0,
                'math_total': rep_score.get('math_total'),
                'distance': round(total_dist, 2),
                'overlap_count': len(overlap_months)
            })

        matched_candidates.sort(key=lambda x: x['distance'])

        # 연도별 균등 쿼터 배분
        df_candidates = pd.DataFrame(matched_candidates)
        balanced_seniors_list = []
        if not df_candidates.empty:
            valid_years = [int(y) for y in df_candidates['year'].dropna().unique() if str(y).isdigit()]
            for y in sorted(valid_years, reverse=True):
                y_df = df_candidates[df_candidates['year'] == y].sort_values(by='distance')
                if not y_df.empty:
                    balanced_seniors_list.append(y_df.head(15))

        if balanced_seniors_list:
            matched_seniors = pd.concat(balanced_seniors_list).reset_index(drop=True)
        elif not df_candidates.empty:
            matched_seniors = df_candidates.head(50).reset_index(drop=True)
        else:
            matched_seniors = pd.DataFrame()

    else:
        # 단일 월 KNN 매칭 (기존 방식 개선)
        df_past = df_raw.copy()
        if is_natural:
            features = ['grammar', 'vocabulary', 'logic', 'reading', 'math_total']
            X_mat = df_past[features].fillna(0.0).values
            weights = np.array([w_grammar, w_vocabulary, w_logic, w_reading, w_math])
            X_past_weighted = X_mat * weights
            current_student_weighted = np.array([[grammar, vocabulary, logic, reading, math_total]]) * weights
        else:
            features = ['grammar', 'vocabulary', 'logic', 'reading']
            X_mat = df_past[features].fillna(0.0).values
            weights = np.array([w_grammar, w_vocabulary, w_logic, w_reading])
            X_past_weighted = X_mat * weights
            current_student_weighted = np.array([[grammar, vocabulary, logic, reading]]) * weights

        n_neighbors = min(500, len(df_past))
        knn = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
        knn.fit(X_past_weighted)
        distances, indices = knn.kneighbors(current_student_weighted)
        all_matched = df_past.iloc[indices[0]].copy()
        all_matched['distance'] = distances[0]
        all_matched = all_matched.drop_duplicates(subset=['student_name', 'total_score', 'year'])

        balanced_seniors_list = []
        valid_years = [int(y) for y in all_matched['year'].dropna().unique() if str(y).isdigit()]
        for y in sorted(valid_years):
            year_df = all_matched[all_matched['year'] == y].sort_values(by='distance')
            if not year_df.empty:
                balanced_seniors_list.append(year_df.head(12))

        if balanced_seniors_list:
            matched_seniors = pd.concat(balanced_seniors_list).reset_index(drop=True)
        else:
            matched_seniors = all_matched.head(50).reset_index(drop=True)

    if matched_seniors.empty:
        return {"status": "error", "message": "조건에 맞는 합격생 데이터를 찾을 수 없습니다."}

    matched_names = matched_seniors['student_name'].tolist()
    df_all_months = get_all_months_data(is_natural=is_natural)
    df_matched_timeline = df_all_months[df_all_months['student_name'].isin(matched_names)]

    # 3. 기준 월(month) 과목별 평균 (매칭된 학생들의 해당 월 실제 평균 우선 산출)
    month_match_df = df_matched_timeline[df_matched_timeline['month'] == month]
    base_df = df_raw  # 기본 백업

    month_averages = {
        "grammar": round(float(pd.to_numeric(base_df['grammar'], errors='coerce').mean()), 1),
        "vocabulary": round(float(pd.to_numeric(base_df['vocabulary'], errors='coerce').mean()), 1),
        "logic": round(float(pd.to_numeric(base_df['logic'], errors='coerce').mean()), 1),
        "reading": round(float(pd.to_numeric(base_df['reading'], errors='coerce').mean()), 1),
        "total": round(float(pd.to_numeric(base_df['total_score'], errors='coerce').mean()), 1)
    }
    if is_natural:
        math_series = pd.to_numeric(base_df['math_total'], errors='coerce').dropna()
        month_averages["math"] = round(float(math_series.mean()), 1) if not math_series.empty else 0.0

    # 4. 1월 ~ 11월 추이선 생성 (전체 평균 오염 버그 수정: 매칭된 그룹의 실제 응시 점수만 반영)
    timeline_stats = {}
    math_timeline_stats = {}
    last_valid_senior_score = None
    last_valid_senior_math = None

    for m in range(1, 12):
        m_df = df_matched_timeline[df_matched_timeline['month'] == m]

        # 영어 점수
        if not m_df.empty:
            m_valid_eng = pd.to_numeric(m_df['total_score'], errors='coerce').dropna()
            m_valid_eng = m_valid_eng[m_valid_eng > 0]
            if not m_valid_eng.empty:
                avg_score = round(float(m_valid_eng.mean()), 1)
                last_valid_senior_score = avg_score
            else:
                avg_score = last_valid_senior_score
        else:
            avg_score = last_valid_senior_score

        timeline_stats[f"{m}월"] = avg_score

        # 수학 점수 (자연계열)
        if is_natural:
            if not m_df.empty and 'math_total' in m_df.columns:
                m_valid_math = pd.to_numeric(m_df['math_total'], errors='coerce').dropna()
                m_valid_math = m_valid_math[m_valid_math > 0]
                if not m_valid_math.empty:
                    avg_math = round(float(m_valid_math.mean()), 1)
                    last_valid_senior_math = avg_math
                else:
                    avg_math = last_valid_senior_math
            else:
                avg_math = last_valid_senior_math

            math_timeline_stats[f"{m}월"] = avg_math

    # 2) 나의 1월 ~ 11월 추이선
    my_timeline_stats = {}
    my_math_timeline_stats = {}
    total_input_score = grammar + vocabulary + logic + reading

    if student_name == "직접입력수험생":
        for m in range(1, 12):
            my_timeline_stats[f"{m}월"] = round(float(total_input_score), 1) if m == month else None
            my_math_timeline_stats[f"{m}월"] = round(float(math_total), 1) if (m == month and is_natural) else None
    else:
        df_my = get_my_all_months_data(student_name)
        for m in range(1, 12):
            my_m_df = df_my[df_my['month'] == m]
            if not my_m_df.empty:
                raw_eng = my_m_df['total_score'].iloc[0]
                my_timeline_stats[f"{m}월"] = round(float(raw_eng), 1) if (
                        raw_eng is not None and str(raw_eng).strip() != '' and float(raw_eng) > 0) else None
                if is_natural and 'math_total' in my_m_df.columns:
                    raw_m = my_m_df['math_total'].iloc[0]
                    my_math_timeline_stats[f"{m}월"] = round(float(raw_m), 1) if (
                            raw_m is not None and str(raw_m).strip() != '' and float(raw_m) > 0) else None
            else:
                my_timeline_stats[f"{m}월"] = None
                my_math_timeline_stats[f"{m}월"] = None

    # 3) TOP 10 대학 및 학과별 분포 추출 (들여쓰기 교정 완료)
    top_univ_names = matched_seniors['univ'].value_counts().head(10).index.tolist()
    univ_details = []
    top10_student_keys = set()

    for univ in top_univ_names:
        univ_df = matched_seniors[matched_seniors['univ'] == univ]

        u_avg_total = float(pd.to_numeric(univ_df['total_score'], errors='coerce').mean())
        diff_total = round(total_input_score - u_avg_total, 1)

        diff_math = None
        if is_natural and 'math_total' in univ_df.columns:
            u_math_series = pd.to_numeric(univ_df['math_total'], errors='coerce').dropna()
            u_math_series = u_math_series[u_math_series > 0]
            if not u_math_series.empty:
                diff_math = round(math_total - float(u_math_series.mean()), 1)

        u_avg_g = float(pd.to_numeric(univ_df['grammar'], errors='coerce').mean())
        u_avg_v = float(pd.to_numeric(univ_df['vocabulary'], errors='coerce').mean())
        u_avg_l = float(pd.to_numeric(univ_df['logic'], errors='coerce').mean())
        u_avg_r = float(pd.to_numeric(univ_df['reading'], errors='coerce').mean())

        gaps = {
            "total": diff_total,
            "math": diff_math,
            "grammar": round(grammar - u_avg_g, 1),
            "vocabulary": round(vocabulary - u_avg_v, 1),
            "logic": round(logic - u_avg_l, 1),
            "reading": round(reading - u_avg_r, 1)
        }

        major_groups = univ_df.groupby('major')
        major_list = []

        for major_name, group in major_groups:
            score_details = []
            sorted_group = group.sort_values(by=['year', 'distance'], ascending=[True, True])

            for _, row in sorted_group.iterrows():
                short_year = f"{str(row['year'])[2:]}'"
                top10_student_keys.add(f"{row['year']}_{row['student_name']}")

                raw_m = row.get('math_total', None)
                if pd.isna(raw_m) or raw_m is None or str(raw_m).strip() in ['', 'None', 'nan', '-']:
                    m_score_val = None
                else:
                    try:
                        m_score_val = float(raw_m)
                    except ValueError:
                        m_score_val = None

                score_details.append({
                    "year": short_year,
                    "name": row['student_name'],
                    "grammar": float(row['grammar']),
                    "vocabulary": float(row['vocabulary']),
                    "logic": float(row['logic']),
                    "reading": float(row['reading']),
                    "math": m_score_val,
                    "total": float(row['total_score'])
                })

            major_list.append({
                "major": major_name,
                "count": int(len(group)),
                "scores": score_details
            })

        major_list = sorted(major_list, key=lambda x: x['count'], reverse=True)
        univ_details.append({
            "univ": univ,
            "total_count": int(len(univ_df)),
            "gaps": gaps,
            "majors": major_list
        })

    # 4) 취약/강점 파트 자동 진단 로직
    senior_avg_grammar = round(float(matched_seniors['grammar'].mean()), 1)
    senior_avg_vocab = round(float(matched_seniors['vocabulary'].mean()), 1)
    senior_avg_logic = round(float(matched_seniors['logic'].mean()), 1)
    senior_avg_reading = round(float(matched_seniors['reading'].mean()), 1)

    diagnostic_tags = []

    diff_g = round(grammar - senior_avg_grammar, 1)
    diff_v = round(vocabulary - senior_avg_vocab, 1)
    diff_l = round(logic - senior_avg_logic, 1)
    diff_r = round(reading - senior_avg_reading, 1)

    if diff_g <= -3.0:
        diagnostic_tags.append(
            {"type": "weak", "part_class": "grammar", "diff": diff_g, "text": f"문법 보완 시급 ({diff_g}점)"})
    elif diff_g >= 3.0:
        diagnostic_tags.append(
            {"type": "strong", "part_class": "grammar", "diff": diff_g, "text": f"문법 우수 (+{diff_g}점)"})

    if diff_v <= -2.5:
        diagnostic_tags.append({"type": "weak", "part_class": "vocab", "diff": diff_v, "text": f"어휘 보완 필요 ({diff_v}점)"})
    elif diff_v >= 2.5:
        diagnostic_tags.append({"type": "strong", "part_class": "vocab", "diff": diff_v, "text": f"어휘 강점 (+{diff_v}점)"})

    if diff_l <= -2.5:
        diagnostic_tags.append({"type": "weak", "part_class": "logic", "diff": diff_l, "text": f"논리 보완 필요 ({diff_l}점)"})
    elif diff_l >= 2.5:
        diagnostic_tags.append({"type": "strong", "part_class": "logic", "diff": diff_l, "text": f"논리 우수 (+{diff_l}점)"})

    if diff_r <= -4.0:
        diagnostic_tags.append(
            {"type": "weak", "part_class": "reading", "diff": diff_r, "text": f"독해 집중 보완 ({diff_r}점)"})
    elif diff_r >= 4.0:
        diagnostic_tags.append(
            {"type": "strong", "part_class": "reading", "diff": diff_r, "text": f"독해 견인 (+{diff_r}점)"})

    if is_natural:
        valid_math = pd.to_numeric(matched_seniors['math_total'], errors='coerce').dropna()
        valid_math = valid_math[valid_math > 0]
        if not valid_math.empty:
            senior_avg_math = round(float(valid_math.mean()), 1)
            diff_m = round(math_total - senior_avg_math, 1)
            if diff_m <= -8.0:
                diagnostic_tags.append(
                    {"type": "weak", "part_class": "math", "diff": diff_m, "text": f"수학 고득점 필요 ({diff_m}점)"})
            elif diff_m >= 8.0:
                diagnostic_tags.append(
                    {"type": "strong", "part_class": "math", "diff": diff_m, "text": f"수학 강세 (+{diff_m}점)"})

    if not diagnostic_tags:
        diagnostic_tags.append(
            {"type": "balanced", "part_class": "balanced", "diff": 0, "text": "영역별 균형 양호 (선배 평균 수렴)"})

    return {
        "status": "success",
        "is_natural": is_natural,
        "match_mode": match_mode,
        "tested_months": target_tested_months,
        "month_averages": month_averages,
        "timeline_stats": timeline_stats,
        "math_timeline_stats": math_timeline_stats,
        "my_timeline_stats": my_timeline_stats,
        "my_math_timeline_stats": my_math_timeline_stats,
        "univ_details": univ_details,
        "diagnostic_tags": diagnostic_tags
    }


# 원서 지원 전략, 모집요강 관련 API 추가

class ApplicationCreate(BaseModel):
    student_name: str
    univ: str
    major: str
    memo: Optional[str] = "적정"
    apply_type: Optional[str] = None


# 0. student_applications 테이블 자동 보장 함수 (1회 INFORMATION_SCHEMA 점검 후 누락분만 실행)
_SCHEMA_VERIFIED = False
_SCHEMA_LOCK = threading.Lock()


def ensure_application_tables():
    global _SCHEMA_VERIFIED
    if _SCHEMA_VERIFIED:
        return
    with _SCHEMA_LOCK:
        if _SCHEMA_VERIFIED:
            return
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT table_name, column_name
                FROM information_schema.columns
                WHERE table_schema = 'peer_data'
                  AND table_name IN (
                      'student_applications',
                      'univ_eligibility',
                      'student_notes',
                      'student_past_exam_scores',
                      'recruit_quota',
                      'student_not_applied'
                  );
            """)
            existing_cols = {}
            for tbl, col in (cursor.fetchall() or []):
                existing_cols.setdefault(str(tbl).lower(), set()).add(str(col).lower())

            if "student_applications" not in existing_cols:
                cursor.execute("""
                               CREATE TABLE IF NOT EXISTS student_applications
                               (
                                   id INT AUTO_INCREMENT PRIMARY KEY,
                                   year INT NOT NULL DEFAULT 2026,
                                   student_name VARCHAR(50) NOT NULL,
                                   univ VARCHAR(50) NOT NULL,
                                   major VARCHAR(50) NOT NULL,
                                   memo VARCHAR(50) DEFAULT '적정',
                                   stage1_result VARCHAR(20) DEFAULT '대기',
                                   final_result VARCHAR(20) DEFAULT '대기',
                                   waitlist_no INT DEFAULT NULL,
                                   is_enrolled TINYINT(1) DEFAULT 0,
                                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                                   UNIQUE KEY uq_student_univ (year, student_name, univ)
                               );
                               """)
            if "univ_eligibility" not in existing_cols:
                cursor.execute("""
                               CREATE TABLE IF NOT EXISTS univ_eligibility
                               (
                                   univ VARCHAR(50) PRIMARY KEY,
                                   eligibility_text TEXT,
                                   updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                               );
                               """)
            if "student_notes" not in existing_cols:
                cursor.execute("""
                               CREATE TABLE IF NOT EXISTS student_notes
                               (
                                   student_name VARCHAR(50) PRIMARY KEY,
                                   memo TEXT,
                                   pref_major_1 VARCHAR(100) DEFAULT '',
                                   pref_major_2 VARCHAR(100) DEFAULT '',
                                   dislike_major VARCHAR(100) DEFAULT '',
                                   toeic_score VARCHAR(50) DEFAULT '',
                                   gpa_score VARCHAR(50) DEFAULT '',
                                   apply_track VARCHAR(20) DEFAULT '',
                                   updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                               );
                               """)
            else:
                cols_to_add = [
                    ("pref_major_1", "VARCHAR(100) DEFAULT ''"),
                    ("pref_major_2", "VARCHAR(100) DEFAULT ''"),
                    ("dislike_major", "VARCHAR(100) DEFAULT ''"),
                    ("toeic_score", "VARCHAR(50) DEFAULT ''"),
                    ("gpa_score", "VARCHAR(50) DEFAULT ''"),
                    ("apply_track", "VARCHAR(20) DEFAULT ''"),
                ]
                sn_cols = existing_cols["student_notes"]
                for col_name, col_type in cols_to_add:
                    if col_name.lower() not in sn_cols:
                        try:
                            cursor.execute(f"ALTER TABLE student_notes ADD COLUMN {col_name} {col_type};")
                            conn.commit()
                        except Exception:
                            pass

            if "student_past_exam_scores" not in existing_cols:
                cursor.execute("""
                               CREATE TABLE IF NOT EXISTS student_past_exam_scores
                               (
                                   id INT AUTO_INCREMENT PRIMARY KEY,
                                   student_name VARCHAR(50) NOT NULL,
                                   univ VARCHAR(50) NOT NULL,
                                   exam_year INT NOT NULL,
                                   subject_type VARCHAR(20) DEFAULT '영어',
                                   my_score FLOAT NOT NULL,
                                   avg_score FLOAT NULL,
                                   score_gap FLOAT NULL,
                                   eng_score FLOAT NULL,
                                   math_score FLOAT NULL,
                                   percentile VARCHAR(30) DEFAULT '',
                                   is_unofficial BOOLEAN DEFAULT TRUE,
                                   memo VARCHAR(100) DEFAULT '',
                                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                   updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                                   UNIQUE KEY uq_student_univ_year_subj (student_name, univ, exam_year, subject_type)
                               );
                               """)
            else:
                past_cols = [
                    ("subject_type", "VARCHAR(20) DEFAULT '영어'"),
                    ("eng_score", "FLOAT NULL"),
                    ("math_score", "FLOAT NULL"),
                ]
                sp_cols = existing_cols["student_past_exam_scores"]
                for col_name, col_type in past_cols:
                    if col_name.lower() not in sp_cols:
                        try:
                            cursor.execute(f"ALTER TABLE student_past_exam_scores ADD COLUMN {col_name} {col_type};")
                            conn.commit()
                        except Exception:
                            pass

            if "recruit_quota" in existing_cols:
                quota_cols = [
                    ("track_group", "VARCHAR(50) DEFAULT NULL"),
                    ("sub_group", "VARCHAR(50) DEFAULT NULL"),
                    ("rural_group_quota", "INT DEFAULT 0"),
                    ("specialized_group_quota", "INT DEFAULT 0"),
                    ("worker_quota", "INT DEFAULT 0"),
                ]
                rq_cols = existing_cols["recruit_quota"]
                for col_name, col_type in quota_cols:
                    if col_name.lower() not in rq_cols:
                        try:
                            cursor.execute(f"ALTER TABLE recruit_quota ADD COLUMN {col_name} {col_type};")
                            conn.commit()
                        except Exception:
                            pass

            if "student_not_applied" not in existing_cols:
                cursor.execute("""
                               CREATE TABLE IF NOT EXISTS student_not_applied
                               (
                                   id INT AUTO_INCREMENT PRIMARY KEY,
                                   year INT NOT NULL DEFAULT 2026,
                                   student_name VARCHAR(50) NOT NULL,
                                   univ VARCHAR(50) NOT NULL,
                                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                   UNIQUE KEY uq_not_applied (year, student_name, univ)
                               );
                               """)

            conn.commit()
            _SCHEMA_VERIFIED = True
        finally:
            cursor.close()
            conn.close()


# 대학별 모집요강/합격자/대학목록 서버 메모리 캐시
DEPT_CACHE = {}
UNIV_LIST_CACHE = None
UNIV_STATUS_CACHE = None


def _invalidate_quota_caches():
    global UNIV_LIST_CACHE, UNIV_STATUS_CACHE
    DEPT_CACHE.clear()
    UNIV_LIST_CACHE = None
    UNIV_STATUS_CACHE = None


def _infer_effective_track(explicit_track: Optional[str], app_types: list, peer_dept: str = ""):
    raw_explicit = (explicit_track or "").strip() if explicit_track is not None else ""
    if raw_explicit in ("일반", "학사"):
        return raw_explicit, True

    clean_types = [str(t).strip() for t in (app_types or []) if t and str(t).strip()]
    gen_cnt = sum(1 for t in clean_types if t == "일반")
    bac_cnt = sum(1 for t in clean_types if t == "학사")

    if gen_cnt > 0 and bac_cnt == 0:
        return "일반", False
    if bac_cnt > 0 and gen_cnt == 0:
        return "학사", False

    dept_str = str(peer_dept or "").strip()
    if gen_cnt > 0 and bac_cnt > 0:
        if "일반" in dept_str and "학사" not in dept_str:
            return "일반", False
        if "학사" in dept_str:
            return "학사", False
        return ("학사" if bac_cnt >= gen_cnt else "일반"), False

    if "일반" in dept_str and "학사" not in dept_str:
        return "일반", False
    if "학사" in dept_str:
        return "학사", False

    return "학사", False


def _resolve_student_track(cursor, student_name: str, explicit_track: Optional[str] = None):
    raw_explicit = (explicit_track or "").strip() if explicit_track is not None else ""
    if raw_explicit in ("일반", "학사"):
        return raw_explicit, True

    cursor.execute("""
        SELECT COALESCE(apply_track, '')
        FROM student_notes
        WHERE student_name = %s
        LIMIT 1;
    """, (student_name,))
    note_row = cursor.fetchone()
    note_val = ""
    if note_row:
        note_val = (note_row[0] if isinstance(note_row, tuple) else note_row.get("apply_track") or "").strip()
        if note_val in ("일반", "학사"):
            return note_val, True

    cursor.execute("""
        SELECT COALESCE(apply_type, '')
        FROM student_applications
        WHERE year = 2026 AND student_name = %s;
    """, (student_name,))
    app_rows = cursor.fetchall() or []
    app_types = [
        (r[0] if isinstance(r, tuple) else r.get("apply_type") or "")
        for r in app_rows
    ]

    cursor.execute("""
        SELECT department
        FROM peer_data
        WHERE year = 2026 AND student_name = %s AND department IS NOT NULL AND department != ''
        ORDER BY month DESC
        LIMIT 1;
    """, (student_name,))
    peer_row = cursor.fetchone()
    dept_val = ""
    if peer_row:
        dept_val = (peer_row[0] if isinstance(peer_row, tuple) else peer_row.get("department") or "").strip()

    return _infer_effective_track(note_val, app_types, dept_val)


# 1. 모집요강 등록 대학 목록
@app.get("/api/quota/univ-list")
def get_quota_univ_list():
    global UNIV_LIST_CACHE
    if UNIV_LIST_CACHE is not None:
        return UNIV_LIST_CACHE

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT DISTINCT univ FROM recruit_quota WHERE year = 2026 ORDER BY univ ASC;")
        rows = cursor.fetchall()
        result = [r[0] if isinstance(r, tuple) else r["univ"] for r in rows]
        UNIV_LIST_CACHE = result
        return result
    finally:
        cursor.close()
        conn.close()


# 1-1. 최신 모집요강 발표/등록 현황 상세 API (새로 발표된 7개교 및 추후 등록 대학 자동 식별)
@app.get("/api/quota/univ-status")
def get_quota_univ_status():
    global UNIV_STATUS_CACHE
    if UNIV_STATUS_CACHE is not None:
        return UNIV_STATUS_CACHE

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # recruit_quota 기준 대학별 is_new_quota 여부 및 통계 집계
        cursor.execute("""
            SELECT 
                univ, 
                MAX(is_new_quota) AS is_new_quota, 
                COUNT(*) AS major_count,
                SUM(general_quota) AS total_gen,
                SUM(bachelor_quota) AS total_bac
            FROM recruit_quota 
            WHERE year = 2026 
            GROUP BY univ 
            ORDER BY univ ASC;
        """)
        rows = cursor.fetchall()

        # univ_eligibility 테이블에 등록된 대학 목록 (fallback 겸용)
        cursor.execute("SELECT DISTINCT univ FROM univ_eligibility;")
        elig_rows = cursor.fetchall()
        elig_univs = {r[0] if isinstance(r, tuple) else r["univ"] for r in elig_rows}
    finally:
        cursor.close()
        conn.close()

    result = []
    new_univ_names = []
    for r in rows:
        univ_name = r[0] if isinstance(r, tuple) else r["univ"]
        is_new_val = r[1] if isinstance(r, tuple) else r["is_new_quota"]
        is_new = bool(is_new_val == 1 or is_new_val is True or univ_name in elig_univs)

        major_cnt = int(r[2] if isinstance(r, tuple) else r["major_count"])
        tot_gen = int(r[3] or 0 if isinstance(r, tuple) else (r.get("total_gen") or 0))
        tot_bac = int(r[4] or 0 if isinstance(r, tuple) else (r.get("total_bac") or 0))

        if is_new:
            new_univ_names.append(univ_name)

        result.append({
            "univ": univ_name,
            "is_new_quota": is_new,
            "major_count": major_cnt,
            "total_gen": tot_gen,
            "total_bac": tot_bac,
            "has_eligibility": univ_name in elig_univs
        })

    payload = {
        "status": "success",
        "new_univ_list": new_univ_names,
        "new_univ_count": len(new_univ_names),
        "all_univ_status": result
    }
    UNIV_STATUS_CACHE = payload
    return payload


def extract_major_variants(s: str) -> set:
    """학과명에서 접두어 분리, 괄호 분리 등을 거친 가능한 전공명 후보군 집합 생성"""
    if not s:
        return set()
    s = str(s).strip()
    variants = {s}

    # 1. 앞쪽 학부명/대학명 접두어 분리:
    # 예: '첨단소재·전자융합공학부 신소재물리전공' -> '신소재물리전공', 'Fine Arts학부 서양화전공' -> '서양화전공'
    # 가운뎃점(·), 공백, 영문 등이 포함된 학부명도 처리할 수 있도록 non-greedy 패턴 사용 (단, 단독 형태인 '법학부' 등은 유지)
    prefix_match = re.match(r'^.+?(?:학부|대학)\s+(.+)$', s)
    if prefix_match:
        variants.add(prefix_match.group(1).strip())

    # 2. 괄호 분리:
    # 예: '전자정보공학부(IT융합전공)' -> '전자정보공학부', 'IT융합전공'
    # 단, '(통합)' 등 범용 구분 태그는 타 계열과 교차 오매칭되지 않도록 단독 후보에서 제외
    if '(' in s and ')' in s:
        in_paren = re.search(r'\(([^)]+)\)', s)
        out_paren = re.sub(r'\([^)]*\)', '', s).strip()
        if in_paren:
            inner = in_paren.group(1).strip()
            if inner and inner not in ('통합', '남', '여', '주', '야', '주간', '야간'):
                variants.add(inner)
        if out_paren:
            variants.add(out_paren)

    return variants


def normalize_major_core(s: str) -> str:
    """특수기호, 공백, 접미어(전공/학부/[과부]) 및 2음절 초과 단어 끝의 '학'/'공' 제거"""
    if not s:
        return ""
    # 1. 특수기호 및 공백 제거
    clean_s = re.sub(r'[*()\[\]·•ㆍ/,\-_~\s]', '', str(s))
    if not clean_s:
        return ""
    # 2. 전공, 공학부(→공학), 학부, 과, 부 제거 (화학과 -> 화학, 생명공학과 -> 생명공학, 건축공학부 -> 건축공학)
    c1 = re.sub(r'(전공|공학부|학부|[과부])$', lambda m: '공학' if m.group(1) == '공학부' else '', clean_s)
    # 3. 남은 단어에서 끝의 '학'이나 '공' 제거 (단, '...공학' 및 2글자 핵심어는 보존)
    c2 = c1
    if not c2.endswith('공학'):
        if len(c2) > 2 and c2.endswith('학'):
            c2 = c2[:-1]
        if len(c2) > 2 and c2.endswith('공'):
            c2 = c2[:-1]
    return c2 if c2 else clean_s


def clean_major_name(s: str) -> str:
    """호환성을 위한 정규화 함수"""
    if not s:
        return ""
    variants = extract_major_variants(s)
    for v in variants:
        core = normalize_major_core(v)
        if core:
            return core
    return normalize_major_core(s)


SKKU_RENAMED_MAJOR_GROUPS = (
    {"전자전기정보공학부", "전자전기공학부"},
    {"컴퓨터공학과", "소프트웨어학과"},
)


def is_major_matched(target_major: str, past_major: str, univ: str = "") -> bool:
    """recruit_quota 학과와 peer_data 과거 학과 간의 동일 전공 매칭 판정"""
    if not target_major or not past_major:
        return False

    t_str = str(target_major).strip()
    p_str = str(past_major).strip()

    # 성균관대학교 개편 학과명 동치 매칭 (타 대학 컴퓨터공학/소프트웨어 분리 학과 오매칭 방지 위해 성균관대 한정)
    if univ and "성균관" in univ:
        for grp in SKKU_RENAMED_MAJOR_GROUPS:
            if t_str in grp and p_str in grp:
                return True

    # 1. 원본 특수기호/공백만 제거한 단순 비교
    t_raw = re.sub(r'[*()\[\]·•ㆍ/,\-_~\s]', '', t_str)
    p_raw = re.sub(r'[*()\[\]·•ㆍ/,\-_~\s]', '', p_str)
    if t_raw and t_raw == p_raw:
        return True

    # 2. 접두어/괄호 변형 추출 후 핵심 코어 키워드 일치 비교
    t_variants = extract_major_variants(target_major)
    p_variants = extract_major_variants(past_major)

    t_cores = {normalize_major_core(v) for v in t_variants if normalize_major_core(v)}
    p_cores = {normalize_major_core(v) for v in p_variants if normalize_major_core(v)}

    if t_cores & p_cores:
        return True

    return False


def format_score_val(v):
    if v is None:
        return None
    try:
        f = float(v)
        if f > 0:
            return int(f) if f.is_integer() else f
        return None
    except (ValueError, TypeError):
        return None


def format_eng_val(v):
    if v is None:
        return "-"
    try:
        f = float(v)
        if f > 0:
            return int(f) if f.is_integer() else f
        return v
    except (ValueError, TypeError):
        return v


# 2. 대학별 모집요강 + 해당 학과 지원 원생 명단(최신 성적 매핑) + 과거 합격생 통합 조회
@app.get("/api/quota/departments")
def get_quota_departments(univ: str = "가천대학교"):
    # 캐시에 있으면 DB 조회 없이 즉시 반환
    if univ in DEPT_CACHE:
        return DEPT_CACHE[univ]

    conn = get_db_connection()
    cursor = conn.cursor()

    # 1) 해당 대학 최신 모집요강 연도 조회 및 학과/정원 조회
    cursor.execute("SELECT COALESCE(MAX(year), 2026) FROM recruit_quota WHERE univ = %s;", (univ,))
    max_year_row = cursor.fetchone()
    target_year = max_year_row[0] if (max_year_row and max_year_row[0]) else 2026

    cursor.execute("""
                   SELECT id, univ, department, major, general_quota, bachelor_quota, 
                          COALESCE(specialized_quota, 0) AS specialized_quota,
                          COALESCE(rural_quota, 0) AS rural_quota,
                          COALESCE(opportunity_quota, 0) AS opportunity_quota,
                          college,
                          COALESCE(bachelor_group_quota, 0) AS bachelor_group_quota,
                          COALESCE(general_group_quota, 0) AS general_group_quota,
                          COALESCE(track_group, '') AS track_group,
                          COALESCE(sub_group, '') AS sub_group,
                          COALESCE(rural_group_quota, 0) AS rural_group_quota,
                          COALESCE(specialized_group_quota, 0) AS specialized_group_quota,
                          COALESCE(worker_quota, 0) AS worker_quota
                   FROM recruit_quota
                   WHERE year = %s AND univ = %s
                   ORDER BY department DESC, id ASC;
                   """, (target_year, univ))
    depts = cursor.fetchall()

    # 2) 해당 대학에 원서를 넣은 2026 원생들 + 최신 성적 조인 조회
    cursor.execute("""
                   SELECT a.id          AS app_id,
                          a.student_name,
                          a.univ,
                          a.major,
                          a.memo,
                          p.department  AS student_dept,
                          COALESCE(p_eng.latest_eng, p.total_score)    AS eng_score,
                          COALESCE(p_math.latest_math, p.math_total)   AS math_score,
                          a.apply_type,
                          COALESCE(sn.apply_track, '') AS note_track
                   FROM student_applications a
                            LEFT JOIN student_notes sn ON a.student_name = sn.student_name
                            LEFT JOIN (
                        SELECT p1.student_name, p1.department, p1.total_score, p1.math_total
                        FROM peer_data p1
                                 INNER JOIN (SELECT student_name, MAX(month) AS max_month
                                             FROM peer_data
                                             WHERE year = 2026
                                             GROUP BY student_name) p2
                                            ON p1.student_name = p2.student_name AND p1.month = p2.max_month
                        WHERE p1.year = 2026) p ON a.student_name = p.student_name
                            LEFT JOIN (
                        SELECT pe.student_name, pe.total_score AS latest_eng
                        FROM peer_data pe
                                 INNER JOIN (SELECT student_name, MAX(month) AS max_e_month
                                             FROM peer_data
                                             WHERE year = 2026 AND total_score IS NOT NULL AND total_score > 0
                                             GROUP BY student_name) pe2
                                            ON pe.student_name = pe2.student_name AND pe.month = pe2.max_e_month
                        WHERE pe.year = 2026) p_eng ON a.student_name = p_eng.student_name
                            LEFT JOIN (
                        SELECT pm.student_name, pm.math_total AS latest_math
                        FROM peer_data pm
                                 INNER JOIN (SELECT student_name, MAX(month) AS max_m_month
                                             FROM peer_data
                                             WHERE year = 2026 AND math_total IS NOT NULL AND math_total > 0
                                             GROUP BY student_name) pm2
                                            ON pm.student_name = pm2.student_name AND pm.month = pm2.max_m_month
                        WHERE pm.year = 2026) p_math ON a.student_name = p_math.student_name
                   WHERE a.year = 2026
                     AND a.univ = %s;
                   """, (univ,))
    apps = cursor.fetchall()

    # 3) 과거 합격생 조회 (target_year 이전)
    cursor.execute("""
                   SELECT p1.year,
                          p1.student_name,
                          p1.univ,
                          p1.major,
                          p1.department,
                          p1.total_score AS eng_score,
                          COALESCE(p1.math_total, p_math.latest_math)  AS math_score
                   FROM peer_data p1
                            INNER JOIN (SELECT year, student_name, MAX(month) AS max_month
                                        FROM peer_data
                                        WHERE year < %s
                                          AND univ = %s
                                          AND major IS NOT NULL AND major != '' AND major != '-' AND major != '미기재'
                                        GROUP BY year, student_name) p2
                                       ON p1.year = p2.year AND p1.student_name = p2.student_name AND p1.month = p2.max_month
                            LEFT JOIN (
                                 SELECT pm.year, pm.student_name, pm.math_total AS latest_math
                                 FROM peer_data pm
                                          INNER JOIN (SELECT year, student_name, MAX(month) AS max_m_month
                                                      FROM peer_data
                                                      WHERE year < %s AND math_total IS NOT NULL AND math_total > 0
                                                      GROUP BY year, student_name) pm2
                                                      ON pm.year = pm2.year AND pm.student_name = pm2.student_name AND pm.month = pm2.max_m_month
                                 WHERE pm.year < %s) p_math
                                 ON p1.year = p_math.year AND p1.student_name = p_math.student_name
                   WHERE p1.year < %s
                     AND p1.univ = %s
                     AND p1.major IS NOT NULL AND p1.major != '' AND p1.major != '-' AND p1.major != '미기재'
                   ORDER BY p1.year DESC, p1.total_score DESC;
                   """, (target_year, univ, target_year, target_year, target_year, univ))
    past_rows = cursor.fetchall()

    cursor.close()
    conn.close()

    # 4) 학과별 지원자 리스트 및 과거 합격생 매칭 그룹핑
    result = []
    matched_past_indices = set()

    for d in depts:
        d_id = d[0] if isinstance(d, tuple) else d["id"]
        d_univ = d[1] if isinstance(d, tuple) else d["univ"]
        d_dept = d[2] if isinstance(d, tuple) else d["department"]
        d_major = d[3] if isinstance(d, tuple) else d["major"]
        d_gen = d[4] if isinstance(d, tuple) else d["general_quota"]
        d_bac = d[5] if isinstance(d, tuple) else d["bachelor_quota"]
        d_spe = d[6] if (isinstance(d, tuple) and len(d) > 6) else (d.get("specialized_quota") or 0)
        d_rural = d[7] if (isinstance(d, tuple) and len(d) > 7) else (d.get("rural_quota") or 0)
        d_opp = d[8] if (isinstance(d, tuple) and len(d) > 8) else (d.get("opportunity_quota") or 0)
        d_college = d[9] if (isinstance(d, tuple) and len(d) > 9) else (d.get("college") if isinstance(d, dict) else None)
        d_group_bac = (d[10] if (isinstance(d, tuple) and len(d) > 10) else (d.get("bachelor_group_quota") if isinstance(d, dict) else 0)) or 0
        d_group_gen = (d[11] if (isinstance(d, tuple) and len(d) > 11) else (d.get("general_group_quota") if isinstance(d, dict) else 0)) or 0
        d_track_group = ((d[12] if (isinstance(d, tuple) and len(d) > 12) else (d.get("track_group") if isinstance(d, dict) else "")) or "").strip()
        d_sub_group = ((d[13] if (isinstance(d, tuple) and len(d) > 13) else (d.get("sub_group") if isinstance(d, dict) else "")) or "").strip()
        d_group_rural = (d[14] if (isinstance(d, tuple) and len(d) > 14) else (d.get("rural_group_quota") if isinstance(d, dict) else 0)) or 0
        d_group_spe = (d[15] if (isinstance(d, tuple) and len(d) > 15) else (d.get("specialized_group_quota") if isinstance(d, dict) else 0)) or 0
        d_worker = (d[16] if (isinstance(d, tuple) and len(d) > 16) else (d.get("worker_quota") if isinstance(d, dict) else 0)) or 0

        dept_apps = []
        sub_group_apps = []
        for app in apps:
            app_major = app[3] if isinstance(app, tuple) else app["major"]
            if app_major == d_major or (d_sub_group and app_major == d_sub_group):
                s_name = app[1] if isinstance(app, tuple) else app["student_name"]
                s_memo = app[4] if isinstance(app, tuple) else app["memo"]
                s_dept = (app[5] if isinstance(app, tuple) else app["student_dept"]) or ""
                eng = app[6] if isinstance(app, tuple) else app["eng_score"]
                math = app[7] if isinstance(app, tuple) else app["math_score"]

                custom_type = app[8] if isinstance(app, tuple) else app.get("apply_type")
                note_track = ((app[9] if isinstance(app, tuple) and len(app) > 9 else app.get("note_track")) or "").strip()
                if custom_type and str(custom_type).strip():
                    apply_type = str(custom_type).strip()
                elif note_track in ("일반", "학사"):
                    apply_type = note_track
                else:
                    apply_type = "일반" if ("일반" in s_dept and "학사" not in s_dept) else "학사"

                app_item = {
                    "app_id": app[0] if isinstance(app, tuple) else app["app_id"],
                    "student_name": s_name,
                    "type": apply_type,
                    "dept_full": s_dept,
                    "eng": format_eng_val(eng),
                    "math": format_score_val(math),
                    "memo": s_memo
                }
                if app_major == d_major:
                    dept_apps.append(app_item)
                else:
                    app_item["is_sub_group"] = True
                    app_item["sub_group"] = d_sub_group
                    sub_group_apps.append(app_item)

        target_clean = clean_major_name(d_major)
        dept_past = []
        seen_past = set()
        for idx_p, p in enumerate(past_rows):
            p_year = p[0] if isinstance(p, tuple) else p["year"]
            p_name = p[1] if isinstance(p, tuple) else p["student_name"]
            p_univ = p[2] if isinstance(p, tuple) else p["univ"]
            p_major = p[3] if isinstance(p, tuple) else p["major"]
            p_dept = (p[4] if isinstance(p, tuple) else p["department"]) or ""
            p_eng = p[5] if isinstance(p, tuple) else p["eng_score"]
            p_math = p[6] if isinstance(p, tuple) else p["math_score"]

            direct_match = is_major_matched(d_major, p_major, univ=d_univ)
            sub_match = bool(d_sub_group and not direct_match and is_major_matched(d_sub_group, p_major, univ=d_univ))
            if direct_match or sub_match:
                matched_past_indices.add(idx_p)
                key = (p_year, p_name)
                if key not in seen_past:
                    seen_past.add(key)
                    apply_type = "학사" if "학사" in p_dept else "일반"
                    past_entry = {
                        "year": int(p_year),
                        "student_name": p_name,
                        "type": apply_type,
                        "dept_full": p_dept,
                        "eng": format_eng_val(p_eng),
                        "math": format_score_val(p_math),
                        "major": p_major
                    }
                    if sub_match:
                        past_entry["is_sub_group"] = True
                    dept_past.append(past_entry)

        is_closed = bool(
            (d_gen is None or d_gen == 0) and
            (d_bac is None or d_bac == 0) and
            (d_spe is None or d_spe == 0) and
            (d_rural is None or d_rural == 0) and
            (d_opp is None or d_opp == 0) and
            (d_group_bac is None or d_group_bac == 0) and
            (d_group_gen is None or d_group_gen == 0) and
            (d_group_rural is None or d_group_rural == 0) and
            (d_group_spe is None or d_group_spe == 0)
        )

        # 단과대/계열 전체 단위로 지원한 원생 매칭 (예: 항공대 공과대학 지원생)
        col_apps = []
        if d_college:
            for app in apps:
                app_major = app[3] if isinstance(app, tuple) else app["major"]
                if app_major == d_college:
                    s_name = app[1] if isinstance(app, tuple) else app["student_name"]
                    s_memo = app[4] if isinstance(app, tuple) else app["memo"]
                    s_dept = (app[5] if isinstance(app, tuple) else app["student_dept"]) or ""
                    eng = app[6] if isinstance(app, tuple) else app["eng_score"]
                    math = app[7] if isinstance(app, tuple) else app["math_score"]
                    custom_type = app[8] if isinstance(app, tuple) else app.get("apply_type")
                    note_track = ((app[9] if isinstance(app, tuple) and len(app) > 9 else app.get("note_track")) or "").strip()
                    if custom_type and str(custom_type).strip():
                        apply_type = str(custom_type).strip()
                    elif note_track in ("일반", "학사"):
                        apply_type = note_track
                    else:
                        apply_type = "일반" if ("일반" in s_dept and "학사" not in s_dept) else "학사"
                    col_apps.append({
                        "app_id": app[0] if isinstance(app, tuple) else app["app_id"],
                        "student_name": s_name,
                        "type": apply_type,
                        "dept_full": s_dept,
                        "eng": format_eng_val(eng),
                        "math": format_score_val(math),
                        "memo": s_memo
                    })

        # 단과대/계열 전체 단위로 합격한 과거 합격생 매칭 (예: 항공대 공과대학/AI융합대학 합격생)
        col_past = []
        if d_college:
            seen_col_past = set()
            for idx_p, p in enumerate(past_rows):
                p_year = p[0] if isinstance(p, tuple) else p["year"]
                p_name = p[1] if isinstance(p, tuple) else p["student_name"]
                p_major = p[3] if isinstance(p, tuple) else p["major"]
                p_dept = (p[4] if isinstance(p, tuple) else p["department"]) or ""
                p_eng = p[5] if isinstance(p, tuple) else p["eng_score"]
                p_math = p[6] if isinstance(p, tuple) else p["math_score"]

                if is_major_matched(d_college, p_major, univ=d_univ):
                    matched_past_indices.add(idx_p)
                    key = (p_year, p_name)
                    if key not in seen_col_past:
                        seen_col_past.add(key)
                        apply_type = "학사" if "학사" in p_dept else "일반"
                        col_past.append({
                            "year": int(p_year),
                            "student_name": p_name,
                            "type": apply_type,
                            "dept_full": p_dept,
                            "eng": format_eng_val(p_eng),
                            "math": format_score_val(p_math),
                            "major": p_major,
                            "is_college_group": True
                        })

        # 세부전공 자체 과거 합격생이 없고 단과대 단위 합격생이 존재하는 경우 -> 세부전공에도 매핑
        # (단, 한국항공대학교는 단과대학 헤더에만 단독 노출되도록 세부학과 매핑에서 제외)
        if len(dept_past) == 0 and len(col_past) > 0 and '항공' not in d_univ:
            dept_past = col_past

        # 세부전공으로 분리 개편된 이전 단과대 더미 행(정원 0)은 중복 방지를 위해 제외
        if is_closed and d_major in ('공과대학', 'AI융합대학', '항공·경영대학'):
            continue

        result.append({
            "id": d_id,
            "univ": d_univ,
            "dept": d_dept,
            "major": d_major,
            "gen": d_gen,
            "bac": d_bac,
            "spe": d_spe,
            "rural": d_rural,
            "opp": d_opp,
            "worker": d_worker,
            "college": d_college,
            "track_group": d_track_group or None,
            "sub_group": d_sub_group or None,
            "bachelor_group_quota": d_group_bac,
            "is_bachelor_group": bool(d_group_bac > 0 and (d_bac is None or d_bac == 0)),
            "general_group_quota": d_group_gen,
            "is_general_group": bool(d_group_gen > 0 and (d_gen is None or d_gen == 0)),
            "rural_group_quota": d_group_rural,
            "specialized_group_quota": d_group_spe,
            "applicants": dept_apps,
            "sub_group_applicants": sub_group_apps,
            "college_applicants": col_apps,
            "college_past_admissions": col_past,
            "past_admissions": dept_past,
            "is_closed": is_closed
        })

    # 5) 현행 모집요강(recruit_quota)에 매칭되지 않은 과거 학과(미모집/개편 학과) 추출
    unmatched_by_major = {}
    for idx_p, p in enumerate(past_rows):
        if idx_p in matched_past_indices:
            continue
        p_year = p[0] if isinstance(p, tuple) else p["year"]
        p_name = p[1] if isinstance(p, tuple) else p["student_name"]
        p_univ = p[2] if isinstance(p, tuple) else p["univ"]
        p_major = p[3] if isinstance(p, tuple) else p["major"]
        p_dept = (p[4] if isinstance(p, tuple) else p["department"]) or ""
        p_eng = p[5] if isinstance(p, tuple) else p["eng_score"]
        p_math = p[6] if isinstance(p, tuple) else p["math_score"]

        if not p_major:
            continue

        if p_major not in unmatched_by_major:
            unmatched_by_major[p_major] = {
                "univ": p_univ or univ,
                "students": [],
                "seen": set()
            }

        key = (p_year, p_name)
        if key not in unmatched_by_major[p_major]["seen"]:
            unmatched_by_major[p_major]["seen"].add(key)
            apply_type = "학사" if "학사" in p_dept else "일반"
            unmatched_by_major[p_major]["students"].append({
                "year": int(p_year),
                "student_name": p_name,
                "type": apply_type,
                "dept_full": p_dept,
                "eng": format_eng_val(p_eng),
                "math": format_score_val(p_math),
                "major": p_major
            })

    for p_major, info in sorted(unmatched_by_major.items(), key=lambda x: x[0]):
        is_nat = any("자연" in s["dept_full"] for s in info["students"])
        is_hum = any("인문" in s["dept_full"] for s in info["students"])
        if is_nat and not is_hum:
            dept_cat = "자연"
        elif is_hum and not is_nat:
            dept_cat = "인문"
        else:
            dept_cat = "자연" if any(w in p_major for w in ["공학", "건축", "소프트", "컴퓨터", "생명", "수학", "물리", "화학", "의예", "간호", "전자", "정보", "기계"]) else "인문"

        def _sort_score(val):
            try:
                return float(val)
            except (ValueError, TypeError):
                return 0.0

        info["students"].sort(key=lambda s: (s["year"], _sort_score(s["eng"])), reverse=True)

        result.append({
            "id": f"closed-{univ}-{p_major}",
            "univ": univ,
            "dept": dept_cat,
            "major": p_major,
            "gen": 0,
            "bac": 0,
            "applicants": [],
            "past_admissions": info["students"],
            "is_closed": True
        })

    DEPT_CACHE[univ] = result
    return result


# 2-0. [신규] 전체 대학 대상 학과 키워드 통합 검색 API (예: '기계' 검색 시 전체 대학의 기계공학 등 조회)
@app.get("/api/quota/search-majors")
def search_global_majors(keyword: str = "", dept: str = "ALL"):
    """전체 대학의 2026 선발 학과 대상 학과명 부분 일치 검색"""
    kw = (keyword or "").strip()
    if not kw:
        return []

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    query = """
        SELECT 
            id, univ, department AS dept, major, 
            COALESCE(general_quota, 0) AS gen, 
            COALESCE(bachelor_quota, 0) AS bac,
            COALESCE(specialized_quota, 0) AS spe,
            COALESCE(rural_quota, 0) AS rural,
            COALESCE(opportunity_quota, 0) AS opp,
            COALESCE(worker_quota, 0) AS worker,
            college,
            COALESCE(track_group, '') AS track_group,
            COALESCE(sub_group, '') AS sub_group,
            COALESCE(bachelor_group_quota, 0) AS bachelor_group_quota,
            COALESCE(general_group_quota, 0) AS general_group_quota,
            COALESCE(rural_group_quota, 0) AS rural_group_quota,
            COALESCE(specialized_group_quota, 0) AS specialized_group_quota
        FROM recruit_quota
        WHERE year = 2026 AND major LIKE %s
    """
    params = [f"%{kw}%"]

    if dept and dept != "ALL":
        query += " AND department = %s"
        params.append(dept)

    query += " ORDER BY univ ASC, major ASC LIMIT 200"

    cursor.execute(query, tuple(params))
    rows = cursor.fetchall()

    # 경기대학교 학부 단위 학사 전형(일반=학과, 학사=학부) 통합 검색 포함
    kyonggi_col_query = """
        SELECT college, department AS dept, MAX(COALESCE(bachelor_group_quota, 0)) AS bg
        FROM recruit_quota
        WHERE year = 2026
          AND univ = '경기대학교'
          AND college IS NOT NULL
          AND college != ''
          AND college != '학과별 개별선발'
          AND college LIKE %s
          AND COALESCE(bachelor_group_quota, 0) > 0
          AND COALESCE(bachelor_quota, 0) = 0
          AND COALESCE(general_group_quota, 0) = 0
    """
    kyonggi_col_params = [f"%{kw}%"]
    if dept and dept != "ALL":
        kyonggi_col_query += " AND department = %s"
        kyonggi_col_params.append(dept)
    kyonggi_col_query += " GROUP BY college, department ORDER BY college ASC"
    cursor.execute(kyonggi_col_query, tuple(kyonggi_col_params))
    kyonggi_col_rows = cursor.fetchall()

    # 한국항공대학교 단과대 통합모집 세부전공 키워드 매칭 (예: '기계', '컴퓨터', '경영' 검색 시 해당 단과대 통합 모집단위 포함)
    kau_submajor_map = {
        "공과대학": ["우주공학전공", "항공공학전공", "기계공학전공", "항공MRO전공", "우주항공 신소재전공", "반도체 신소재전공"],
        "AI융합대학": ["인공지능전공", "컴퓨터공학전공", "반도체시스템전공", "전자 및 항공전자전공", "AI융합 ICT전공"],
        "항공·경영대학": ["항공교통전공", "물류전공", "경영전공", "항공경영전공"],
    }
    kw_lower = kw.lower()
    matched_kau_colleges = [
        col_name
        for col_name, sub_list in kau_submajor_map.items()
        if any(kw_lower in sm.lower() for sm in sub_list)
    ]
    existing_ids = {r["id"] for r in rows}
    if matched_kau_colleges:
        placeholders = ", ".join(["%s"] * len(matched_kau_colleges))
        kau_query = f"""
            SELECT 
                id, univ, department AS dept, major, 
                COALESCE(general_quota, 0) AS gen, 
                COALESCE(bachelor_quota, 0) AS bac,
                COALESCE(specialized_quota, 0) AS spe,
                COALESCE(rural_quota, 0) AS rural,
                COALESCE(opportunity_quota, 0) AS opp,
                COALESCE(worker_quota, 0) AS worker,
                college,
                COALESCE(track_group, '') AS track_group,
                COALESCE(sub_group, '') AS sub_group,
                COALESCE(bachelor_group_quota, 0) AS bachelor_group_quota,
                COALESCE(general_group_quota, 0) AS general_group_quota,
                COALESCE(rural_group_quota, 0) AS rural_group_quota,
                COALESCE(specialized_group_quota, 0) AS specialized_group_quota
            FROM recruit_quota
            WHERE year = 2026 AND univ = '한국항공대학교' AND major IN ({placeholders})
        """
        kau_params = list(matched_kau_colleges)
        if dept and dept != "ALL":
            kau_query += " AND department = %s"
            kau_params.append(dept)
        cursor.execute(kau_query, tuple(kau_params))
        for kr in cursor.fetchall():
            if kr["id"] not in existing_ids:
                rows.append(kr)
                existing_ids.add(kr["id"])

    # 과거 합격생 수 집계
    cursor.execute("""
        SELECT univ, major, COUNT(DISTINCT student_name, year) AS pass_cnt
        FROM peer_data
        WHERE year IN (2024, 2025) AND (major LIKE %s OR univ = '한국항공대학교')
        GROUP BY univ, major
    """, (f"%{kw}%",))
    past_rows = cursor.fetchall()
    cursor.close()
    conn.close()

    # 과거 합격생 매칭 맵
    past_map = {}
    for pr in past_rows:
        key = (pr["univ"], pr["major"])
        past_map[key] = pr["pass_cnt"]

    result = []
    seen_kyonggi_cols = set()
    for kc in kyonggi_col_rows:
        col_name = (kc.get("college") or "").strip()
        bg = int(kc.get("bg") or 0)
        if not col_name or col_name in seen_kyonggi_cols or bg <= 0:
            continue
        seen_kyonggi_cols.add(col_name)
        result.append({
            "id": f"college-경기대학교-{col_name}",
            "univ": "경기대학교",
            "dept": kc.get("dept") or "인문",
            "major": col_name,
            "gen": 0,
            "bac": bg,
            "spe": 0,
            "rural": 0,
            "opp": 0,
            "worker": 0,
            "college": col_name,
            "track_group": None,
            "sub_group": None,
            "bachelor_group_quota": 0,
            "is_bachelor_group": False,
            "general_group_quota": 0,
            "is_general_group": False,
            "rural_group_quota": 0,
            "specialized_group_quota": 0,
            "past_count": 0,
            "is_closed": False
        })

    for r in rows:
        gen_val = r.get("gen") or 0
        bac_val = r.get("bac") or 0
        spe_val = r.get("spe") or 0
        rural_val = r.get("rural") or 0
        opp_val = r.get("opp") or 0
        worker_val = r.get("worker") or 0
        col_val = r.get("college")
        tg_val = (r.get("track_group") or "").strip() or None
        sg_val = (r.get("sub_group") or "").strip() or None
        bg_val = r.get("bachelor_group_quota") or 0
        gg_val = r.get("general_group_quota") or 0
        rg_val = r.get("rural_group_quota") or 0
        sgq_val = r.get("specialized_group_quota") or 0
        if "경기" in (r.get("univ") or "") and col_val and col_val != "학과별 개별선발" and bac_val == 0 and gg_val == 0:
            bg_val = 0
        p_cnt = past_map.get((r["univ"], r["major"]), 0)
        result.append({
            "id": r["id"],
            "univ": r["univ"],
            "dept": r.get("dept") or "기타",
            "major": r["major"],
            "gen": gen_val,
            "bac": bac_val,
            "spe": spe_val,
            "rural": rural_val,
            "opp": opp_val,
            "worker": worker_val,
            "college": col_val,
            "track_group": tg_val,
            "sub_group": sg_val,
            "bachelor_group_quota": bg_val,
            "is_bachelor_group": bool(bg_val > 0 and bac_val == 0),
            "general_group_quota": gg_val,
            "is_general_group": bool(gg_val > 0 and gen_val == 0),
            "rural_group_quota": rg_val,
            "specialized_group_quota": sgq_val,
            "past_count": p_cnt,
            "is_closed": bool(gen_val == 0 and bac_val == 0 and spe_val == 0 and rural_val == 0 and opp_val == 0 and bg_val == 0 and gg_val == 0 and rg_val == 0 and sgq_val == 0)
        })

    return result
@app.get("/api/quota/unmatched-diagnosis")
def get_unmatched_diagnosis(univ: str = "이화여자대학교"):
    """특정 대학의 recruit_quota 학과와 매칭되지 않는 peer_data 과거 합격생 목록 진단"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1) 해당 대학 최신 recruit_quota 학과 목록
    cursor.execute("""
        SELECT major 
        FROM recruit_quota 
        WHERE univ = %s AND year = (SELECT COALESCE(MAX(year), 2026) FROM recruit_quota WHERE univ = %s);
    """, (univ, univ))
    quota_majors = [r[0] if isinstance(r, tuple) else r["major"] for r in cursor.fetchall()]

    # 2) 해당 대학 과거 합격생 (peer_data)
    cursor.execute("""
        SELECT year, student_name, department, major, total_score, math_total
        FROM peer_data
        WHERE univ = %s 
          AND year < 2026
          AND major IS NOT NULL AND major != '' AND major != '-' AND major != '미기재'
        ORDER BY year DESC, student_name ASC;
    """, (univ,))
    past_rows = cursor.fetchall()
    cursor.close()
    conn.close()

    unmatched_students = []
    matched_count = 0

    for p in past_rows:
        p_yr = p[0] if isinstance(p, tuple) else p["year"]
        p_name = p[1] if isinstance(p, tuple) else p["student_name"]
        p_dept = p[2] if isinstance(p, tuple) else p["department"]
        p_major = p[3] if isinstance(p, tuple) else p["major"]

        matched = any(is_major_matched(qm, p_major, univ=univ) for qm in quota_majors)
        if matched:
            matched_count += 1
        else:
            unmatched_students.append({
                "year": p_yr,
                "student_name": p_name,
                "department": p_dept,
                "major": p_major
            })

    return {
        "univ": univ,
        "quota_majors_count": len(quota_majors),
        "total_past_records": len(past_rows),
        "matched_count": matched_count,
        "unmatched_count": len(unmatched_students),
        "match_rate_percent": round(matched_count / len(past_rows) * 100, 1) if past_rows else 0.0,
        "unmatched_students": unmatched_students
    }


# 모집요강 엑셀 일괄 업로드 API
@app.post("/api/quota/upload")
async def upload_quota_excel(file: UploadFile = File(...)):
    filename = file.filename.lower()
    if not filename.endswith((".xlsx", ".xls", ".csv")):
        raise HTTPException(status_code=400, detail="엑셀(.xlsx, .xls) 또는 CSV 파일만 업로드 가능합니다.")

    contents = await file.read()
    try:
        if filename.endswith(".csv"):
            try:
                df = pd.read_csv(io.BytesIO(contents), encoding="utf-8-sig")
            except UnicodeDecodeError:
                df = pd.read_csv(io.BytesIO(contents), encoding="cp949")
        else:
            # 엑셀 파일인 경우 'DB업로드용' 시트 우선 로드
            excel_file = pd.ExcelFile(io.BytesIO(contents))
            target_sheet = 0
            for s in excel_file.sheet_names:
                if "DB업로드용" in s:
                    target_sheet = s
                    break
            df = pd.read_excel(excel_file, sheet_name=target_sheet)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"파일 읽기 실패: {str(e)}")

    df.columns = [str(c).strip().replace("\ufeff", "") for c in df.columns]

    col_map = {
        "연도": "year", "학년도": "year", "입학년도": "year", "년도": "year",
        "대학": "univ", "학교": "univ", "대학명": "univ",
        "계열": "department",
        "학과": "major", "학과명": "major", "모집단위": "major",
        "일반": "general_quota", "일반정원": "general_quota", "일반편입": "general_quota",
        "학사": "bachelor_quota", "학사정원": "bachelor_quota", "학사편입": "bachelor_quota"
    }
    df.rename(columns=col_map, inplace=True)

    required_cols = {"univ", "department", "major"}
    if not required_cols.issubset(set(df.columns)):
        raise HTTPException(
            status_code=400,
            detail=f"필수 컬럼 누락 (현재 컬럼: {list(df.columns)} / 필수: 대학, 계열, 학과명)"
        )

    # 기본 연도 추출 (파일명에 2027 등이 있거나 컬럼에 있는 경우 대응, 기본 2026)
    default_year = 2026
    year_in_filename = re.search(r'202[0-9]|2[0-9]{3}', filename)
    if year_in_filename:
        try:
            default_year = int(year_in_filename.group())
        except (ValueError, TypeError):
            default_year = 2026

    df["general_quota"] = pd.to_numeric(df.get("general_quota", 0), errors="coerce").fillna(0).astype(int)
    df["bachelor_quota"] = pd.to_numeric(df.get("bachelor_quota", 0), errors="coerce").fillna(0).astype(int)
    df = df.dropna(subset=["univ", "department", "major"])

    rows_to_insert = []
    target_univs_by_year = {}

    for _, row in df.iterrows():
        univ_val = str(row["univ"]).strip()
        dept_val = str(row["department"]).strip()
        major_val = str(row["major"]).strip()
        if not univ_val or not major_val or univ_val == "nan" or major_val == "nan":
            continue

        row_year = default_year
        if "year" in row and pd.notna(row["year"]):
            try:
                y_val = int(float(str(row["year"]).replace("년", "").replace("학년도", "").strip()))
                if 2020 <= y_val <= 2040:
                    row_year = y_val
            except (ValueError, TypeError):
                row_year = default_year

        # 0명 / 0명인 학과도 필터링 없이 그대로 저장
        rows_to_insert.append((
            row_year,
            univ_val,
            dept_val,
            major_val,
            int(row["general_quota"]),
            int(row["bachelor_quota"])
        ))

        target_univs_by_year.setdefault(row_year, set()).add(univ_val)

    if not rows_to_insert:
        raise HTTPException(status_code=400, detail="유효한 데이터가 없습니다.")

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("ALTER TABLE recruit_quota MODIFY COLUMN major VARCHAR(150) NOT NULL;")

        # 업로드 대상 대학의 기존 모집요강 데이터 깔끔하게 삭제 후 교체 (Clean Overwrite)
        for y, univs in target_univs_by_year.items():
            for u in univs:
                cursor.execute("DELETE FROM recruit_quota WHERE year = %s AND univ = %s;", (y, u))

        insert_query = """
            INSERT INTO recruit_quota (year, univ, department, major, general_quota, bachelor_quota, is_new_quota)
            VALUES (%s, %s, %s, %s, %s, %s, 1);
        """
        cursor.executemany(insert_query, rows_to_insert)
        conn.commit()
        cursor.close()

        # 메모리 캐시 즉각 완전 초기화
        _invalidate_quota_caches()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"DB 적재 오류: {str(e)}")
    finally:
        conn.close()

    total_univs = sum(len(u_set) for u_set in target_univs_by_year.values())
    return {
        "status": "success",
        "message": f"총 {total_univs}개 대학 {len(rows_to_insert)}개 학과 모집요강 데이터가 성공적으로 교체 반영되었습니다. (0명 미선발 학과 포함)"
    }


# 3. 특정 학생의 지원 희망 리스트 조회
@app.get("/api/applications")
def get_student_applications(student_name: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
                   SELECT a.id,
                          a.univ,
                          a.major,
                          a.memo,
                          MAX(q.id)                          AS quota_id,
                          MAX(COALESCE(q.general_quota, 0))  AS gen_quota,
                          MAX(COALESCE(q.bachelor_quota, 0)) AS bac_quota,
                          MAX(COALESCE(q.specialized_quota, 0)) AS spe_quota,
                          MAX(COALESCE(q.rural_quota, 0))       AS rural_quota,
                          MAX(COALESCE(q.opportunity_quota, 0)) AS opp_quota,
                          MAX(COALESCE(q.general_group_quota, 0)) AS general_group_quota,
                          MAX(COALESCE(q.bachelor_group_quota, 0)) AS bachelor_group_quota,
                          (SELECT COUNT(*) FROM recruit_quota rq WHERE rq.year = 2026 AND rq.univ = a.univ) AS univ_quota_count,
                          COALESCE(a.stage1_result, '대기') AS stage1_result,
                          COALESCE(a.final_result, '대기')  AS final_result,
                          a.waitlist_no,
                          COALESCE(a.is_enrolled, 0)    AS is_enrolled,
                          a.apply_type,
                          MAX(COALESCE(sn.apply_track, '')) AS note_track,
                          MAX(COALESCE(q.rural_group_quota, 0)) AS rural_group_quota,
                          MAX(COALESCE(q.specialized_group_quota, 0)) AS specialized_group_quota,
                          MAX(COALESCE(q.worker_quota, 0)) AS worker_quota
                   FROM student_applications a
                            LEFT JOIN student_notes sn
                                      ON a.student_name = sn.student_name
                            LEFT JOIN recruit_quota q
                                       ON a.year = q.year AND a.univ = q.univ AND (a.major = q.major OR (q.college IS NOT NULL AND a.major = q.college) OR (q.sub_group IS NOT NULL AND q.sub_group != '' AND a.major = q.sub_group))
                    WHERE a.year = 2026
                      AND a.student_name = %s
                    GROUP BY a.id
                    ORDER BY a.created_at ASC;
                    """, (student_name,))
    rows = cursor.fetchall()
    fallback_track = None
    needs_fallback = any(
        not (str(r[17] if isinstance(r, tuple) else r.get("apply_type") or "").strip())
        for r in rows
    )
    if needs_fallback:
        fallback_track, _ = _resolve_student_track(cursor, student_name)
    cursor.close()
    conn.close()

    cards = []
    for r in rows:
        q_id = r[4] if isinstance(r, tuple) else r["quota_id"]
        g_quota = r[5] if isinstance(r, tuple) else r["gen_quota"]
        b_quota = r[6] if isinstance(r, tuple) else r["bac_quota"]
        s_quota = r[7] if isinstance(r, tuple) else r["spe_quota"]
        r_quota = r[8] if isinstance(r, tuple) else r["rural_quota"]
        o_quota = r[9] if isinstance(r, tuple) else r["opp_quota"]
        gg_quota = r[10] if isinstance(r, tuple) else r["general_group_quota"]
        bg_quota = r[11] if isinstance(r, tuple) else r["bachelor_group_quota"]
        u_count = r[12] if isinstance(r, tuple) else r["univ_quota_count"]
        rg_quota = (r[19] if isinstance(r, tuple) and len(r) > 19 else r.get("rural_group_quota")) or 0
        sg_quota = (r[20] if isinstance(r, tuple) and len(r) > 20 else r.get("specialized_group_quota")) or 0
        w_quota = (r[21] if isinstance(r, tuple) and len(r) > 21 else r.get("worker_quota")) or 0

        is_released = bool(u_count and u_count > 0)
        has_quota = bool(
            (g_quota and g_quota > 0) or 
            (b_quota and b_quota > 0) or 
            (s_quota and s_quota > 0) or 
            (r_quota and r_quota > 0) or 
            (o_quota and o_quota > 0) or
            (w_quota and w_quota > 0) or
            (gg_quota and gg_quota > 0) or
            (bg_quota and bg_quota > 0) or
            (rg_quota and rg_quota > 0) or
            (sg_quota and sg_quota > 0)
        )
        # 대학의 2026 모집요강이 등록되어 있으나 해당 학과가 미선발(정원 0명 또는 미개설)인 경우
        is_closed = bool(is_released and (not q_id or not has_quota))

        raw_apply_type = r[17] if isinstance(r, tuple) else r["apply_type"]
        note_track = ((r[18] if isinstance(r, tuple) and len(r) > 18 else r.get("note_track")) or "").strip()
        eff_apply_type = (str(raw_apply_type).strip() if raw_apply_type and str(raw_apply_type).strip() else None)
        if not eff_apply_type and note_track in ("일반", "학사"):
            eff_apply_type = note_track
        if not eff_apply_type:
            eff_apply_type = fallback_track or "학사"

        cards.append({
            "id": r[0] if isinstance(r, tuple) else r["id"],
            "univ": r[1] if isinstance(r, tuple) else r["univ"],
            "major": r[2] if isinstance(r, tuple) else r["major"],
            "memo": r[3] if isinstance(r, tuple) else r["memo"],
            "gen_quota": g_quota,
            "bac_quota": b_quota,
            "spe_quota": s_quota,
            "rural_quota": r_quota,
            "opp_quota": o_quota,
            "worker_quota": w_quota,
            "general_group_quota": gg_quota,
            "bachelor_group_quota": bg_quota,
            "rural_group_quota": rg_quota,
            "specialized_group_quota": sg_quota,
            "is_quota_released": is_released,
            "has_quota": has_quota,
            "is_closed": is_closed,
            "stage1_result": r[13] if isinstance(r, tuple) else r["stage1_result"],
            "final_result": r[14] if isinstance(r, tuple) else r["final_result"],
            "waitlist_no": r[15] if isinstance(r, tuple) else r["waitlist_no"],
            "is_enrolled": bool(r[16] if isinstance(r, tuple) else r["is_enrolled"]),
            "apply_type": eff_apply_type
        })
    return cards


# 3-1. 특정 대학의 2026(최신) 모집 학과 목록 경량 조회 API (현황판 학과 빠른 변경/추가용)
@app.get("/api/quota/univ-majors")
def get_univ_majors(univ: str):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        cursor.execute("SELECT COALESCE(MAX(year), 2026) AS target_year FROM recruit_quota WHERE univ = %s;", (univ,))
        yr_row = cursor.fetchone()
        target_year = (yr_row.get("target_year") if yr_row else None) or 2026

        cursor.execute("""
            SELECT
                id,
                univ,
                department AS dept,
                major,
                COALESCE(general_quota, 0) AS gen,
                COALESCE(bachelor_quota, 0) AS bac,
                COALESCE(specialized_quota, 0) AS spe,
                COALESCE(rural_quota, 0) AS rural,
                COALESCE(opportunity_quota, 0) AS opp,
                COALESCE(worker_quota, 0) AS worker,
                college,
                COALESCE(track_group, '') AS track_group,
                COALESCE(sub_group, '') AS sub_group,
                COALESCE(general_group_quota, 0) AS general_group_quota,
                COALESCE(bachelor_group_quota, 0) AS bachelor_group_quota,
                COALESCE(rural_group_quota, 0) AS rural_group_quota,
                COALESCE(specialized_group_quota, 0) AS specialized_group_quota
            FROM recruit_quota
            WHERE year = %s AND univ = %s
            ORDER BY id ASC;
        """, (target_year, univ))
        rows = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    result = []
    kyonggi_colleges = {}
    is_kyonggi = bool(univ and "경기" in univ)
    for r in rows:
        gen_val = int(r.get("gen") or 0)
        bac_val = int(r.get("bac") or 0)
        spe_val = int(r.get("spe") or 0)
        rural_val = int(r.get("rural") or 0)
        opp_val = int(r.get("opp") or 0)
        worker_val = int(r.get("worker") or 0)
        gg_val = int(r.get("general_group_quota") or 0)
        bg_val = int(r.get("bachelor_group_quota") or 0)
        rg_val = int(r.get("rural_group_quota") or 0)
        sgq_val = int(r.get("specialized_group_quota") or 0)
        col_val = (r.get("college") or "").strip() or None
        dept_val = r.get("dept") or "기타"
        tg_val = (r.get("track_group") or "").strip() or None
        sg_val = (r.get("sub_group") or "").strip() or None

        if is_kyonggi and col_val and col_val != "학과별 개별선발" and bg_val > 0 and bac_val == 0 and gg_val == 0:
            if col_val not in kyonggi_colleges:
                kyonggi_colleges[col_val] = (dept_val, bg_val)
            bg_val = 0

        is_closed = bool(
            gen_val == 0 and bac_val == 0 and spe_val == 0 and rural_val == 0 and opp_val == 0 and
            gg_val == 0 and bg_val == 0 and rg_val == 0 and sgq_val == 0
        )
        result.append({
            "id": r["id"],
            "univ": r["univ"],
            "dept": dept_val,
            "major": r["major"],
            "gen": gen_val,
            "bac": bac_val,
            "spe": spe_val,
            "rural": rural_val,
            "opp": opp_val,
            "worker": worker_val,
            "college": col_val,
            "track_group": tg_val,
            "sub_group": sg_val,
            "general_group_quota": gg_val,
            "bachelor_group_quota": bg_val,
            "rural_group_quota": rg_val,
            "specialized_group_quota": sgq_val,
            "is_general_group": bool(gg_val > 0 and gen_val == 0),
            "is_bachelor_group": bool(bg_val > 0 and bac_val == 0),
            "is_closed": is_closed,
        })

    if is_kyonggi and kyonggi_colleges:
        for col_name, (col_dept, col_bg) in kyonggi_colleges.items():
            result.append({
                "id": f"college-{univ}-{col_name}",
                "univ": univ,
                "dept": col_dept,
                "major": col_name,
                "gen": 0,
                "bac": col_bg,
                "spe": 0,
                "rural": 0,
                "opp": 0,
                "worker": 0,
                "college": col_name,
                "track_group": None,
                "sub_group": None,
                "general_group_quota": 0,
                "bachelor_group_quota": 0,
                "rural_group_quota": 0,
                "specialized_group_quota": 0,
                "is_general_group": False,
                "is_bachelor_group": False,
                "is_closed": False,
            })

    # 모집 중 학과 우선, 이후 계열·학과명 순 정렬
    result.sort(key=lambda x: (x["is_closed"], x["dept"], x["major"]))
    return result


# 4. 지원 원서 카드 추가
@app.post("/api/applications")
def add_application(app_data: ApplicationCreate):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        resolved_apply_type = (app_data.apply_type or "").strip() if app_data.apply_type else ""
        if not resolved_apply_type:
            resolved_apply_type, _ = _resolve_student_track(cursor, app_data.student_name)

        query = """
                INSERT INTO student_applications (year, student_name, univ, major, memo, apply_type)
                VALUES (2026, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    major = VALUES(major),
                    memo = VALUES(memo),
                    apply_type = VALUES(apply_type)
                """
        cursor.execute(query, (
            app_data.student_name,
            app_data.univ,
            app_data.major,
            app_data.memo,
            resolved_apply_type
        ))
        cursor.execute("""
            DELETE FROM student_not_applied
            WHERE year = 2026 AND student_name = %s AND univ = %s
        """, (app_data.student_name, app_data.univ))
        conn.commit()

        cursor.execute("""
            SELECT
                a.id, a.year, a.student_name, a.univ, a.major, a.memo, a.apply_type,
                COALESCE(a.stage1_result, '대기') AS stage1_result,
                COALESCE(a.final_result, '대기') AS final_result,
                a.waitlist_no,
                COALESCE(a.is_enrolled, 0) AS is_enrolled,
                COALESCE((
                    SELECT p.department
                    FROM peer_data p
                    WHERE p.year = 2026 AND p.student_name = a.student_name AND p.department != ''
                    ORDER BY p.month DESC LIMIT 1
                ), '미기재') AS department
            FROM student_applications a
            WHERE a.year = 2026 AND a.student_name = %s AND a.univ = %s
            LIMIT 1;
        """, (app_data.student_name, app_data.univ))
        saved_app = cursor.fetchone()
        if saved_app:
            saved_app["is_enrolled"] = bool(saved_app["is_enrolled"])
            eff_track, _ = _resolve_student_track(cursor, app_data.student_name)
            raw_dept = str(saved_app.get("department") or "")
            suffix = "자연" if "자연" in raw_dept else ("인문" if "인문" in raw_dept else "")
            saved_app["department"] = f"{eff_track}{suffix}"
            saved_app["student_track"] = eff_track
            if not (saved_app.get("apply_type") or "").strip():
                saved_app["apply_type"] = eff_track
    finally:
        cursor.close()
        conn.close()

    DEPT_CACHE.pop(app_data.univ, None)
    return {
        "status": "success",
        "message": f"{app_data.student_name}의 {app_data.univ} {app_data.major} 지원 등록 완료",
        "application": saved_app
    }


# 5. 지원 원서 카드 삭제
@app.delete("/api/applications/{app_id}")
def delete_application(app_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM student_applications WHERE id = %s;", (app_id,))
    conn.commit()
    cursor.close()
    conn.close()
    DEPT_CACHE.clear()
    return {"status": "success", "message": "삭제 완료"}


# 5-1. 합격 결과 전용 현황판 조회 및 단건 수정 API
class ApplicationResultUpdate(BaseModel):
    major: Optional[str] = None
    stage1_result: Optional[str] = None
    final_result: Optional[str] = None
    waitlist_no: Optional[int] = None
    is_enrolled: Optional[bool] = None
    memo: Optional[str] = None
    apply_type: Optional[str] = None


@app.get("/api/applications/results-board")
def get_applications_results_board():
    """모든 학생의 2026 지원 원서 및 전형 결과(1차, 최종, 예비, 최종등록)와 전체 듀이카 재원생 목록 조회"""
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        # 1) 전체 지원 내역 조회
        cursor.execute("""
            SELECT 
                a.id, a.year, a.student_name, a.univ, a.major, a.memo, a.apply_type,
                COALESCE(a.stage1_result, '대기') AS stage1_result,
                COALESCE(a.final_result, '대기') AS final_result,
                a.waitlist_no,
                COALESCE(a.is_enrolled, 0) AS is_enrolled,
                a.created_at
            FROM student_applications a
            WHERE a.year = 2026
            ORDER BY a.student_name ASC, a.created_at ASC
        """)
        applications = cursor.fetchall()

        # 2) 2026 peer_data 최신 계열 정보 1회 일괄 조회
        cursor.execute("""
            SELECT student_name, department
            FROM peer_data
            WHERE year = 2026 AND department != '' AND department IS NOT NULL
            ORDER BY month DESC
        """)
        peer_dept_by_student = {}
        for p_row in cursor.fetchall():
            s_name = p_row.get('student_name')
            if s_name and s_name not in peer_dept_by_student:
                peer_dept_by_student[s_name] = str(p_row.get('department') or '')

        # peer_data에 계열이 없는 학생을 위한 기출 응시 과목 보조 조회
        cursor.execute("""
            SELECT student_name, subject_type, math_score
            FROM student_past_exam_scores
        """)
        past_exam_dept_hint = {}
        for ex_row in cursor.fetchall():
            s_name = ex_row.get('student_name')
            if not s_name:
                continue
            st = str(ex_row.get('subject_type') or '')
            m_sc = ex_row.get('math_score')
            has_math = ('수' in st) or (m_sc is not None and str(m_sc).strip() not in ['', 'None', 'nan', 'null', '-', '0'])
            if has_math:
                past_exam_dept_hint[s_name] = '자연'
            elif s_name not in past_exam_dept_hint and st:
                past_exam_dept_hint[s_name] = '인문'

        # 3) 학생 메모 및 명시적 지원 구분(apply_track), 토익/학점 정보 조인
        cursor.execute("""
            SELECT
                student_name,
                COALESCE(pref_major_1, '') AS pref_major_1,
                COALESCE(pref_major_2, '') AS pref_major_2,
                COALESCE(apply_track, '') AS apply_track,
                COALESCE(toeic_score, '') AS toeic_score,
                COALESCE(gpa_score, '') AS gpa_score,
                COALESCE(memo, '') AS memo
            FROM student_notes
        """)
        notes_rows = cursor.fetchall()
        notes_map = {r['student_name']: r for r in notes_rows}

        # 학생별 원서 전형 목록 수집
        app_types_by_student = {}
        for app_item in applications:
            s_name = app_item['student_name']
            app_types_by_student.setdefault(s_name, []).append(app_item.get('apply_type') or '')

        # 듀이카 전체 재원생(ALLOWED_STUDENTS) + 원서 지원 이력 학생 통합 목록
        all_student_names = sorted(set(ALLOWED_STUDENTS) | set(app_types_by_student.keys()))

        effective_track_by_student = {}
        dept_by_student = {}
        for s_name in all_student_names:
            s_note = notes_map.get(s_name, {})
            explicit_track = (s_note.get('apply_track') or '').strip()
            raw_dept = peer_dept_by_student.get(s_name, '')
            eff_track, _ = _infer_effective_track(
                explicit_track,
                app_types_by_student.get(s_name, []),
                raw_dept
            )
            effective_track_by_student[s_name] = eff_track

            if '자연' in raw_dept:
                suffix = '자연'
            elif '인문' in raw_dept:
                suffix = '인문'
            else:
                suffix = past_exam_dept_hint.get(s_name, '')
            dept_by_student[s_name] = f"{eff_track}{suffix}"

        # boolean 변환 및 학생별 유효 구분(학사/일반) 동기화
        for app_item in applications:
            app_item['is_enrolled'] = bool(app_item['is_enrolled'])
            s_name = app_item['student_name']
            s_note = notes_map.get(s_name, {})
            eff_track = effective_track_by_student.get(s_name, '학사')
            app_item['pref_major_1'] = s_note.get('pref_major_1', '')
            app_item['pref_major_2'] = s_note.get('pref_major_2', '')
            app_item['department'] = dept_by_student.get(s_name, eff_track)
            app_item['student_track'] = eff_track
            if not (app_item.get('apply_type') or '').strip():
                app_item['apply_type'] = eff_track

        students = [
            {
                "student_name": s_name,
                "department": dept_by_student.get(s_name, '학사'),
                "student_track": effective_track_by_student.get(s_name, '학사'),
                "pref_major_1": notes_map.get(s_name, {}).get('pref_major_1', ''),
                "pref_major_2": notes_map.get(s_name, {}).get('pref_major_2', ''),
                "toeic_score": notes_map.get(s_name, {}).get('toeic_score', ''),
                "gpa_score": notes_map.get(s_name, {}).get('gpa_score', ''),
                "memo": notes_map.get(s_name, {}).get('memo', ''),
            }
            for s_name in all_student_names
        ]

        # 4) 실시간 카운트 집계
        total_apps = len(applications)
        stage1_pass_cnt = sum(1 for a in applications if a['stage1_result'] == '합격')
        final_initial_cnt = sum(1 for a in applications if a['final_result'] == '최초합')
        final_reserve_cnt = sum(1 for a in applications if a['final_result'] == '예비')
        final_added_cnt = sum(1 for a in applications if a['final_result'] == '추가합')
        final_fail_cnt = sum(1 for a in applications if a['final_result'] == '불합격')
        enrolled_cnt = sum(1 for a in applications if a['is_enrolled'])

        # 지원 학생 수 및 전체 듀이카 학생 수
        unique_students = len(set(a['student_name'] for a in applications))

        # 5) 미지원(지원안함 X 표시) 셀 목록 조회
        cursor.execute("""
            SELECT student_name, univ
            FROM student_not_applied
            WHERE year = 2026
            ORDER BY student_name ASC, univ ASC
        """)
        not_applied_rows = cursor.fetchall() or []

        # 6) 특성화고 전형 모집 대학·학과 목록 조회 (실시간 모집요강 기준)
        cursor.execute("""
            SELECT
                univ,
                department,
                major,
                COALESCE(specialized_quota, 0) AS specialized_quota,
                COALESCE(specialized_group_quota, 0) AS specialized_group_quota,
                COALESCE(track_group, '') AS track_group,
                COALESCE(college, '') AS college
            FROM recruit_quota
            WHERE year = 2026
              AND (COALESCE(specialized_quota, 0) > 0 OR COALESCE(specialized_group_quota, 0) > 0)
            ORDER BY univ ASC, department DESC, id ASC
        """)
        specialized_catalog = cursor.fetchall() or []
    finally:
        cursor.close()
        conn.close()

    return {
        "stats": {
            "total_applications": total_apps,
            "unique_students": unique_students,
            "total_students": len(students),
            "stage1_pass": stage1_pass_cnt,
            "final_initial": final_initial_cnt,
            "final_reserve": final_reserve_cnt,
            "final_added": final_added_cnt,
            "final_fail": final_fail_cnt,
            "enrolled": enrolled_cnt
        },
        "students": students,
        "applications": applications,
        "not_applied": not_applied_rows,
        "specialized_catalog": specialized_catalog
    }


class NotAppliedToggle(BaseModel):
    student_name: str
    univ: str
    not_applied: bool = True


@app.post("/api/applications/not-applied")
def set_application_not_applied(payload: NotAppliedToggle):
    """전체 빠른 표에서 특정 (학생, 대학) 칸을 '지원안함' 상태로 저장 또는 해제"""
    student_name = (payload.student_name or "").strip()
    univ = (payload.univ or "").strip()
    if not student_name or not univ:
        raise HTTPException(status_code=400, detail="학생명과 대학명이 필요합니다.")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        if payload.not_applied:
            cursor.execute("""
                SELECT id FROM student_applications
                WHERE year = 2026 AND student_name = %s AND univ = %s
                LIMIT 1
            """, (student_name, univ))
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="이미 지원 원서가 등록된 대학입니다. 원서 삭제 후 지원안함 표시가 가능합니다.")
            cursor.execute("""
                INSERT IGNORE INTO student_not_applied (year, student_name, univ)
                VALUES (2026, %s, %s)
            """, (student_name, univ))
        else:
            cursor.execute("""
                DELETE FROM student_not_applied
                WHERE year = 2026 AND student_name = %s AND univ = %s
            """, (student_name, univ))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return {
        "status": "success",
        "student_name": student_name,
        "univ": univ,
        "not_applied": bool(payload.not_applied)
    }


@app.patch("/api/applications/{app_id}/result")
def update_application_result(app_id: int, payload: ApplicationResultUpdate):
    """특정 지원건의 전형 결과(1차, 최종, 예비번호, 최종등록) 및 지원 학과 수정"""
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    # 1) 기존 데이터 확인
    cursor.execute("SELECT id, student_name, univ, year FROM student_applications WHERE id = %s", (app_id,))
    target = cursor.fetchone()
    if not target:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="해당 원서 정보를 찾을 수 없습니다.")

    student_name = target['student_name']
    year = target['year']
    univ = target['univ']

    # 2) 최종 등록이 True로 설정된 경우, 이 학생의 다른 모든 원서는 is_enrolled = 0 처리
    if payload.is_enrolled is True:
        cursor.execute("""
            UPDATE student_applications 
            SET is_enrolled = 0 
            WHERE year = %s AND student_name = %s
        """, (year, student_name))

    # 3) 필드 동적 업데이트 구성
    updates = []
    params = []

    if payload.major is not None and payload.major.strip():
        updates.append("major = %s")
        params.append(payload.major.strip())

    if payload.stage1_result is not None:
        updates.append("stage1_result = %s")
        params.append(payload.stage1_result)

    if payload.final_result is not None:
        updates.append("final_result = %s")
        params.append(payload.final_result)

    if payload.waitlist_no is not None or "waitlist_no" in payload.__fields_set__:
        updates.append("waitlist_no = %s")
        params.append(payload.waitlist_no)

    if payload.is_enrolled is not None:
        updates.append("is_enrolled = %s")
        params.append(1 if payload.is_enrolled else 0)

    if payload.memo is not None:
        updates.append("memo = %s")
        params.append(payload.memo)

    if payload.apply_type is not None:
        updates.append("apply_type = %s")
        params.append(payload.apply_type)

    if updates:
        params.append(app_id)
        sql = f"UPDATE student_applications SET {', '.join(updates)} WHERE id = %s"
        cursor.execute(sql, tuple(params))

        new_track = (payload.apply_type or "").strip()
        if new_track in ("일반", "학사"):
            cursor.execute("""
                SELECT COALESCE(apply_type, '') AS apply_type
                FROM student_applications
                WHERE year = %s AND student_name = %s
            """, (year, student_name))
            all_rows = cursor.fetchall() or []
            reg_types = [
                (r.get("apply_type") or "").strip()
                for r in all_rows
                if (r.get("apply_type") or "").strip() in ("일반", "학사")
            ]
            if reg_types and all(t == new_track for t in reg_types):
                cursor.execute("""
                    INSERT INTO student_notes (student_name, memo, apply_track)
                    VALUES (%s, '', %s)
                    ON DUPLICATE KEY UPDATE apply_track = VALUES(apply_track)
                """, (student_name, new_track))
                if new_track == "일반":
                    cursor.execute("""
                        UPDATE peer_data
                        SET department = REPLACE(department, '학사', '일반')
                        WHERE year = %s AND student_name = %s AND department LIKE %s
                    """, (year, student_name, "%학사%"))
                else:
                    cursor.execute("""
                        UPDATE peer_data
                        SET department = REPLACE(department, '일반', '학사')
                        WHERE year = %s AND student_name = %s AND department LIKE %s
                    """, (year, student_name, "%일반%"))

        conn.commit()

    cursor.close()
    conn.close()
    DEPT_CACHE.pop(univ, None)

    return {"status": "success", "message": "결과 상태가 정상적으로 업데이트되었습니다."}


# 6. 대학별 학점은행제 지원자격 조회 및 저장 API
class EligibilityUpdate(BaseModel):
    univ: str
    eligibility_text: str


@app.get("/api/quota/eligibility")
def get_univ_eligibility(univ: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT eligibility_text FROM univ_eligibility WHERE univ = %s;", (univ,))
        row = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    text = ""
    if row:
        if isinstance(row, tuple):
            text = row[0] or ""
        elif isinstance(row, dict):
            text = row.get("eligibility_text") or ""
    return {"univ": univ, "eligibility_text": text}


@app.post("/api/quota/eligibility")
def save_univ_eligibility(data: EligibilityUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO univ_eligibility (univ, eligibility_text)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE eligibility_text = VALUES(eligibility_text);
        """, (data.univ, data.eligibility_text))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    global UNIV_STATUS_CACHE
    UNIV_STATUS_CACHE = None
    return {"status": "success", "univ": data.univ, "eligibility_text": data.eligibility_text}


# 7. 학생별 비고(상담 및 특이사항 메모) 및 희망학과/스펙/지원구분 조회 및 저장 API
class StudentNoteUpdate(BaseModel):
    student_name: str
    memo: Optional[str] = ""
    pref_major_1: Optional[str] = ""
    pref_major_2: Optional[str] = ""
    dislike_major: Optional[str] = ""
    toeic_score: Optional[str] = ""
    gpa_score: Optional[str] = ""
    apply_track: Optional[str] = None


class StudentTrackUpdate(BaseModel):
    student_name: str
    target_track: str  # '일반' | '학사'
    sync_applications: bool = True
    include_special_tracks: bool = False


@app.get("/api/student-notes")
def get_student_note(student_name: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT memo, updated_at, pref_major_1, pref_major_2, dislike_major, toeic_score, gpa_score, COALESCE(apply_track, '')
        FROM student_notes 
        WHERE student_name = %s;
    """, (student_name,))
    row = cursor.fetchone()

    memo = ""
    updated_at = None
    pref_major_1 = ""
    pref_major_2 = ""
    dislike_major = ""
    toeic_score = ""
    gpa_score = ""
    raw_apply_track = ""

    if row:
        if isinstance(row, tuple):
            memo = row[0] or ""
            updated_at = row[1]
            pref_major_1 = row[2] or "" if len(row) > 2 else ""
            pref_major_2 = row[3] or "" if len(row) > 3 else ""
            dislike_major = row[4] or "" if len(row) > 4 else ""
            toeic_score = row[5] or "" if len(row) > 5 else ""
            gpa_score = row[6] or "" if len(row) > 6 else ""
            raw_apply_track = (row[7] or "").strip() if len(row) > 7 else ""
        elif isinstance(row, dict):
            memo = row.get("memo") or ""
            updated_at = row.get("updated_at")
            pref_major_1 = row.get("pref_major_1") or ""
            pref_major_2 = row.get("pref_major_2") or ""
            dislike_major = row.get("dislike_major") or ""
            toeic_score = row.get("toeic_score") or ""
            gpa_score = row.get("gpa_score") or ""
            raw_apply_track = (row.get("apply_track") or "").strip()

    resolved_track, has_explicit = _resolve_student_track(cursor, student_name, raw_apply_track)
    cursor.close()
    conn.close()

    return {
        "student_name": student_name,
        "memo": memo or "",
        "updated_at": str(updated_at) if updated_at else None,
        "pref_major_1": pref_major_1 or "",
        "pref_major_2": pref_major_2 or "",
        "dislike_major": dislike_major or "",
        "toeic_score": toeic_score or "",
        "gpa_score": gpa_score or "",
        "apply_track": resolved_track,
        "has_explicit_track": has_explicit
    }


@app.post("/api/student-notes")
def save_student_note(data: StudentNoteUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    track_val = data.apply_track.strip() if (data.apply_track and data.apply_track.strip() in ("일반", "학사")) else ""
    cursor.execute("""
        INSERT INTO student_notes (student_name, memo, pref_major_1, pref_major_2, dislike_major, toeic_score, gpa_score, apply_track)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            memo = VALUES(memo),
            pref_major_1 = VALUES(pref_major_1),
            pref_major_2 = VALUES(pref_major_2),
            dislike_major = VALUES(dislike_major),
            toeic_score = VALUES(toeic_score),
            gpa_score = VALUES(gpa_score),
            apply_track = CASE WHEN VALUES(apply_track) != '' THEN VALUES(apply_track) ELSE apply_track END
    """, (
        data.student_name,
        data.memo or "",
        data.pref_major_1 or "",
        data.pref_major_2 or "",
        data.dislike_major or "",
        data.toeic_score or "",
        data.gpa_score or "",
        track_val
    ))
    conn.commit()
    cursor.close()
    conn.close()
    return {"status": "success", "message": f"{data.student_name} 학생 정보 및 비고 메모 저장 완료"}


@app.post("/api/student-track")
def update_student_track(payload: StudentTrackUpdate):
    """학생의 지원 구분(학사 ↔ 일반) 일괄 전환 및 원서·모의고사 소속·현황판 동기화"""
    target_track = (payload.target_track or "").strip()
    if target_track not in ("일반", "학사"):
        raise HTTPException(status_code=400, detail="지원 구분은 '일반' 또는 '학사'만 가능합니다.")

    student_name = (payload.student_name or "").strip()
    if not student_name:
        raise HTTPException(status_code=400, detail="학생 이름이 필요합니다.")

    opposite_track = "학사" if target_track == "일반" else "일반"
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # 1) student_notes.apply_track 명시적 저장 (기존 메모/스펙 유지)
        cursor.execute("""
            INSERT INTO student_notes (student_name, memo, apply_track)
            VALUES (%s, '', %s)
            ON DUPLICATE KEY UPDATE apply_track = VALUES(apply_track);
        """, (student_name, target_track))

        # 2) 2026 peer_data.department의 학사/일반 접두사 동기화 (인문/자연 계열 정보는 그대로 보존)
        if target_track == "일반":
            cursor.execute("""
                UPDATE peer_data
                SET department = REPLACE(department, '학사', '일반')
                WHERE year = 2026 AND student_name = %s AND department LIKE %s;
            """, (student_name, "%학사%"))
        else:
            cursor.execute("""
                UPDATE peer_data
                SET department = REPLACE(department, '일반', '학사')
                WHERE year = 2026 AND student_name = %s AND department LIKE %s;
            """, (student_name, "%일반%"))
        updated_peer_rows = cursor.rowcount

        # 3) 기존 2026 지원 원서 일괄 전환
        updated_apps_count = 0
        if payload.sync_applications:
            if payload.include_special_tracks:
                cursor.execute("""
                    UPDATE student_applications
                    SET apply_type = %s
                    WHERE year = 2026 AND student_name = %s;
                """, (target_track, student_name))
            else:
                cursor.execute("""
                    UPDATE student_applications
                    SET apply_type = %s
                    WHERE year = 2026
                      AND student_name = %s
                      AND (
                          apply_type IS NULL
                          OR TRIM(apply_type) = ''
                          OR TRIM(apply_type) = %s
                      );
                """, (target_track, student_name, opposite_track))
            updated_apps_count = cursor.rowcount

        conn.commit()

        # 4) 전환된 구분 기준 모집정원이 0명인 원서 감지 (요강 발표된 대학 기준)
        cursor.execute("""
            SELECT a.id,
                   a.univ,
                   a.major,
                   a.apply_type,
                   MAX(q.id) AS quota_id,
                   MAX(COALESCE(q.general_quota, 0)) AS gen_quota,
                   MAX(COALESCE(q.general_group_quota, 0)) AS general_group_quota,
                   MAX(COALESCE(q.bachelor_quota, 0)) AS bac_quota,
                   MAX(COALESCE(q.bachelor_group_quota, 0)) AS bachelor_group_quota,
                   (SELECT COUNT(*) FROM recruit_quota rq WHERE rq.year = 2026 AND rq.univ = a.univ) AS univ_quota_count
            FROM student_applications a
            LEFT JOIN recruit_quota q
              ON a.year = q.year AND a.univ = q.univ AND (a.major = q.major OR (q.college IS NOT NULL AND a.major = q.college) OR (q.sub_group IS NOT NULL AND q.sub_group != '' AND a.major = q.sub_group))
            WHERE a.year = 2026 AND a.student_name = %s
            GROUP BY a.id
            ORDER BY a.created_at ASC;
        """, (student_name,))
        app_rows = cursor.fetchall()

        incompatible_apps = []
        for r in app_rows:
            app_id = r[0] if isinstance(r, tuple) else r["id"]
            u_name = r[1] if isinstance(r, tuple) else r["univ"]
            m_name = r[2] if isinstance(r, tuple) else r["major"]
            a_type = ((r[3] if isinstance(r, tuple) else r["apply_type"]) or target_track).strip()
            q_id = r[4] if isinstance(r, tuple) else r["quota_id"]
            g_q = (r[5] if isinstance(r, tuple) else r["gen_quota"]) or 0
            gg_q = (r[6] if isinstance(r, tuple) else r["general_group_quota"]) or 0
            b_q = (r[7] if isinstance(r, tuple) else r["bac_quota"]) or 0
            bg_q = (r[8] if isinstance(r, tuple) else r["bachelor_group_quota"]) or 0
            u_cnt = (r[9] if isinstance(r, tuple) else r["univ_quota_count"]) or 0

            if u_cnt <= 0:
                continue
            if a_type == "일반" and (not q_id or (g_q <= 0 and gg_q <= 0)):
                incompatible_apps.append({
                    "id": app_id,
                    "univ": u_name,
                    "major": m_name,
                    "apply_type": a_type,
                    "reason": "일반편입 미선발"
                })
            elif a_type == "학사" and (not q_id or (b_q <= 0 and bg_q <= 0)):
                incompatible_apps.append({
                    "id": app_id,
                    "univ": u_name,
                    "major": m_name,
                    "apply_type": a_type,
                    "reason": "학사편입 미선발"
                })

        DEPT_CACHE.clear()
        return {
            "status": "success",
            "student_name": student_name,
            "apply_track": target_track,
            "updated_peer_rows": updated_peer_rows,
            "updated_apps_count": updated_apps_count,
            "incompatible_apps": incompatible_apps
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"지원 구분 전환 오류: {str(e)}")
    finally:
        cursor.close()
        conn.close()


class PastExamScoreCreate(BaseModel):
    student_name: str
    univ: str
    exam_year: int
    subject_type: Optional[str] = "영어"  # '영어' | '수학' | '영+수'
    my_score: float
    avg_score: Optional[float] = None
    eng_score: Optional[float] = None
    math_score: Optional[float] = None
    percentile: Optional[str] = ""
    memo: Optional[str] = ""


class PastExamScoreBatchItem(BaseModel):
    univ: str
    exam_year: int
    subject_type: str  # '영어' | '수학' | '영+수'
    my_score: Optional[float] = None
    avg_score: Optional[float] = None
    eng_score: Optional[float] = None
    math_score: Optional[float] = None
    percentile: Optional[str] = ""
    memo: Optional[str] = ""
    delete: Optional[bool] = False


class PastExamScoreBatchSave(BaseModel):
    student_name: str
    items: List[PastExamScoreBatchItem]


@app.get("/api/student-past-exams")
def get_student_past_exams(student_name: str, univ: Optional[str] = None):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    if univ:
        univ_clean = univ.replace("대학교", "").replace("대학", "").split("(")[0].strip()
        cursor.execute("""
            SELECT id, student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, percentile, memo, updated_at
            FROM student_past_exam_scores
            WHERE student_name = %s 
              AND (univ = %s OR univ LIKE %s OR %s LIKE CONCAT(univ, '%%'))
            ORDER BY exam_year DESC, subject_type ASC;
        """, (student_name, univ, f"%{univ_clean}%", univ))
    else:
        cursor.execute("""
            SELECT id, student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, percentile, memo, updated_at
            FROM student_past_exam_scores
            WHERE student_name = %s
            ORDER BY univ ASC, exam_year DESC, subject_type ASC;
        """, (student_name,))
    
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    results = []
    for r in rows:
        results.append({
            "id": r["id"],
            "student_name": r["student_name"],
            "univ": r["univ"],
            "exam_year": r["exam_year"],
            "year_short": f"{str(r['exam_year'])[-2:]}'",
            "subject_type": r.get("subject_type") or "영어",
            "my_score": float(r["my_score"]) if r["my_score"] is not None else 0.0,
            "avg_score": float(r["avg_score"]) if r["avg_score"] is not None else None,
            "score_gap": float(r["score_gap"]) if r["score_gap"] is not None else None,
            "eng_score": float(r["eng_score"]) if r.get("eng_score") is not None else None,
            "math_score": float(r["math_score"]) if r.get("math_score") is not None else None,
            "percentile": r.get("percentile") or "",
            "memo": r.get("memo") or "",
            "updated_at": str(r["updated_at"]) if r.get("updated_at") else None
        })

    return {"scores": results}



# 🏛️ 학교별/연도별 공식 기출고사 평균 점수 기준표 (관리자 확정)
OFFICIAL_PAST_EXAM_AVERAGES = {
    (2022, "건국"): 48.1,
    (2022, "경기"): 53.4,
    (2022, "서울여"): 55.1,
    (2022, "단국"): 55.7,
    (2022, "동국"): 59.0,
    (2022, "명지"): 52.6,
    (2022, "숭실"): 52.6,
    (2022, "외대"): 57.6,
    (2022, "한국외"): 57.6,
    (2023, "홍익"): 55.4,
    (2023, "경기"): 62.1,
    (2023, "항공"): 53.8,
    (2023, "한국항공"): 53.8,
    (2023, "단국"): 57.1,
    (2023, "외대"): 52.7,
    (2023, "한국외"): 52.7,
    (2023, "인하"): 61.5,
    (2023, "건국"): 59.0,
    (2023, "세종"): 61.0,
    (2023, "서강"): 61.7,
    (2024, "서울여"): 54.8,
    (2024, "명지"): 58.5,
    (2024, "숭실"): 56.8,
    (2024, "단국"): 60.4,
    (2024, "동국"): 59.4,
    (2024, "외대"): 55.0,
    (2024, "한국외"): 55.0,
    (2024, "숙명여"): 52.5,
    (2024, "인하"): 64.9,
    (2024, "건국"): 62.2,
    (2025, "경희"): 59.3,
    (2025, "단국"): 67.6,
    (2025, "세종"): 59.1,
    (2025, "외대"): 56.7,
    (2025, "한국외"): 56.7,
    (2025, "아주"): 52.1,
    (2025, "명지"): 66.0,
    (2025, "숭실"): 66.5,
    (2025, "경기"): 61.5,
    (2025, "홍익"): 59.1,
    (2026, "건국"): 59.9,
    (2021, "국민"): 57.6,
    (2026, "외대"): 62.8,
    (2026, "한국외"): 62.8,
    (2026, "경희"): 64.9,
    (2026, "항공"): 50.9,
    (2026, "한국항공"): 50.9,
}

def get_official_past_exam_avg(univ: str, year: int) -> Optional[float]:
    """대학명과 기출연도에 맞는 공식 평균 점수 반환 (없으면 None)"""
    if not univ or not year:
        return None
    for (yr, kw), avg in OFFICIAL_PAST_EXAM_AVERAGES.items():
        if yr == year and kw in univ:
            return avg
    return None


@app.post("/api/student-past-exams")
def save_student_past_exam(data: PastExamScoreCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    subject_type = data.subject_type or "영어"
    my_score = float(data.my_score)
    # 영+수 선택 시 my_score가 0이고 eng_score 또는 math_score가 있으면 합산
    if subject_type == "영+수" and (my_score == 0 or my_score is None) and (data.eng_score or data.math_score):
        my_score = (data.eng_score or 0) + (data.math_score or 0)

    avg_score = data.avg_score
    if avg_score is None or avg_score <= 0:
        avg_score = get_official_past_exam_avg(data.univ, data.exam_year)

    score_gap = None
    if avg_score is not None and avg_score > 0:
        score_gap = round(my_score - float(avg_score), 2)

    cursor.execute("""
        INSERT INTO student_past_exam_scores 
        (student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, percentile, memo)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            my_score = VALUES(my_score),
            avg_score = VALUES(avg_score),
            score_gap = VALUES(score_gap),
            eng_score = VALUES(eng_score),
            math_score = VALUES(math_score),
            percentile = VALUES(percentile),
            memo = VALUES(memo),
            updated_at = CURRENT_TIMESTAMP;
    """, (
        data.student_name,
        data.univ,
        data.exam_year,
        subject_type,
        my_score,
        avg_score,
        score_gap,
        data.eng_score,
        data.math_score,
        data.percentile or "",
        data.memo or ""
    ))
    conn.commit()
    cursor.close()
    conn.close()
    return {"status": "success", "message": f"{data.student_name} 학생 {data.univ} {data.exam_year}년도 [{subject_type}] 기출 점수 저장 완료"}


@app.delete("/api/student-past-exams/{score_id}")
def delete_student_past_exam(score_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM student_past_exam_scores WHERE id = %s;", (score_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"status": "success", "message": "기출 점수 삭제 완료"}


@app.post("/api/student-past-exams/batch")
def save_student_past_exams_batch(data: PastExamScoreBatchSave):
    conn = get_db_connection()
    cursor = conn.cursor()
    saved_count = 0
    deleted_count = 0

    for item in data.items:
        subj = item.subject_type or "영어"
        if item.delete or item.my_score is None:
            cursor.execute("""
                DELETE FROM student_past_exam_scores
                WHERE student_name = %s AND univ = %s AND exam_year = %s AND subject_type = %s;
            """, (data.student_name, item.univ, item.exam_year, subj))
            if cursor.rowcount > 0:
                deleted_count += 1
        else:
            my_score = float(item.my_score)
            if subj == "영+수" and (my_score == 0 or my_score is None) and (item.eng_score or item.math_score):
                my_score = (item.eng_score or 0) + (item.math_score or 0)
            avg_score = item.avg_score
            if avg_score is None or avg_score <= 0:
                avg_score = get_official_past_exam_avg(item.univ, item.exam_year)

            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - float(avg_score), 2)

            cursor.execute("""
                INSERT INTO student_past_exam_scores 
                (student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, percentile, memo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    my_score = VALUES(my_score),
                    avg_score = VALUES(avg_score),
                    score_gap = VALUES(score_gap),
                    eng_score = VALUES(eng_score),
                    math_score = VALUES(math_score),
                    percentile = VALUES(percentile),
                    memo = VALUES(memo),
                    updated_at = CURRENT_TIMESTAMP;
            """, (
                data.student_name,
                item.univ,
                item.exam_year,
                subj,
                my_score,
                avg_score,
                score_gap,
                item.eng_score,
                item.math_score,
                item.percentile or "",
                item.memo or ""
            ))
            saved_count += 1

    conn.commit()
    cursor.close()
    conn.close()
    return {
        "status": "success",
        "message": f"{data.student_name} 학생 기출 성적 저장 완료 (반영: {saved_count}건, 삭제: {deleted_count}건)",
        "saved_count": saved_count,
        "deleted_count": deleted_count
    }


class StudentPortalExamItem(BaseModel):
    univ: str
    exam_year: int
    subject_type: str  # '영어' | '수학' | '영+수'
    my_score: float
    eng_score: Optional[float] = None
    math_score: Optional[float] = None
    memo: Optional[str] = ""


class StudentPortalExamSubmit(BaseModel):
    student_name: str
    items: List[StudentPortalExamItem]


@app.post("/api/student-portal/past-exams/submit")
def submit_student_portal_past_exams(data: StudentPortalExamSubmit):
    """학생 자가 기출 성적 입력 비밀 사이트 전용 저장 API (조회/삭제 불가, 엄격한 학생 명단 검증)"""
    student_name = (data.student_name or "").strip()
    if not student_name:
        raise HTTPException(status_code=400, detail="학생 이름을 정확히 입력하거나 선택해 주세요.")

    if not data.items or len(data.items) == 0:
        raise HTTPException(status_code=400, detail="저장할 기출 점수를 최소 1개 이상 입력해 주세요.")

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # 등록된 2026 재원생 명단 검증
        if ALLOWED_STUDENTS:
            valid_students = set(ALLOWED_STUDENTS)
        else:
            cursor.execute("""
                SELECT DISTINCT student_name
                FROM peer_data
                WHERE year = 2026 AND student_name != '' AND student_name IS NOT NULL
            """)
            valid_students = {row[0] for row in cursor.fetchall()}

        if student_name not in valid_students:
            raise HTTPException(
                status_code=400,
                detail=f"'{student_name}' 학생은 등록된 재원생 명단에 없습니다. 이름을 잘못 적었는지 확인해 주세요."
            )

        saved_count = 0
        for item in data.items:
            subj = (item.subject_type or "").strip()
            if subj not in ("영어", "수학", "영+수"):
                raise HTTPException(status_code=400, detail=f"올바르지 않은 과목 구분입니다: {subj}")
            if item.exam_year < 2018 or item.exam_year > 2026:
                raise HTTPException(status_code=400, detail=f"올바르지 않은 기출 연도입니다: {item.exam_year}")

            import math
            my_score = float(item.my_score)
            if not math.isfinite(my_score) or my_score < 0 or my_score > 300:
                raise HTTPException(status_code=400, detail=f"점수 범위(0~300)를 벗어났습니다: {my_score}")
            if subj in ("영어", "수학") and my_score > 200:
                raise HTTPException(status_code=400, detail=f"{subj} 점수 범위(0~200)를 벗어났습니다: {my_score}")
            if item.eng_score is not None and (not math.isfinite(float(item.eng_score)) or float(item.eng_score) < 0 or float(item.eng_score) > 200):
                raise HTTPException(status_code=400, detail=f"영어 점수 범위(0~200)를 벗어났습니다: {item.eng_score}")
            if item.math_score is not None and (not math.isfinite(float(item.math_score)) or float(item.math_score) < 0 or float(item.math_score) > 200):
                raise HTTPException(status_code=400, detail=f"수학 점수 범위(0~200)를 벗어났습니다: {item.math_score}")

            if subj == "영+수" and my_score == 0 and (item.eng_score or item.math_score):
                my_score = (item.eng_score or 0) + (item.math_score or 0)

            avg_score = get_official_past_exam_avg(item.univ, item.exam_year)
            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - float(avg_score), 2)

            memo_val = (item.memo or "").strip()[:100]

            cursor.execute("""
                INSERT INTO student_past_exam_scores
                (student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, percentile, memo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    my_score = VALUES(my_score),
                    avg_score = VALUES(avg_score),
                    score_gap = VALUES(score_gap),
                    eng_score = VALUES(eng_score),
                    math_score = VALUES(math_score),
                    memo = CASE WHEN VALUES(memo) != '' THEN VALUES(memo) ELSE memo END,
                    updated_at = CURRENT_TIMESTAMP;
            """, (
                student_name,
                item.univ.strip(),
                item.exam_year,
                subj,
                my_score,
                avg_score,
                score_gap,
                item.eng_score,
                item.math_score,
                "",
                memo_val
            ))
            saved_count += 1

        conn.commit()
        return {
            "status": "success",
            "message": f"{student_name} 학생 기출 성적 {saved_count}건이 성공적으로 저장되었습니다.",
            "saved_count": saved_count
        }
    finally:
        cursor.close()
        conn.close()


@app.post("/api/student-past-exams/upload-excel")
async def upload_past_exam_excel(
    file: UploadFile = File(...),
    default_student: Optional[str] = Form(None),
    default_univ: Optional[str] = Form(None)
):
    try:
        content = await file.read()
        filename = file.filename.lower()
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        else:
            excel_file = pd.ExcelFile(io.BytesIO(content))
            # 🌟 여러 시트가 있을 경우 가장 유효한 데이터가 많은 시트 자동 선택
            target_sheet = excel_file.sheet_names[0]
            max_valid_count = -1
            for s_name_cand in excel_file.sheet_names:
                try:
                    temp_df = pd.read_excel(excel_file, sheet_name=s_name_cand)
                    if temp_df.empty:
                        continue
                    # 2020~2026 년도 컬럼 확인
                    y_cols = [c for c in temp_df.columns if re.search(r'(20[12]\d)|\b([12]\d)년|([12]\d)\'', str(c))]
                    valid_cnt = temp_df[y_cols].notna().sum().sum() if y_cols else len(temp_df)
                    # 만약 시트 이름이 정확히 '기출성적입력'이고 (2) 같은 복사본이 아니면 가중치 부여
                    if s_name_cand == '기출성적입력':
                        valid_cnt += 100
                    if valid_cnt > max_valid_count:
                        max_valid_count = valid_cnt
                        target_sheet = s_name_cand
                except Exception:
                    pass
            df = pd.read_excel(excel_file, sheet_name=target_sheet)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"엑셀 파일 읽기 실패: {str(e)}")

    if df.empty:
        raise HTTPException(status_code=400, detail="업로드한 파일에 데이터가 없습니다.")

    # 컬럼 헤더 정규화
    df.columns = [str(c).strip() for c in df.columns]

    def find_col(candidates):
        for c in df.columns:
            for cand in candidates:
                if cand.lower() == c.lower() or cand in c:
                    return c
        return None

    student_col = find_col(['학생 이름', '학생이름', '학생', '이름', 'student_name'])
    univ_col = find_col(['대학명', '대학', '학교명', '학교', '대학교', 'univ'])
    subj_col = find_col(['구분', '과목', '과목구분', '과목명', 'subject', 'subject_type'])
    memo_col = find_col(['메모', '비고', 'memo'])

    # 🌟 가로형 년도 컬럼 감지 (예: 2020, 2021 ... 2026, 2020년, 20' 등)
    year_cols = []
    for c in df.columns:
        m = re.search(r'(20[12]\d)|\b([12]\d)년|([12]\d)\'', str(c))
        if m:
            if m.group(1):
                yr = int(m.group(1))
            else:
                yr = 2000 + int(m.group(2) or m.group(3))
            if 2018 <= yr <= 2030:
                year_cols.append((c, yr))

    # 1. 가로형(와이드) 년도 컬럼 방식 (2개 이상의 년도 컬럼이 존재하는 경우)
    is_wide_year_format = len(year_cols) >= 2

    inserted_count = 0
    skipped_count = 0
    records = []

    example_kws = ['[작성예시', '작성예시', '[예시', '예시1', '예시2', '예시3', '예시4', '홍길동', '이순신', '강감찬', '유관순', '영/수 분리 채점', '자연계열 수학만', '인문계열은 과목에', '통합/합산 점수']
    track_words = ['자연계열', '인문계열', '자연', '인문', '계열', '전체']

    if is_wide_year_format:
        # 가로형 년도 컬럼 처리
        for _, row in df.iterrows():
            row_str = " ".join([str(v) for v in row.values if pd.notna(v)])
            # 🌟 템플릿의 [작성예시] 관련 행은 행 전체 내용(메모/가이드 등)을 포함하여 DB 저장 시 자동 제외
            if any(kw in row_str for kw in example_kws):
                continue

            raw_s = str(row[student_col]).strip() if student_col and pd.notna(row[student_col]) else ""
            if any(kw in raw_s for kw in example_kws):
                continue

            s_name = raw_s
            # 학생 이름 자리에 '자연계열', '인문' 등 계열 텍스트가 들어가 있는 경우 기본 학생으로 대체
            if not s_name or s_name in ['nan', 'None'] or s_name in track_words:
                s_name = (default_student or "").strip()
            if not s_name:
                skipped_count += 1
                continue

            if any(kw in s_name for kw in example_kws):
                continue

            u_name = str(row[univ_col]).strip() if univ_col and pd.notna(row[univ_col]) else ""
            if not u_name or u_name in ['nan', 'None']:
                u_name = (default_univ or "").strip()
            if not u_name:
                skipped_count += 1
                continue

            # 과목 구분
            raw_subj = str(row[subj_col]).strip() if subj_col and pd.notna(row[subj_col]) else ""
            if ("영" in raw_subj and "수" in raw_subj) or "영수" in raw_subj:
                subj_type = "영+수"
            elif "수" in raw_subj or "자연" in raw_subj or "math" in raw_subj.lower():
                subj_type = "수학"
            else:
                subj_type = "영어"

            memo = str(row[memo_col]).strip() if memo_col and pd.notna(row[memo_col]) else ""
            if memo in ['nan', 'None']:
                memo = ""

            for col_name, yr_val in year_cols:
                val = row[col_name]
                if pd.isna(val) or val is None or str(val).strip() == "" or str(val).strip() in ['-', 'nan', 'None']:
                    continue
                try:
                    num_str = re.sub(r"[^\d.]", "", str(val))
                    if not num_str:
                        continue
                    score = float(num_str)
                except Exception:
                    continue

                curr_u_name = u_name
                # 명지대학교 년도별 세션 정규화: 2024년 이하는 '명지대학교', 2025년 이상은 '명지대학교(오전)'
                if "명지" in curr_u_name:
                    if yr_val <= 2024:
                        curr_u_name = "명지대학교"
                    elif yr_val >= 2025 and curr_u_name == "명지대학교":
                        curr_u_name = "명지대학교(오전)"

                eng_score = score if subj_type == "영어" else None
                math_score = score if subj_type == "수학" else None
                official_avg = get_official_past_exam_avg(curr_u_name, yr_val)
                gap = round(score - official_avg, 2) if official_avg else None
                records.append((s_name, curr_u_name, yr_val, subj_type, score, official_avg, gap, eng_score, math_score, memo))

    else:
        # 2. 기존 단일 행(행별 년도) 방식
        year_col = find_col(['기출 년도', '기출년도', '년도', '연도', '기출연도', 'exam_year', 'year'])
        score_col = find_col(['내 총점', '내총점', '총점', '내점수', '내 점수', '점수', 'score', 'my_score'])
        avg_col = find_col(['평균', '평균점수', 'avg', 'avg_score'])
        eng_col = find_col(['영어점수', '영어 점수', '영어', 'eng_score'])
        math_col = find_col(['수학점수', '수학 점수', '수학', 'math_score'])

        for _, row in df.iterrows():
            s_name = str(row[student_col]).strip() if student_col and pd.notna(row[student_col]) else ""
            if not s_name or s_name in ['nan', 'None']:
                s_name = (default_student or "").strip()
            if not s_name:
                skipped_count += 1
                continue

            # 🌟 템플릿의 [작성예시] 행은 DB 저장 시 자동 제외
            if any(kw in s_name for kw in ['[작성예시', '작성예시', '[예시', '예시1', '예시2', '예시3', '예시4', '홍길동', '이순신', '강감찬', '유관순']):
                continue

            u_name = str(row[univ_col]).strip() if univ_col and pd.notna(row[univ_col]) else ""
            y_val = row[year_col] if year_col and pd.notna(row[year_col]) else None

            if u_name:
                m_year_univ = re.match(r"^(\d{2,4})\s*(.+)$", u_name)
                if m_year_univ:
                    if not y_val or pd.isna(y_val):
                        y_val = m_year_univ.group(1)
                    u_name = m_year_univ.group(2).strip()

            if not u_name or u_name in ['nan', 'None']:
                u_name = (default_univ or "").strip()
            if not u_name:
                skipped_count += 1
                continue

            exam_year = None
            if y_val is not None and not pd.isna(y_val):
                try:
                    y_num = int(float(re.sub(r"[^\d.]", "", str(y_val))))
                    if y_num < 100:
                        exam_year = 2000 + y_num
                    else:
                        exam_year = y_num
                except Exception:
                    pass
            if not exam_year:
                skipped_count += 1
                continue

            curr_u_name = u_name
            if "명지" in curr_u_name:
                if exam_year <= 2024:
                    curr_u_name = "명지대학교"
                elif exam_year >= 2025 and curr_u_name == "명지대학교":
                    curr_u_name = "명지대학교(오전)"

            raw_subj = str(row[subj_col]).strip() if subj_col and pd.notna(row[subj_col]) else ""
            if ("영" in raw_subj and "수" in raw_subj) or "영수" in raw_subj:
                subj_type = "영+수"
            elif "수" in raw_subj or "자연" in raw_subj or "math" in raw_subj.lower():
                subj_type = "수학"
            else:
                subj_type = "영어"

            eng_score = None
            math_score = None
            if eng_col and pd.notna(row[eng_col]):
                try: eng_score = float(re.sub(r"[^\d.]", "", str(row[eng_col])))
                except Exception: pass
            if math_col and pd.notna(row[math_col]):
                try: math_score = float(re.sub(r"[^\d.]", "", str(row[math_col])))
                except Exception: pass

            my_score = None
            if score_col and pd.notna(row[score_col]):
                try: my_score = float(re.sub(r"[^\d.]", "", str(row[score_col])))
                except Exception: pass
            
            if my_score is None:
                if eng_score is not None and math_score is not None:
                    my_score = eng_score + math_score
                elif eng_score is not None:
                    my_score = eng_score
                elif math_score is not None:
                    my_score = math_score
            
            if my_score is None:
                skipped_count += 1
                continue

            avg_score = None
            if avg_col and pd.notna(row[avg_col]):
                try: avg_score = float(re.sub(r"[^\d.]", "", str(row[avg_col])))
                except Exception: pass
            
            if avg_score is None or avg_score <= 0:
                avg_score = get_official_past_exam_avg(curr_u_name, exam_year)

            score_gap = None
            if avg_score is not None and avg_score > 0:
                score_gap = round(my_score - avg_score, 2)

            memo = str(row[memo_col]).strip() if memo_col and pd.notna(row[memo_col]) else ""
            if memo in ['nan', 'None']: memo = ""

            records.append((s_name, curr_u_name, exam_year, subj_type, my_score, avg_score, score_gap, eng_score, math_score, memo))

    if not records:
        raise HTTPException(status_code=400, detail="유효한 기출 성적 행을 찾을 수 없습니다. (학생이름, 기출년도/년도컬럼, 점수 확인 필요)")

    conn = get_db_connection()
    cursor = conn.cursor()
    for r in records:
        cursor.execute("""
            INSERT INTO student_past_exam_scores
            (student_name, univ, exam_year, subject_type, my_score, avg_score, score_gap, eng_score, math_score, memo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                my_score = VALUES(my_score),
                avg_score = VALUES(avg_score),
                score_gap = VALUES(score_gap),
                eng_score = VALUES(eng_score),
                math_score = VALUES(math_score),
                memo = VALUES(memo),
                updated_at = CURRENT_TIMESTAMP;
        """, r)
    conn.commit()
    cursor.close()
    conn.close()

    return {
        "status": "success",
        "message": f"총 {len(records)}건의 기출 성적이 성공적으로 저장되었습니다." + (f" (제외/누락: {skipped_count}건)" if skipped_count > 0 else "")
    }


@app.get("/api/student-past-exams/sample-template")
def download_past_exam_template():
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter

    # 전체 학교 및 세션 목록 (공인영어/토익 전형인 인천대학교, 상명대학교 제외)
    template_universities = [
        # 서성한
        "서강대학교", "성균관대학교", "한양대학교",
        # 중경외시
        "중앙대학교", "경희대학교", "한국외국어대학교(T1 A형)", "한국외국어대학교(T2 B형)", "서울시립대학교",
        # 건동홍
        "건국대학교", "동국대학교", "홍익대학교",
        # 국숭세단
        "국민대학교", "숭실대학교", "세종대학교", "단국대학교(오전)", "단국대학교(오후)",
        # 광명가 (상명대학교 제외)
        "광운대학교", "명지대학교", "명지대학교(오전)", "명지대학교(오후)", "가톨릭대학교",
        # 인가경 (인천대학교 제외)
        "인하대학교", "가천대학교(A형)", "가천대학교(B형)", "경기대학교", "아주대학교",
        # 여대라인
        "이화여자대학교", "숙명여자대학교(A형)", "숙명여자대학교(B형)", "동덕여자대학교",
        "덕성여자대학교(1교시)", "덕성여자대학교(2교시)", "덕성여자대학교(3교시)",
        "서울여자대학교(오전)", "서울여자대학교(오후)",
        # 한성/항공
        "한성대학교", "한국항공대학교"
    ]

    wb = openpyxl.Workbook()

    # 1. 시트 1: 기출성적입력
    ws = wb.active
    ws.title = "기출성적입력"
    ws.views.sheetView[0].showGridLines = True

    headers = [
        "학생 이름", "대학명", "과목 구분 (영어/수학/영+수 중 선택)",
        "2020년", "2021년", "2022년", "2023년", "2024년", "2025년", "2026년", "비고 (계열 및 메모)"
    ]
    ws.append(headers)

    # 4가지 상황별 명확한 작성 예시 행
    examples = [
        ["[작성예시1] 인문계열 학생", "서강대학교", "영어", 75.0, 80.0, 82.5, 78.0, 85.0, 90.0, None, "인문계열은 과목에 '영어' 입력"],
        ["[작성예시2] 자연계열(수학만)", "중앙대학교", "수학", 60.0, 72.5, 75.0, 80.0, 78.0, 85.0, None, "자연계열 수학만 보는 시험은 '수학' 입력"],
        ["[작성예시3] 자연계열(영수합산)", "성균관대학교", "영+수", 140.0, 150.0, 158.0, 162.0, 165.0, None, None, "영어+수학 통합/합산 점수는 '영+수' 또는 '영수' 입력"],
        ["[작성예시4] 자연계열(영수분리)", "한양대학교", "영어", 70.0, 75.0, 80.0, 78.0, 82.0, None, None, "영/수 분리 채점 시 영어 1줄, 수학 1줄 각각 입력 가능"]
    ]
    for ex in examples:
        ws.append(ex)

    # 학생이 작성할 대학별 빈 행들
    for univ in template_universities:
        ws.append(["", univ, "", None, None, None, None, None, None, None, ""])

    # 스타일 서식 적용
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(name="맑은 고딕", size=10, bold=True, color="FFFFFF")
    example_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
    example_font = Font(name="맑은 고딕", size=10, bold=False, color="92400E")
    regular_font = Font(name="맑은 고딕", size=10, bold=False, color="0F172A")
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )

    total_rows = 1 + len(examples) + len(template_universities)
    for row_idx in range(1, total_rows + 1):
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = thin_border
            if row_idx == 1:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            elif 2 <= row_idx <= 1 + len(examples):
                cell.fill = example_fill
                cell.font = example_font
                cell.alignment = Alignment(horizontal="center" if col_idx in [1, 2, 3] else ("left" if col_idx == 11 else "right"), vertical="center")
            else:
                cell.font = regular_font
                cell.alignment = Alignment(horizontal="center" if col_idx in [1, 2, 3] else ("left" if col_idx == 11 else "right"), vertical="center")

    # 과목 구분 드롭다운 유효성 검사 (영어, 수학, 영+수)
    dv = DataValidation(type="list", formula1='"영어,수학,영+수"', allow_blank=True)
    dv.error = "목록에서 영어, 수학, 영+수 중 하나를 선택해 주세요."
    dv.errorTitle = "잘못된 과목 구분"
    dv.prompt = "영어(인문), 수학(자연), 영+수(자연합산) 중 선택"
    dv.promptTitle = "과목 구분 선택"
    ws.add_data_validation(dv)
    dv.add(f"C2:C{total_rows}")

    # 컬럼 너비 설정
    col_widths = {
        1: 24, # 학생 이름
        2: 24, # 대학명
        3: 34, # 과목 구분
        4: 11, 5: 11, 6: 11, 7: 11, 8: 11, 9: 11, 10: 11, # 년도들
        11: 42 # 비고
    }
    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.row_dimensions[1].height = 26

    # 2. 시트 2: 작성방법_안내
    guide_ws = wb.create_sheet(title="작성방법_안내")
    guide_ws.views.sheetView[0].showGridLines = True
    guide_lines = [
        ["편입학 기출고사 성적표 엑셀 양식 작성 가이드"],
        [""],
        ["1. 과목 구분 작성 안내 (중요!)"],
        ["  • 인문계열 지원자: '과목 구분'에 '영어' 를 입력하고 각 년도별 100점 만점 환산 점수를 적어주세요."],
        ["  • 자연계열 지원자 (수학만 반영 대학): '과목 구분'에 '수학' 을 입력하고 점수를 적어주세요. (예: 중앙대 자연, 세종대 자연 등)"],
        ["  • 자연계열 지원자 (영어+수학 동시/합산 대학): '과목 구분'에 '영+수' 또는 '영수' 를 입력하고 두 과목 합산 점수를 적어주세요. (예: 성균관대, 건국대, 숭실대 등)"],
        ["  • 자연계열 지원자 (영어/수학 별도 채점 대학): 학교 행을 2줄로 나누어 한 줄은 '영어', 한 줄은 '수학'으로 각각 적으셔도 정상 등록됩니다."],
        [""],
        ["2. 점수 및 년도 입력"],
        ["  • 응시하지 않은 년도는 그냥 빈칸으로 남겨두시면 됩니다."],
        ["  • 점수는 소수점 1자리(예: 77.5)까지 입력 가능합니다."],
        [""],
        ["3. 제외 대학 안내"],
        ["  • 인천대학교, 상명대학교는 공인영어(토익) 100% 반영 전형이므로 본 편입 필기고사 기출 양식에서 제외되었습니다."],
        [""],
        ["4. 엑셀 업로드 안내"],
        ["  • 작성을 완료하신 후 상단의 노란색 [작성예시] 행들은 지우지 않고 그대로 업로드하셔도 시스템에서 자동으로 제외 처리됩니다."]
    ]
    for row in guide_lines:
        guide_ws.append(row)

    guide_ws.column_dimensions['A'].width = 100
    guide_ws.cell(row=1, column=1).font = Font(name="맑은 고딕", size=14, bold=True, color="1E3A8A")
    guide_ws.cell(row=3, column=1).font = Font(name="맑은 고딕", size=11, bold=True, color="0F172A")
    guide_ws.cell(row=9, column=1).font = Font(name="맑은 고딕", size=11, bold=True, color="0F172A")
    guide_ws.cell(row=13, column=1).font = Font(name="맑은 고딕", size=11, bold=True, color="0F172A")
    guide_ws.cell(row=16, column=1).font = Font(name="맑은 고딕", size=11, bold=True, color="0F172A")

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=past_exam_all_years_template.xlsx"}
    )


# 8. 지원 현황: 실제 응시한 월들의 성적 기반 지난 합격생 진학 대학 매칭 API
PAST_ADMISSIONS_CACHE = None

def get_cached_past_admissions():
    global PAST_ADMISSIONS_CACHE
    if PAST_ADMISSIONS_CACHE is not None:
        return PAST_ADMISSIONS_CACHE

    conn = get_db_connection()
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("""
            SELECT year, student_name, month, total_score, math_total, department, univ, major
            FROM peer_data
            WHERE year < 2026 
              AND univ != '' AND univ IS NOT NULL AND univ NOT IN ('학교모름', '미기재', '기타')
              AND major != '' AND major IS NOT NULL AND major NOT IN ('None', 'nan', '미기재')
            ORDER BY year DESC, student_name ASC, month ASC
        """)
        rows = cursor.fetchall()

        # 학생별 구조화
        from collections import defaultdict
        students_map = defaultdict(lambda: {
            'univ': '',
            'major': '',
            'is_natural': False,
            'apply_type': '일반',
            'scores': {}
        })

        for r in rows:
            key = (r['year'], r['student_name'])
            stu = students_map[key]
            stu['univ'] = r['univ']
            stu['major'] = r['major']

            dept = str(r.get('department') or '')
            if '자연' in dept:
                stu['is_natural'] = True
            if '학사' in dept:
                stu['apply_type'] = '학사'
            elif '일반' in dept and stu['apply_type'] != '학사':
                stu['apply_type'] = '일반'

            m = r.get('month')
            if not m:
                continue

            raw_e = r.get('total_score')
            e_val = None
            if raw_e is not None and str(raw_e).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_e)
                    if num > 0:
                        e_val = num
                except ValueError:
                    pass

            raw_m = r.get('math_total')
            m_val = None
            if raw_m is not None and str(raw_m).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_m)
                    if num > 0:
                        m_val = num
                        stu['is_natural'] = True
                except ValueError:
                    pass

            if e_val is not None or m_val is not None:
                stu['scores'][int(m)] = {'eng': e_val, 'math': m_val}

        PAST_ADMISSIONS_CACHE = students_map
        return students_map
    finally:
        conn.close()


@app.get("/api/similar-senior-destinations")
def get_similar_senior_destinations(student_name: str):
    conn = get_db_connection()
    try:
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 1. 대상 2026 학생의 월별 성적 및 계열 판정
        cursor.execute("""
            SELECT month, total_score, math_total, department
            FROM peer_data
            WHERE year = 2026 AND student_name = %s
            ORDER BY month ASC
        """, (student_name,))
        rows = cursor.fetchall()

        target_month_scores = {}
        has_math = False
        is_dept_natural = False

        for r in rows:
            m = r.get("month")
            dept = str(r.get("department") or "")
            if "자연" in dept:
                is_dept_natural = True

            raw_e = r.get("total_score")
            e_val = None
            if raw_e is not None and str(raw_e).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_e)
                    if num > 0:
                        e_val = num
                except ValueError:
                    pass

            raw_m = r.get("math_total")
            m_val = None
            if raw_m is not None and str(raw_m).strip() not in ['', 'None', 'nan', 'null', '-']:
                try:
                    num = float(raw_m)
                    if num > 0:
                        m_val = num
                        has_math = True
                except ValueError:
                    pass

            if m and (e_val is not None or m_val is not None):
                target_month_scores[int(m)] = {"eng": e_val, "math": m_val}

        is_natural = is_dept_natural or has_math
        if not is_natural:
            is_natural = check_student_is_natural(student_name, conn)

        target_months = set(target_month_scores.keys())

        if not target_months:
            # 🌟 모의고사 미응시 학생도 계열(자연/인문)에 맞춘 지난 합격생 대표 진학 대학 제공
            past_students = get_cached_past_admissions()
            fallback_seniors = []
            seen = set()
            from collections import defaultdict
            by_year = defaultdict(list)
            for (year, name), info in past_students.items():
                if info["is_natural"] == is_natural:
                    by_year[year].append((name, info))

            for y in sorted(by_year.keys(), reverse=True):
                for name, info in by_year[y]:
                    key = f"{info['univ']}_{info['major']}"
                    if key not in seen:
                        seen.add(key)
                        p_scores = info["scores"]
                        p_eng_list = [v["eng"] for v in p_scores.values() if v["eng"] is not None]
                        p_math_list = [v["math"] for v in p_scores.values() if v["math"] is not None]
                        fallback_seniors.append({
                            "student_name": name,
                            "senior_name": name,
                            "year": year,
                            "apply_type": info.get("apply_type", "일반"),
                            "univ": info["univ"],
                            "major": info["major"],
                            "test_count": len(p_scores),
                            "overlap_count": 0,
                            "avg_eng": round(sum(p_eng_list) / len(p_eng_list), 1) if p_eng_list else None,
                            "avg_math": round(sum(p_math_list) / len(p_math_list), 1) if p_math_list else None,
                            "distance": 0.0
                        })
                        if len(fallback_seniors) >= 10:
                            break
                if len(fallback_seniors) >= 10:
                    break

            return {
                "status": "success",
                "student_name": student_name,
                "target": {
                    "test_count": 0,
                    "tested_months": [],
                    "avg_eng": None,
                    "avg_math": None,
                    "is_natural": is_natural
                },
                "similar_seniors": fallback_seniors,
                "is_fallback": True
            }

        # 대상 학생 평균 점수 집계
        t_eng_list = [v["eng"] for v in target_month_scores.values() if v["eng"] is not None]
        t_math_list = [v["math"] for v in target_month_scores.values() if v["math"] is not None]
        avg_target_eng = round(sum(t_eng_list) / len(t_eng_list), 1) if t_eng_list else None
        avg_target_math = round(sum(t_math_list) / len(t_math_list), 1) if t_math_list else None

        # 2. 과거 합격생 캐시 로드 & 계열 100% 일치 필터링
        past_students = get_cached_past_admissions()
        matched = []

        for (year, name), info in past_students.items():
            # 학생이 자연계열이면 자연계열 지난 합격생만, 인문계열이면 인문계열 지난 합격생만!
            if info["is_natural"] != is_natural:
                continue

            p_scores = info["scores"]
            p_months = set(p_scores.keys())
            if not p_months:
                continue

            overlap_months = target_months.intersection(p_months)
            if not overlap_months:
                continue

            # 응시한 월별 1:1 점수 차이 계산
            sum_diff = 0.0
            for m in overlap_months:
                t_score = target_month_scores[m]
                p_score = p_scores[m]

                # 영어 점수 차이
                if t_score["eng"] is not None and p_score["eng"] is not None:
                    sum_diff += abs(t_score["eng"] - p_score["eng"]) * 1.0
                elif t_score["eng"] is not None or p_score["eng"] is not None:
                    sum_diff += 15.0

                # 수학 점수 차이 (자연계열인 경우)
                if is_natural:
                    if t_score["math"] is not None and p_score["math"] is not None:
                        sum_diff += abs(t_score["math"] - p_score["math"]) * 1.0
                    elif t_score["math"] is not None or p_score["math"] is not None:
                        sum_diff += 20.0

            # 결시 월 페널티 완화 (2020~2023년도는 연간 모의고사 시행 횟수가 적어 과도한 페널티로 배제되던 현상 방지)
            missing_months = len(target_months - overlap_months)
            cnt_diff = abs(len(p_months) - len(target_months))

            avg_overlap_diff = sum_diff / len(overlap_months)
            total_dist = avg_overlap_diff + (missing_months * 1.5) + (cnt_diff * 0.4)

            # 해당 과거 합격생의 전체 평균 점수
            p_eng_list = [v["eng"] for v in p_scores.values() if v["eng"] is not None]
            p_math_list = [v["math"] for v in p_scores.values() if v["math"] is not None]
            avg_p_eng = round(sum(p_eng_list) / len(p_eng_list), 1) if p_eng_list else None
            avg_p_math = round(sum(p_math_list) / len(p_math_list), 1) if p_math_list else None

            matched.append({
                "student_name": name,
                "senior_name": name,  # 호환성 유지
                "year": year,
                "apply_type": info.get("apply_type", "일반"),
                "univ": info["univ"],
                "major": info["major"],
                "test_count": len(p_months),
                "overlap_count": len(overlap_months),
                "avg_eng": avg_p_eng,
                "avg_math": avg_p_math,
                "distance": round(total_dist, 2)
            })

        matched.sort(key=lambda x: x["distance"])

        # 🌟 특정 연도(24~25년도) 쏠림 방지: 연도별 라운드로빈 균등 배분 (2020~2025 전 연도 골고루 반영)
        from collections import defaultdict
        by_year = defaultdict(list)
        for item in matched:
            by_year[item["year"]].append(item)

        unique_destinations = []
        seen = set()

        # 라운드로빈 방식으로 2025부터 2020까지 연도별 최유사 합격생 순차 선발
        available_years = sorted(by_year.keys(), reverse=True)
        for _ in range(3):
            for y in available_years:
                for cand in by_year[y]:
                    key = f"{cand['univ']}_{cand['major']}"
                    if key not in seen:
                        seen.add(key)
                        unique_destinations.append(cand)
                        break
                if len(unique_destinations) >= 10:
                    break
            if len(unique_destinations) >= 10:
                break

        # 혹시 10개가 안 채워졌을 경우 전체 거리 순으로 보충
        if len(unique_destinations) < 10:
            for item in matched:
                key = f"{item['univ']}_{item['major']}"
                if key not in seen:
                    seen.add(key)
                    unique_destinations.append(item)
                if len(unique_destinations) >= 10:
                    break

        # 최종 가독성을 위해 유사도(distance) 순으로 정렬
        unique_destinations.sort(key=lambda x: x["distance"])

        return {
            "status": "success",
            "student_name": student_name,
            "target": {
                "test_count": len(target_months),
                "tested_months": sorted(list(target_months)),
                "avg_eng": avg_target_eng,
                "avg_math": avg_target_math,
                "is_natural": is_natural
            },
            "similar_seniors": unique_destinations
        }
    except Exception as e:
        print("similar_senior_destinations 에러:", e)
        return {"status": "error", "message": str(e), "similar_seniors": []}
    finally:
        conn.close()


# =====================================================================
# 🔐 관리자 전용 타학원 배치참고표 (학교·계열·일반/학사별 학과 순위) API
# =====================================================================
_PLACEMENT_TABLE_ENSURED = False
_PLACEMENT_LOCK = threading.Lock()
PLACEMENT_RANKS_CACHE = {}


def ensure_placement_reference_table(cursor):
    global _PLACEMENT_TABLE_ENSURED
    if _PLACEMENT_TABLE_ENSURED:
        return
    with _PLACEMENT_LOCK:
        if _PLACEMENT_TABLE_ENSURED:
            return
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS placement_reference_ranks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                univ VARCHAR(100) NOT NULL,
                dept VARCHAR(50) NOT NULL,
                apply_type VARCHAR(20) NOT NULL DEFAULT '일반',
                major VARCHAR(150) NOT NULL,
                tier_group VARCHAR(100) DEFAULT '',
                rank_order INT NOT NULL,
                score_band VARCHAR(100) DEFAULT '',
                note VARCHAR(255) DEFAULT '',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY uniq_place_rank_v2 (univ, dept, apply_type, major)
            ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
        """)
        cursor.execute("SHOW COLUMNS FROM placement_reference_ranks LIKE 'apply_type';")
        if not cursor.fetchone():
            cursor.execute(
                "ALTER TABLE placement_reference_ranks ADD COLUMN apply_type VARCHAR(20) NOT NULL DEFAULT '일반' AFTER dept;"
            )
            try:
                cursor.execute("ALTER TABLE placement_reference_ranks DROP INDEX uniq_place_rank;")
            except Exception:
                pass
            cursor.execute(
                "ALTER TABLE placement_reference_ranks ADD UNIQUE KEY uniq_place_rank_v2 (univ, dept, apply_type, major);"
            )
        _PLACEMENT_TABLE_ENSURED = True


def _normalize_placement_dept(raw: str) -> str:
    s = (raw or "").strip()
    if "자연" in s or "이공" in s:
        return "자연"
    if "인문" in s or "상경" in s or "사회" in s:
        return "인문"
    return s


def _normalize_placement_apply_type(raw: str) -> str:
    s = (raw or "").strip()
    if "학사" in s:
        return "학사"
    return "일반"


_PLACEMENT_UNIV_MAP = {
    "가천대": "가천대학교",
    "가톨릭대": "가톨릭대학교",
    "건국대": "건국대학교(서울)",
    "경기대": "경기대학교",
    "경희대": "경희대학교",
    "광운대": "광운대학교",
    "국민대": "국민대학교",
    "단국대(죽전)": "단국대학교(죽전)",
    "단국대(천안)": "단국대학교(천안)",
    "덕성여대": "덕성여자대학교",
    "동국대": "동국대학교",
    "동덕여대": "동덕여자대학교",
    "명지대": "명지대학교",
    "삼육대": "삼육대학교",
    "상명대": "상명대학교(서울)",
    "서강대": "서강대학교",
    "서울시립대": "서울시립대학교",
    "서울여대": "서울여자대학교",
    "성균관대": "성균관대학교",
    "세종대": "세종대학교",
    "수원대": "수원대학교",
    "숙명여대": "숙명여자대학교",
    "숭실대": "숭실대학교",
    "아주대": "아주대학교",
    "이화여대": "이화여자대학교",
    "인천대": "인천대학교",
    "인하대": "인하대학교",
    "중앙대": "중앙대학교(서울)",
    "한국공학대": "한국공학대학교",
    "한국외대(글)": "한국외국어대학교(글로벌)",
    "한국외대(서)": "한국외국어대학교(서울)",
    "한국항공대": "한국항공대학교",
    "한성대": "한성대학교",
    "한양대": "한양대학교(서울)",
    "한양대(에리카)": "한양대학교(ERICA)",
    "한양대(ERICA)": "한양대학교(ERICA)",
    "홍익대": "홍익대학교(서울)",
    "홍익대(세종)": "홍익대학교(세종)",
}

_HUFS_GLOBAL_TOKENS = {
    "철학", "사학", "언어인지과학", "폴란드", "루마니아", "체코슬로바키아",
    "헝가리", "세르비아크로아티아", "그리스불가리", "중앙아시아", "아프리카",
    "우크라이나", "한국", "Global Business", "국제금융", "융합인재",
    "디지털콘텐츠", "투어리즘&웰니스", "글로벌스포츠산업", "Finance&AI",
}


def _split_placement_majors(raw: str) -> List[str]:
    s = str(raw or "").strip()
    if not s:
        return []
    s = (
        s.replace("Social Science&AI", "Social_Science&AI")
        .replace("Global Business", "Global_Business")
        .replace("Language & AI", "Language_&_AI")
    )
    parts = [p.replace("_", " ").strip() for p in re.split(r"[\s,]+", s) if p.strip()]
    return parts or [str(raw).strip()]


def _canonicalize_placement_univ(univ_raw: str, tokens: List[str]) -> str:
    u = (univ_raw or "").strip()
    if u == "한국외대":
        is_global = any(tok in _HUFS_GLOBAL_TOKENS for tok in tokens)
        return "한국외국어대학교(글로벌)" if is_global else "한국외국어대학교(서울)"
    if u in _PLACEMENT_UNIV_MAP:
        return _PLACEMENT_UNIV_MAP[u]
    if u.endswith("여대"):
        return u[:-2] + "여자대학교"
    if u.endswith("대") and not u.endswith("여대"):
        return u + "학교"
    return u


class PlacementRankItem(BaseModel):
    univ: str
    dept: str  # '인문' | '자연'
    apply_type: Optional[str] = "일반"  # '일반' | '학사'
    major: str
    rank_order: int
    tier_group: Optional[str] = ""
    score_band: Optional[str] = ""
    note: Optional[str] = ""


class PlacementRankBatchRequest(BaseModel):
    items: List[PlacementRankItem]
    replace_all: Optional[bool] = False


@app.get("/api/placement-ranks")
def get_placement_ranks(
    univ: Optional[str] = None,
    dept: Optional[str] = None,
    apply_type: Optional[str] = None
):
    cache_key = (
        univ.strip() if univ else None,
        _normalize_placement_dept(dept) if dept else None,
        _normalize_placement_apply_type(apply_type) if apply_type else None,
    )
    if cache_key in PLACEMENT_RANKS_CACHE:
        return PLACEMENT_RANKS_CACHE[cache_key]

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        ensure_placement_reference_table(cursor)
        sql = """
            SELECT id, univ, dept, apply_type, major, tier_group, rank_order, score_band, note, updated_at
            FROM placement_reference_ranks
            WHERE 1=1
        """
        params = []
        if cache_key[0]:
            sql += " AND univ = %s"
            params.append(cache_key[0])
        if cache_key[1]:
            sql += " AND dept = %s"
            params.append(cache_key[1])
        if cache_key[2]:
            sql += " AND apply_type = %s"
            params.append(cache_key[2])
        sql += " ORDER BY univ ASC, dept ASC, apply_type ASC, rank_order ASC, id ASC;"
        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall()
        items = []
        for r in rows:
            items.append({
                "id": r["id"],
                "univ": r["univ"],
                "dept": r["dept"],
                "apply_type": r.get("apply_type") or "일반",
                "major": r["major"],
                "tier_group": r.get("tier_group") or "",
                "rank_order": int(r["rank_order"]),
                "score_band": r.get("score_band") or "",
                "note": r.get("note") or "",
                "updated_at": str(r["updated_at"]) if r.get("updated_at") else None
            })
        res_payload = {"status": "success", "items": items}
        PLACEMENT_RANKS_CACHE[cache_key] = res_payload
        return res_payload
    finally:
        cursor.close()
        conn.close()


@app.post("/api/placement-ranks/batch")
def save_placement_ranks_batch(data: PlacementRankBatchRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        ensure_placement_reference_table(cursor)
        if data.replace_all:
            cursor.execute("DELETE FROM placement_reference_ranks;")

        rows_to_save = []
        for item in data.items:
            univ = (item.univ or "").strip()
            dept = _normalize_placement_dept(item.dept)
            apply_type = _normalize_placement_apply_type(item.apply_type or "일반")
            major = (item.major or "").strip()
            if not univ or not dept or not major:
                continue
            rank_order = int(item.rank_order)
            if rank_order < 1:
                raise HTTPException(status_code=400, detail=f"순위는 1 이상이어야 합니다: {univ} {major}")
            rows_to_save.append((
                univ,
                dept,
                apply_type,
                major,
                (item.tier_group or "").strip()[:100],
                rank_order,
                (item.score_band or "").strip()[:100],
                (item.note or "").strip()[:255]
            ))

        if rows_to_save:
            cursor.executemany("""
                INSERT INTO placement_reference_ranks
                (univ, dept, apply_type, major, tier_group, rank_order, score_band, note)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    tier_group = VALUES(tier_group),
                    rank_order = VALUES(rank_order),
                    score_band = VALUES(score_band),
                    note = VALUES(note),
                    updated_at = CURRENT_TIMESTAMP;
            """, rows_to_save)

        conn.commit()
        PLACEMENT_RANKS_CACHE.clear()
        return {
            "status": "success",
            "message": f"배치참고표 {len(rows_to_save)}건이 저장되었습니다.",
            "saved_count": len(rows_to_save)
        }
    finally:
        cursor.close()
        conn.close()


@app.get("/api/placement-ranks/sample-template")
def download_placement_rank_template():
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "배치참고표_입력양식"
    headers = ["대학", "계열", "구분", "학과명", "순위", "비고"]
    ws.append(headers)

    header_fill = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1")
    )
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    samples = [
        ["서강대학교", "인문", "일반", "경영학부", 1, "예시 행(삭제 후 입력하세요)"],
        ["서강대학교", "인문", "일반", "경제학과", 2, ""],
        ["서강대학교", "인문", "학사", "경제학과", 1, "일반과 학사 순위가 다른 경우 별도 입력"],
        ["서강대학교", "인문", "학사", "경영학부", 2, ""],
        ["서강대학교", "자연", "일반", "컴퓨터공학과", 1, ""],
        ["서강대학교", "자연", "학사", "전자공학과", 1, ""],
    ]
    for row_data in samples:
        ws.append(row_data)

    widths = [18, 10, 10, 26, 10, 32]
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(idx)].width = w

    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return StreamingResponse(
        out,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=placement_reference_template.xlsx"}
    )


@app.post("/api/placement-ranks/upload-excel")
async def upload_placement_ranks_excel(
    file: UploadFile = File(...),
    default_dept: Optional[str] = Form(""),
    default_apply_type: Optional[str] = Form(""),
    replace_all: bool = Form(False)
):
    content = await file.read()
    filename = (file.filename or "").lower()

    sheets_map = {}
    if filename.endswith(".csv"):
        try:
            sheets_map["CSV"] = pd.read_csv(io.BytesIO(content), encoding="utf-8", header=None)
        except UnicodeDecodeError:
            sheets_map["CSV"] = pd.read_csv(io.BytesIO(content), encoding="cp949", header=None)
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        sheets_map = pd.read_excel(io.BytesIO(content), sheet_name=None, header=None)
    else:
        raise HTTPException(status_code=400, detail="지원하지 않는 파일 형식입니다. (.xlsx, .xls, .csv)")

    def find_col(cols, candidates):
        clean_map = {str(c).strip().lower(): idx for idx, c in enumerate(cols)}
        for cand in candidates:
            if cand.lower() in clean_map:
                return clean_map[cand.lower()]
        for idx, c in enumerate(cols):
            c_low = str(c).strip().lower()
            if any(cand.lower() in c_low for cand in candidates):
                return idx
        return None

    parsed_items = []
    seen_keys = set()

    for sheet_name, raw_df in sheets_map.items():
        if raw_df is None or raw_df.empty:
            continue
        raw_df = raw_df.dropna(how="all").reset_index(drop=True)
        if raw_df.empty:
            continue

        # 첫 10행 내에서 실제 헤더 행 자동 탐색 (Row 1 또는 Row 4 등 대응)
        header_idx = None
        col_univ = col_dept = col_type = col_major = col_rank = col_note = None
        for r_idx in range(min(12, len(raw_df))):
            row_vals = [str(v).strip() if pd.notna(v) else "" for v in raw_df.iloc[r_idx].tolist()]
            cu = find_col(row_vals, ["대학명", "대학", "학교명", "학교", "univ"])
            cm = find_col(row_vals, ["학과명", "학과", "모집단위", "전공", "major"])
            if cu is not None and cm is not None:
                header_idx = r_idx
                col_univ = cu
                col_major = cm
                col_dept = find_col(row_vals, ["계열", "트랙", "dept"])
                col_type = find_col(row_vals, ["구분", "전형", "지원구분", "모집구분", "apply_type"])
                col_rank = find_col(row_vals, ["순위", "등수", "배치순위", "서열", "rank_order", "rank"])
                col_note = find_col(row_vals, ["참고점수", "점수대", "비고", "메모", "score_band", "note"])
                break

        if header_idx is None:
            continue

        data_df = raw_df.iloc[header_idx + 1:].reset_index(drop=True)
        s_name = str(sheet_name)
        sheet_dept = "자연" if "자연" in s_name else ("인문" if "인문" in s_name else "")
        sheet_type = "학사" if "학사" in s_name else ("일반" if "일반" in s_name else "")
        major_header_txt = str(raw_df.iloc[header_idx, col_major] or "")
        is_pdf_grouped_row = (col_rank is None) or ("pdf" in major_header_txt.lower()) or ("원문" in major_header_txt)

        seq_counters = {}

        for _, row in data_df.iterrows():
            vals = row.tolist()
            univ_raw = str(vals[col_univ]).strip() if pd.notna(vals[col_univ]) else ""
            major_raw = str(vals[col_major]).strip() if pd.notna(vals[col_major]) else ""
            if not univ_raw or not major_raw or univ_raw.lower() == "nan" or major_raw.lower() == "nan":
                continue

            raw_dept = str(vals[col_dept]).strip() if (col_dept is not None and pd.notna(vals[col_dept])) else ""
            if raw_dept.lower() == "nan":
                raw_dept = ""
            dept_val = _normalize_placement_dept(raw_dept or default_dept or sheet_dept or "인문")

            raw_type = str(vals[col_type]).strip() if (col_type is not None and pd.notna(vals[col_type])) else ""
            if raw_type.lower() == "nan":
                raw_type = ""
            type_val = _normalize_placement_apply_type(raw_type or default_apply_type or sheet_type or "일반")

            if is_pdf_grouped_row:
                tokens = _split_placement_majors(major_raw)
            else:
                tokens = [major_raw]

            univ_val = _canonicalize_placement_univ(univ_raw, tokens)

            rank_num = None
            if col_rank is not None and pd.notna(vals[col_rank]):
                rank_digits = re.sub(r"[^0-9]", "", str(vals[col_rank]).split(".")[0])
                if rank_digits:
                    rank_num = int(rank_digits)

            if rank_num is None or rank_num < 1:
                seq_key = (univ_val, dept_val, type_val)
                seq_counters[seq_key] = seq_counters.get(seq_key, 0) + 1
                rank_num = seq_counters[seq_key]

            note_val = str(vals[col_note]).strip() if (col_note is not None and pd.notna(vals[col_note])) else ""
            if note_val.lower() == "nan":
                note_val = ""

            for tok in tokens:
                uniq_key = (univ_val, dept_val, type_val, tok)
                if uniq_key in seen_keys:
                    continue
                seen_keys.add(uniq_key)
                parsed_items.append({
                    "univ": univ_val,
                    "dept": dept_val,
                    "apply_type": type_val,
                    "major": tok,
                    "rank_order": rank_num,
                    "note": note_val[:255]
                })

    if not parsed_items:
        raise HTTPException(
            status_code=400,
            detail="엑셀에서 유효한 배치참고표 행을 찾지 못했습니다. 필수 컬럼(대학명, 학과명)을 확인해 주세요."
        )

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        ensure_placement_reference_table(cursor)
        if replace_all:
            cursor.execute("DELETE FROM placement_reference_ranks;")

        rows_to_insert = [
            (
                item["univ"],
                item["dept"],
                item["apply_type"],
                item["major"],
                "",
                item["rank_order"],
                "",
                item["note"]
            )
            for item in parsed_items
        ]
        cursor.executemany("""
            INSERT INTO placement_reference_ranks
            (univ, dept, apply_type, major, tier_group, rank_order, score_band, note)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                rank_order = VALUES(rank_order),
                note = VALUES(note),
                updated_at = CURRENT_TIMESTAMP;
        """, rows_to_insert)

        conn.commit()
        PLACEMENT_RANKS_CACHE.clear()
        return {
            "status": "success",
            "message": f"엑셀에서 배치참고표 {len(rows_to_insert)}건(일반/학사 분리)이 DB에 저장되었습니다.",
            "saved_count": len(rows_to_insert)
        }
    finally:
        cursor.close()
        conn.close()


@app.delete("/api/placement-ranks/{item_id}")
def delete_placement_rank_item(item_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        ensure_placement_reference_table(cursor)
        cursor.execute("DELETE FROM placement_reference_ranks WHERE id = %s;", (item_id,))
        conn.commit()
        PLACEMENT_RANKS_CACHE.clear()
        return {"status": "success"}
    finally:
        cursor.close()
        conn.close()


def _background_warmup():
    try:
        ensure_application_tables()
    except Exception as e:
        print(f"테이블 점검 알림: {e}")
    try:
        get_quota_univ_list()
        get_quota_univ_status()
        get_placement_ranks()
    except Exception as e:
        print(f"백그라운드 워밍업 알림: {e}")


@app.on_event("startup")
def on_startup_warmup():
    threading.Thread(target=_background_warmup, daemon=True).start()


@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)