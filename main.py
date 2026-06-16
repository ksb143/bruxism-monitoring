import os
import sqlite3
import random
import asyncio
from datetime import datetime
from fastapi import FastAPI,  File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. 파일 저장 폴더 세팅
os.makedirs('uploads', exist_ok=True)

# 2. 데이터베이스 세팅
# bruxism.db 파일이 없으면 자동으로 생성되고, 있으면 기존 파일을 사용
conn = sqlite3.connect('bruxism.db', check_same_thread=False)
cursor = conn.cursor()

# records 이름의 표를 생성 (이미 존재하면 생성하지 않음)
# 컬럼: id(고유번호), filename(파일명), upload_time(업로드 시간)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        upload_time TEXT,
        bruxism_count INTEGER,
        file_size_mb REAL
    )
""")
conn.commit()

# 가짜 AI 분석 함수
async def anlyze_audio_dummy(filename: str):
    print(f"[{filename}] AI 분석 시작...")

    await asyncio.sleep(2)  # AI 분석 시뮬레이션 (2초 대기) 

    result_count = random.randint(0, 20)  # 무작위로 가짜 이갈이 횟수 생성
    return result_count


# 루트 엔드포인트
@app.get("/")
def read_root():
    return {"message": "Hello, Bruxism App is running!"}

# 파일 업로드 엔드포인트
@app.post("/upload/")
async def upload_audio(file: UploadFile = File(...)):
    # 파일 물리적으로 저장
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    # 파일 크기 계산 (MB 단위)
    file_size_bytes = os.path.getsize(file_path)
    file_size_mb = round(file_size_bytes / (1024 * 1024), 2)

    # AI 분석 함수 호출
    detected_count = await anlyze_audio_dummy(file.filename)

    # 데이터베이스에 업로드 기록 저장
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 표에 파일명과 업로드 시간 저장
    cursor.execute(
        "INSERT INTO records (filename, upload_time, bruxism_count, file_size_mb) VALUES (?, ?, ?, ?)", 
        (file.filename, now, detected_count, file_size_mb)
    )
    conn.commit()

    # 클라이언트에게 성공 메세지 전송
    return {
        "filename": file.filename,
        "status": "success",
        "bruxism_count": detected_count,
        "file_size_mb": file_size_mb,
        "message": f"분석 완료! 이갈이 횟수가 {detected_count}회로 감지되었습니다."
    }

@app.get("/records/")
def get_all_records():
    # 데이터베이스에서 모든 기록 찾기
    cursor.execute("SELECT * FROM records")

    # 찾아온 기록 전부 가져오기
    rows = cursor.fetchall()

    # 기록을 JSON 형태로 변환
    result_list = []
    for row in rows:
        result_list.append({
            "id": row[0],
            "filename": row[1],
            "upload_time": row[2],
            "bruxism_count": row[3],
            "file_size_mb": row[4]
        })

    return {"total_count": len(result_list), "records": result_list}

@app.delete("/records/{record_id}")
def delete_record(record_id: int):
    cursor.execute("SELECT filename FROM records WHERE id = ?", (record_id,))
    row = cursor.fetchone()

    if row:
        filename = row[0]
        file_path = f"uploads/{filename}"

        if os.path.exists(file_path):
            os.remove(file_path)

        cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
        conn.commit()

        return {"status": "success", "message": "기록과 실제 파일이 완벽하게 삭제되었습니다! 🧹"}
    else:
        return {"status": "error", "message": "해당 기록이 존재하지 않습니다."}
                

