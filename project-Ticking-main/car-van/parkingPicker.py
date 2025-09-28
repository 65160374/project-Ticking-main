import cv2
import pickle
import os
import numpy as np

# ชื่อไฟล์ที่ใช้บันทึก
save_path = "carparkpos.pkl"

# โหลดภาพ
img = cv2.imread('carparking.png')
drawing_img = img.copy()

# โหลดข้อมูลที่เคยเซฟไว้ (ถ้ามี)
if os.path.exists(save_path):
    with open(save_path, 'rb') as f:
        polygons = pickle.load(f)
else:
    polygons = []  # รายการของรูปหลายเหลี่ยม
current_poly = []  # กำลังวาดอยู่

# ฟังก์ชันเมื่อคลิกเมาส์
def mouseClick(event, x, y, flags, param):
    global current_poly, polygons

    if event == cv2.EVENT_LBUTTONDOWN:
        current_poly.append((x, y))

        # ถ้ามีมากกว่า 2 จุด และคลิกใกล้จุดเริ่มต้น → ปิดกรอบ
        if len(current_poly) >= 3:
            dist = ((x - current_poly[0][0])**2 + (y - current_poly[0][1])**2)**0.5
            if dist < 10:
                polygons.append(current_poly[:-1])  # ไม่เอาจุดซ้ำ
                current_poly = []

cv2.namedWindow("image")
cv2.setMouseCallback("image", mouseClick)

while True:
    drawing_img = img.copy()

    # วาดกรอบที่สร้างไปแล้ว
    for poly in polygons:
        pts = np.array(poly, np.int32).reshape((-1, 1, 2))
        cv2.polylines(drawing_img, [pts], isClosed=True, color=(0, 255, 0), thickness=2)

    # วาดเส้นชั่วคราวระหว่างจุด
    for i in range(1, len(current_poly)):
        cv2.line(drawing_img, current_poly[i-1], current_poly[i], (0, 0, 255), 1)
    if current_poly:
        cv2.circle(drawing_img, current_poly[0], 5, (255, 0, 0), -1)  # จุดเริ่ม

    cv2.imshow("image", drawing_img)

    key = cv2.waitKey(1)
    if key == ord('s'):
        # บันทึกไฟล์
        with open(save_path, 'wb') as f:
            pickle.dump(polygons, f)
        print("✅ Saved.")
    elif key == ord('c'):
        # เคลียร์ทั้งหมด
        polygons = []
        current_poly = []
    elif key == ord('q'):
        break

cv2.destroyAllWindows()


# import cv2
# import pickle

# img = cv2.imread('carparking.png')

# while True:
#     cv2.rectangle(img, (400, 400), (200, 200), (0, 255, 0), 2)
#     cv2.imshow("image", img)
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break
# cv2.destroyAllWindows()

