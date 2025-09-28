import cv2 
import pickle
import cvzone
import numpy as np

# วิดีโอ
cap = cv2.VideoCapture("carv4.mp4")

with open("carparkpos.pkl", "rb") as f:
    polygons = pickle.load(f)
    
    # ***กระบวนการในการ Crop***
def crop_polygon(img, poly):
    #สร้าง mask สีดำ ขนาดเท่ากับภาพ
    mask = np.zeros(img.shape[:2], dtype=np.uint8)  # shape = (height, width)

    #สร้าง polygon และวาดลงใน mask ให้เป็นสีขาว
    pts = np.array([poly], dtype=np.int32)
    cv2.fillPoly(mask, pts, 255)  # วาด polygon ลงใน mask

    #ตัดเฉพาะพื้นที่ polygon จากภาพจริง
    result = cv2.bitwise_and(img, img, mask=mask)

    #(อาจ crop ให้เล็กลงเหลือแค่ bounding box)
    x, y, w, h = cv2.boundingRect(pts)
    cropped = result[y:y+h, x:x+w]
    return cropped
    
    # ***รูป crop แค่ในกรอบ ทุกรูป***
def checkParkingSpace(imgPro):
    spacecounter = 0
    
    for i, poly in enumerate(polygons):
        
        # เมื่อกระบวนการ crop เสร็จ เก็บไว้ในตัวแปร cropped_img
        cropped_img = crop_polygon(imgPro, poly)

        # แสดงรูปที่ crop ออกจอ
        # cv2.imshow(f"Slot {i+1}", cropped_img)
        count = cv2.countNonZero(cropped_img)
        # cvzone.putTextRect(img, str(count), (poly[0][0], poly[0][1] - 3), scale=2, thickness=2, offset=0, colorR=(0, 0, 255))

        
        if count < 4100:
            color = (0, 255, 0)  # สีเขียว
            thickness = 5
            spacecounter += 1
        else:
            color = (0, 0, 255)
            thickness = 2
            
        cv2.polylines(img, [np.array(poly, np.int32)], isClosed=True, color=color, thickness=thickness)
        cvzone.putTextRect(img, str(count), (poly[0][0], poly[0][1] - 3), scale=2, thickness=2, offset=0, colorR=color)
              
    cvzone.putTextRect(img, f'Free: {spacecounter}/{len(polygons)}', (100, 50), scale=3, thickness=5, offset=20, colorR=(0, 200, 0))
    return

    
while True:
    if cap.get(cv2.CAP_PROP_POS_FRAMES) == cap.get(cv2.CAP_PROP_FRAME_COUNT):
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    success, img = cap.read()
    if not success:
        break
    
    # ทำภาพให้มันเป็นขาวดำและเบลอ
    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    imgBlur = cv2.GaussianBlur(imgGray, (3, 3), 1)
    imgThreshold = cv2.adaptiveThreshold(imgBlur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY_INV, 25, 16)
    imgMedian = cv2.medianBlur(imgThreshold, 5)
    kernel = np.ones((3, 3), np.uint8)
    imgDilate = cv2.dilate(imgMedian, kernel, iterations=1)
    
    
    
    
    
    checkParkingSpace(imgDilate)
    # for poly in polygons:
    cv2.imshow("image", img)
    # cv2.imshow("imageBlur", imgBlur)
    # cv2.imshow("imgThreshold", imgThreshold)
    
    if cv2.waitKey(10) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()    