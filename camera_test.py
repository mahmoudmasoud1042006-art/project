import cv2

cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
print("فتح ولا لأ:", cap.isOpened())

if not cap.isOpened():
    print("الكاميرا مش راضية تفتح")
else:
    print("الكاميرا اشتغلت تمام")
    cap.release()