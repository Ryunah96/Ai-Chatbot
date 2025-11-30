import sqlite3

# SQLite 데이터베이스 연결
conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

try:
    # session_id 컬럼 추가
    cursor.execute("ALTER TABLE ssafyapp_chathistory ADD COLUMN session_id VARCHAR(100) DEFAULT 'default'")
    conn.commit()
    print("✅ session_id 컬럼이 성공적으로 추가되었습니다!")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("⚠️ session_id 컬럼이 이미 존재합니다.")
    else:
        print(f"❌ 오류 발생: {e}")
finally:
    conn.close()
