# Project author: Sid Reddy

import cv2
import mediapipe as mp

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
import math
import time
import os

VIDEO_PATH = "/Users/sid/Documents/Scuba/Scuba.mp4"
COOLDOWN = 5
CAMERA_WINDOW = "Pose Tracker - press q to quit"
MEME_WINDOW = "SCUBAAA"


last_trigger = 0

def calculate_angle(a, b, c):

    angle = math.degrees(

        math.atan2(c.y - b.y, c.x - b.x)

        - math.atan2(a.y - b.y, a.x - b.x)

    )

    angle = abs(angle)

    if angle > 180:

        angle = 360 - angle

    return angle

def play_meme():

    if not os.path.exists(VIDEO_PATH):

        print("Video file not found:", VIDEO_PATH)

        return

    video = cv2.VideoCapture(VIDEO_PATH)

    while video.isOpened():

        ret, frame = video.read()

        if not ret:

            break

        cv2.namedWindow(MEME_WINDOW, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(MEME_WINDOW, 900, 600)
        cv2.imshow(MEME_WINDOW, frame)

        if cv2.waitKey(25) & 0xFF == ord("q"):

            break

    video.release()

    cv2.destroyWindow(MEME_WINDOW)

cap = cv2.VideoCapture(0)
cv2.namedWindow(CAMERA_WINDOW, cv2.WINDOW_NORMAL)
cv2.resizeWindow(CAMERA_WINDOW, 1000, 750)

with mp_pose.Pose(

    min_detection_confidence=0.6,

    min_tracking_confidence=0.6

) as pose:

    while cap.isOpened():

        ret, frame = cap.read()

        if not ret:

            print("Camera not found")

            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = pose.process(rgb)

        status_text = "NO BODY DETECTED - step back and show upper body"
        status_color = (0, 0, 255)

        if results.pose_landmarks:

            status_text = "TRACKING BODY - hit the scuba "
            status_color = (0, 255, 255)

            landmarks = results.pose_landmarks.landmark

            left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
            left_elbow = landmarks[mp_pose.PoseLandmark.LEFT_ELBOW]
            left_wrist = landmarks[mp_pose.PoseLandmark.LEFT_WRIST]
            right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
            right_elbow = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW]
            right_wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
            left_angle = calculate_angle(left_shoulder, left_elbow, left_wrist)
            right_angle = calculate_angle(right_shoulder, right_elbow, right_wrist)
            mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

            cv2.putText(frame, f"Left arm: {int(left_angle)}",

                        (20, 40), cv2.FONT_HERSHEY_SIMPLEX,

                        0.8, (0, 255, 0), 2)

            cv2.putText(frame, f"Right arm: {int(right_angle)}",

                        (20, 80), cv2.FONT_HERSHEY_SIMPLEX,

                        0.8, (0, 255, 0), 2)

            status_text = "TRACKING BODY - make the scuba pose"
            status_color = (0, 255, 255)

            scuba_pose = (

                45 < left_angle < 115 and

                45 < right_angle < 115

            )

            if scuba_pose:

                status_text = "SCUBA POSE DETECTED - PLAYING VIDEO"
                status_color = (0, 255, 0)

                cv2.putText(frame, "SCUBA POSE DETECTED",
                            (20, 130), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 255, 0), 3)

                if time.time() - last_trigger > COOLDOWN:

                    last_trigger = time.time()

                    play_meme()

        cv2.rectangle(frame, (10, 10), (990, 160), (0, 0, 0), -1)
        cv2.putText(frame, status_text,
                    (20, 145), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, status_color, 2)

        cv2.imshow(CAMERA_WINDOW, frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):

            break

cap.release()

cv2.destroyAllWindows()