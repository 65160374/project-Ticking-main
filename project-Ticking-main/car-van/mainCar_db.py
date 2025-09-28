# mainCar_db.py
import cv2
import pickle
import cvzone
import numpy as np
import mysql.connector
from datetime import datetime

# ====== CONFIG ======
DB_CONFIG = {
    "host": "localhost",
    "user": "root",        # ของ XAMPP ปกติจะใช้ root
    "password": "",        # ค่า default ของ XAMPP ไม่มีรหัสผ่าน
    "database": "parkingdb"
}
VIDEO_SOURCE = "carv4.mp4"
PICKLE_FILE = "carparkpos.pkl"
COUNT_THRESHOLD = 4100   # ค่า threshold เดิมของคุณ
WRITE_INTERVAL_SEC = 2   # อัพเดต DB อย่างน้อยทุกกี่วินาที (จะเขียนเฉพาะเมื่อสถานะเปลี่ยน)
# =====================

# เชื่อม DB (จะโยน exception ถ้าเชื่อมไม่ได้)
def get_db_conn():
    return mysql.connector.connect(**DB_CONFIG)

# สร้างตาราง (ถ้ายังไม่มี) — จะรันครั้งแรก
def ensure_table():
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS parking_status (
      id INT AUTO_INCREMENT PRIMARY KEY,
      slot_index INT NOT NULL,
      occupied TINYINT(1) NOT NULL,
      count_value INT NOT NULL,
      updated_at DATETIME NOT NULL,
      UNIQUE KEY slot_unique (slot_index)
    )""")
    conn.commit()
    cur.close()
    conn.close()

# อัพเดตหรือแทรกสถานะ slot
def upsert_slot_status(slot_index, occupied, count_value, ts):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO parking_status (slot_index, occupied, count_value, updated_at)
    VALUES (%s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE
      occupied = VALUES(occupied),
      count_value = VALUES(count_value),
      updated_at = VALUES(updated_at)
    """, (slot_index, int(occupied), int(count_value), ts))
    conn.commit()
    cur.close()
    conn.close()

# โหลด polygon positions
with open(PICKLE_FILE, "rb") as f:
    polygons = pickle.load(f)

# ฟังก์ชัน crop polygon (เหมือนโค้ดเดิม)
def crop_polygon(img, poly):
    mask = np.zeros(img.shape[:2], dtype=np.uint8)
    pts = np.array([poly], dtype=np.int32)
    cv2.fillPoly(mask, pts, 255)
    result = cv2.bitwise_and(img, img, mask=mask)
    x, y, w, h = cv2.boundingRect(pts)
    cropped = result[y:y+h, x:x+w]
    return cropped

# เมนูหลัก
def main():
    ensure_table()  # สร้างตารางถ้ายังไม่มี

    cap = cv2.VideoCapture(VIDEO_SOURCE)
    last_write_times = [None] * len(polygons)    # เก็บเวลาเขียนล่าสุด
    last_status = [None] * len(polygons)         # เก็บสถานะล่าสุด เพื่อลดการเขียนซ้ำ

    while True:
        if cap.get(cv2.CAP_PROP_POS_FRAMES) == cap.get(cv2.CAP_PROP_FRAME_COUNT):
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        success, img = cap.read()
        if not success:
            break

        imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        imgBlur = cv2.GaussianBlur(imgGray, (3, 3), 1)
        imgThreshold = cv2.adaptiveThreshold(
            imgBlur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 25, 16)
        imgMedian = cv2.medianBlur(imgThreshold, 5)
        kernel = np.ones((3, 3), np.uint8)
        imgDilate = cv2.dilate(imgMedian, kernel, iterations=1)

        free_count = 0

        for i, poly in enumerate(polygons):
            cropped_img = crop_polygon(imgDilate, poly)
            count = cv2.countNonZero(cropped_img)

            if count < COUNT_THRESHOLD:
                color = (0, 255, 0)
                thickness = 5
                occupied = False
                free_count += 1
            else:
                color = (0, 0, 255)
                thickness = 2
                occupied = True

            cv2.polylines(img, [np.array(poly, np.int32)], isClosed=True, color=color, thickness=thickness)
            cvzone.putTextRect(img, str(count), (poly[0][0], poly[0][1] - 3), scale=2, thickness=2, offset=0, colorR=color)

            # เขียนลง DB เฉพาะเมื่อสถานะเปลี่ยนหรือเกิน interval
            now = datetime.now()
            write_allowed = False

            if last_status[i] is None:
                write_allowed = True
            elif last_status[i] != occupied:
                write_allowed = True
            else:
                # ถ้ายังสถานะเดิม ให้รอ interval ก่อนเขียนซ้ำ
                last = last_write_times[i]
                if last is None:
                    write_allowed = True
                else:
                    elapsed = (now - last).total_seconds()
                    if elapsed >= WRITE_INTERVAL_SEC:
                        write_allowed = True

            if write_allowed:
                try:
                    upsert_slot_status(i, occupied, count, now)
                    last_write_times[i] = now
                    last_status[i] = occupied
                    # print(f"DB update slot {i}: occupied={occupied}, count={count}")
                except Exception as e:
                    print("DB write error:", e)

        cvzone.putTextRect(img, f'Free: {free_count}/{len(polygons)}', (100, 50), scale=3, thickness=5, offset=20, colorR=(0, 200, 0))

        cv2.imshow("image", img)
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
