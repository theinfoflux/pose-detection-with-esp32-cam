import cv2
import mediapipe as mp
import requests

# ESP32-CAM IP
ESP_IP = "192.168.43.144"

url = f"http://{ESP_IP}:81/stream"

cap = cv2.VideoCapture(url)

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

mp_draw = mp.solutions.drawing_utils

# Avoid repeated requests
led_state = ""

cv2.namedWindow("ESP32-CAM Pose Detection", cv2.WINDOW_NORMAL)
cv2.resizeWindow("ESP32-CAM Pose Detection", 800, 600)

while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.rotate(frame, cv2.ROTATE_180)
    frame = cv2.flip(frame, 1)

    frame = cv2.resize(frame, (1000, 700))

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = pose.process(rgb)

    if results.pose_landmarks:

        landmarks = results.pose_landmarks.landmark

        shoulder_y = int(
            landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y * 700
        )

        wrist_y = int(
            landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y * 700
        )

        mp_draw.draw_landmarks(
            frame,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

        # HAND UP
        if wrist_y < shoulder_y:

            cv2.putText(frame,
                        "HAND UP",
                        (50,100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.5,
                        (0,0,255),
                        4)

            cv2.putText(frame,
                        "LED OFF",
                        (50,180),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.5,
                        (0,0,255),
                        4)

            if led_state != "OFF":
                requests.get(f"http://{ESP_IP}/led/off")
                led_state = "OFF"

        # HAND DOWN
        else:

            cv2.putText(frame,
                        "HAND DOWN",
                        (50,100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.5,
                        (0,255,0),
                        4)

            cv2.putText(frame,
                        "LED ON",
                        (50,180),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.5,
                        (0,255,0),
                        4)

            if led_state != "ON":
                requests.get(f"http://{ESP_IP}/led/on")
                led_state = "ON"

    cv2.imshow("ESP32-CAM Pose Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
