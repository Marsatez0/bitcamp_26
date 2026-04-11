import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ----------------------------
# Load MediaPipe Hand Landmarker
# ----------------------------
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = vision.HandLandmarker
HandLandmarkerOptions = vision.HandLandmarkerOptions
VisionRunningMode = vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_track/hand_landmarker.task"),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

# ----------------------------
# Create detector
# ----------------------------
detector = HandLandmarker.create_from_options(options)

# ----------------------------
# Webcam
# ----------------------------
cap = cv2.VideoCapture(0)

frame_timestamp = 0

def rect(image, center, width, height, color=(0, 255, 0), thickness=2):
    cx, cy = center

    x1 = int(cx - width / 2)
    y1 = int(cy - height / 2)
    x2 = int(cx + width / 2)
    y2 = int(cy + height / 2)

    # draw rectangle
    cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)

    return (x1, y1, x2, y2)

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

    FINGERS = { 0: "wrist",
                    1: "thumb_cmc", 2: "thumb_mcp", 3: "thumb_ip", 4: "thumb_tip",
                    5: "index_mcp", 6: "index_pip", 7: "index_dip", 8: "index_tip",
                    9: "mid_mcp",  10: "mid_pip",  11: "mid_dip",  12: "mid_tip",
                    13: "ring_mcp", 14: "ring_pip", 15: "ring_dip", 16: "ring_tip",
                    17: "pink_mcp", 18: "pink_pip", 19: "pink_dip", 20: "pink_tip",
                    }
    TIPS = {4, 8, 12 , 16, 20}
    BUTTON_SIZE = (50, 50)  # width, height
    BUTTON_SPACING = 10

    center_x = w // 2 - w//4
    center_y = h // 2 - h//5

    buttons = [
        {"name": "UP",    "center": (center_x, center_y - (BUTTON_SIZE[1] + BUTTON_SPACING))},
        {"name": "DOWN",  "center": (center_x, center_y + (BUTTON_SIZE[1] + BUTTON_SPACING))},
        {"name": "LEFT",  "center": (center_x - (BUTTON_SIZE[0] + BUTTON_SPACING), center_y)},
        {"name": "RIGHT", "center": (center_x + (BUTTON_SIZE[0] + BUTTON_SPACING), center_y)},
    ]

    SLIDER_Y = h // 3
    SLIDER_X1 = w // 2 + w//10
    SLIDER_X2 = 9 * w // 10
    SLIDER_WIDTH = SLIDER_X2 - SLIDER_X1

    cv2.line(frame, (SLIDER_X1, SLIDER_Y), (SLIDER_X2, SLIDER_Y), (255, 255, 255), 4)

    button_boxes = []

    for btn in buttons:
        box = rect(frame, btn["center"], BUTTON_SIZE[0], BUTTON_SIZE[1])
        button_boxes.append((btn["name"], box))

        # draw label
        cx, cy = btn["center"]
        cv2.putText(frame, btn["name"],(cx - 25, cy + 5),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255, 255, 255),2)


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

            cv2.putText(
                frame,
                label,
                (x + 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )

            # draw fingertips
            for idx in TIPS:
                lm = hand[idx]

                fx = int(lm.x * w)
                fy = int(lm.y * h)

                # cv2.circle(frame, (fx, fy), 8, (0, 255, 0), -1)
                # cv2.putText(
                # frame,
                # f"{fx,fy}",
                # (fx, fy),
                # cv2.FONT_HERSHEY_SIMPLEX,
                # 0.7,
                # (255, 0, 0),2)

                for name, (x1, y1, x2, y2) in button_boxes:
                    if x1 <= fx <= x2 and y1 <= fy <= y2 and idx == 8 and label == "Left":
                        cv2.putText(frame, f"{name} PRESSED",(20, 40),cv2.FONT_HERSHEY_SIMPLEX,1,(0, 255, 0),2)

                
                if label == "Right":\
                    # palm center
                    palm_ids = [0, 5, 9, 13, 17]
                    px = int(sum(hand[i].x for i in palm_ids) / len(palm_ids) * w)
                    py = int(sum(hand[i].y for i in palm_ids) / len(palm_ids) * h)

                    # draw palm center
                    cv2.circle(frame, (px, py), 10, (255, 0, 255), -1)

                    # only activate slider if near it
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

    if 'value_100' in locals():
        cv2.putText(
            frame,
            f"Value: {value_100}",
            (SLIDER_X1, SLIDER_Y - 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

    cv2.imshow("Hand Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()