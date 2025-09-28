import mysql.connector

# กำหนดค่าการเชื่อมต่อ (ปรับตาม XAMPP ของคุณ)
DB_CONFIG = {
    "host": "localhost",
    "user": "root",        # ปกติของ XAMPP จะเป็น root
    "password": "",        # ถ้าไม่ได้ตั้งรหัส ให้ปล่อยว่าง
    "database": "parkingdb"
}

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    if conn.is_connected():
        print("✅ เชื่อมต่อ MySQL ผ่าน XAMPP สำเร็จ!")

        # สร้าง cursor
        cur = conn.cursor()

        # สร้างตารางทดสอบ (ถ้ายังไม่มี)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INT AUTO_INCREMENT PRIMARY KEY,
                message VARCHAR(100)
            )
        """)

        # insert ข้อความ
        cur.execute("INSERT INTO test_table (message) VALUES ('Hello from Python')")
        conn.commit()

        # ดึงข้อมูลกลับมา
        cur.execute("SELECT * FROM test_table")
        rows = cur.fetchall()
        print("📌 Data in test_table:", rows)

        cur.close()
    conn.close()

except Exception as e:
    print("❌ เกิดข้อผิดพลาด:", e)
