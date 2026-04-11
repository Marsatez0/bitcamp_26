import cv2
import mediapipe as mp
import time
import math

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

#Media pipe stuff
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = vision.HandLandmarker
HandLandmarkerOptions = vision.HandLandmarkerOptions
VisionRunningMode = vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_track/hand_landmarker.task"),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

detector = HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)
frame_timestamp = 0

#Helper functions
def rect(image, center, width, height, color=(0, 255, 0), thickness=2):
    cx, cy = center
    x1 = int(cx - width / 2)
    y1 = int(cy - height / 2)
    x2 = int(cx + width / 2)
    y2 = int(cy + height / 2)
    cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
    return (x1, y1, x2, y2)

def dist(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2 + (a.z - b.z)**2)

palm_ids = [0, 5, 9, 13, 17]

def palm_center(hand):
    return (
        sum(hand[i].x for i in palm_ids) / len(palm_ids),
        sum(hand[i].y for i in palm_ids) / len(palm_ids)
    )

prev_dist = None
prev_vel = 0
prev_time = time.time()

clap_active = False
clap_accel_value = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    result = detector.detect_for_video(mp_image, frame_timestamp)
    frame_timestamp += 1

    #UI
    BUTTON_SIZE = (50, 50)
    BUTTON_SPACING = 10

    center_x = w // 2 - w // 4
    center_y = h // 2 - h // 5

    buttons = [
        {"name": "UP", "center": (center_x, center_y - (BUTTON_SIZE[1] + BUTTON_SPACING))},
        {"name": "DOWN", "center": (center_x, center_y + (BUTTON_SIZE[1] + BUTTON_SPACING))},
        {"name": "LEFT", "center": (center_x - (BUTTON_SIZE[0] + BUTTON_SPACING), center_y)},
        {"name": "RIGHT", "center": (center_x + (BUTTON_SIZE[0] + BUTTON_SPACING), center_y)},
    ]

    SLIDER_Y = h // 3
    SLIDER_X1 = w // 2 + w // 10
    SLIDER_X2 = 9 * w // 10
    SLIDER_WIDTH = SLIDER_X2 - SLIDER_X1

    cv2.line(frame, (SLIDER_X1, SLIDER_Y), (SLIDER_X2, SLIDER_Y), (255, 255, 255), 4)

    button_boxes = []
    for btn in buttons:
        box = rect(frame, btn["center"], BUTTON_SIZE[0], BUTTON_SIZE[1])
        button_boxes.append((btn["name"], box))
        cx, cy = btn["center"]
        cv2.putText(frame, btn["name"], (cx - 25, cy + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    cv2.line(frame, (0, h//2), (w, h//2), (0, 255, 0), 5)

    #Hand detection
    if result.hand_landmarks and result.handedness:

        for i, hand in enumerate(result.hand_landmarks):

            label = result.handedness[i][0].category_name
            if label == "Left":
                label = "Right"
            elif label == "Right":
                label = "Left"

            wrist = hand[0]
            x = int(wrist.x * w)
            y = int(wrist.y * h)

            cv2.putText(frame, label, (x + 10, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

            #Movement buttons
            for idx in [4, 8, 12, 16, 20]:
                lm = hand[idx]
                fx = int(lm.x * w)
                fy = int(lm.y * h)

                for name, (x1, y1, x2, y2) in button_boxes:
                    if x1 <= fx <= x2 and y1 <= fy <= y2 and idx == 8 and label == "Left":
                        cv2.putText(frame, f"{name} PRESSED",
                                    (20, 40),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    1, (0, 255, 0), 2)

                #Slider
                if label == "Right":

                    palm_ids = [0, 5, 9, 13, 17]
                    px = int(sum(hand[i].x for i in palm_ids) / len(palm_ids) * w)
                    py = int(sum(hand[i].y for i in palm_ids) / len(palm_ids) * h)

                    cv2.circle(frame, (px, py), 10, (255, 0, 255), -1)

                    if abs(py - SLIDER_Y) < 60:
                        slider_x = max(SLIDER_X1, min(px, SLIDER_X2))

                        cv2.rectangle(
                            frame,
                            (slider_x - 10, SLIDER_Y - 20),
                            (slider_x + 10, SLIDER_Y + 20),
                            (0, 255, 0),
                            -1
                        )

                        value = (slider_x - SLIDER_X1) / SLIDER_WIDTH
                        value_100 = int(value * 100)

            # Clap
            clap_cooldown = clap_cooldown if 'clap_cooldown' in globals() else 0

            if len(result.hand_landmarks) >= 2:

                h1 = result.hand_landmarks[0]
                h2 = result.hand_landmarks[1]

                x1, y1 = palm_center(h1)
                x2, y2 = palm_center(h2)

                x1, y1 = x1 * w, y1 * h
                x2, y2 = x2 * w, y2 * h

                clap_dist = math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

                now = time.time()
                dt = now - prev_time if prev_time else 0.001

                velocity = 0
                acceleration = 0

                if prev_dist is not None and dt > 0:
                    velocity = (clap_dist - prev_dist) / dt
                    acceleration = (velocity - prev_vel) / dt

                # Clap detection
                CLAP_DISTANCE = 60
                # check bottom half condition (IMPORTANT)
                in_bottom_half = (y1 > h / 2 and y2 > h / 2)

                if in_bottom_half:

                    if (
                        clap_dist < CLAP_DISTANCE and
                        prev_dist is not None and
                        prev_dist > CLAP_DISTANCE and
                        velocity < -300 and
                        clap_cooldown <= 0
                    ):
                        clap_active = True
                        clap_cooldown = 3

                        # store accel at moment of clap
                        clap_accel_value = abs(acceleration)//1000
                    # reset condition: hands separate again
                    if clap_dist > 200:
                        clap_active = False
                        clap_accel_value = 0
               
                if clap_active:
                    cv2.putText(frame, "CLAP", (w//2, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5,
                                (0, 0, 255), 4)

                cv2.putText(frame,
                f"Clap Speed: {clap_accel_value:.2f}",
                (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2)
                print(clap_accel_value)

                prev_dist = clap_dist
                prev_vel = velocity
                prev_accel = acceleration
                prev_time = now

                if clap_cooldown > 0:
                    clap_cooldown -= 1

    #Slider
    if 'value_100' in locals():
        cv2.putText(frame,
                    f"Value: {value_100}",
                    (SLIDER_X1, SLIDER_Y - 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255), 2)

    cv2.imshow("Hand Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()