
import cv2
import time
import math
import numpy as np
from gesture_recognizer import GestureRecognizer
from controller import Controller
from drawing_canvas import DrawingCanvas

def main():
    cap = cv2.VideoCapture(0)
    w_cam, h_cam = 640, 480
    cap.set(3, w_cam)
    cap.set(4, h_cam)

    detector = GestureRecognizer()
    controller = Controller()
    drawer = DrawingCanvas(w_cam, h_cam)

    p_time = 0
    mode = "CONTROL" # CONTROL or DRAW
    
    # State variables
    last_gesture = "UNKNOWN"
    gesture_start_time = 0
    
    print("Gesture Control System Started")
    print("Modes: 'c' for Control, 'd' for Drawing")

    while True:
        success, img = cap.read()
        if not success:
            print("Failed to grab frame")
            break

        img = cv2.flip(img, 1) # Mirror image
        img = detector.find_hands(img)
        lm_list = detector.find_position(img, draw=False) # Draw manually if needed
        
        finger_status = detector.get_finger_status()
        gesture = detector.recognize_gesture(finger_status)
        
        # Debounce / State Logic
        if gesture != last_gesture:
            gesture_start_time = time.time()
            last_gesture = gesture
        
        gesture_duration = time.time() - gesture_start_time

        # --- MODE: CONTROL ---
        if mode == "CONTROL":
            if lm_list:
                # 1. Mouse Move (Open Palm)
                if gesture == "OPEN_PALM":
                    # Use Index Finger MCP (5) or Palm Center (9)
                    cx, cy = lm_list[9][1], lm_list[9][2] 
                    controller.move_mouse(cx, cy, w_cam, h_cam)
                
                # 2. Click (OK Sign)
                if gesture == "OK":
                     cv2.putText(img, "CLICK", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                     if gesture_duration > 0.1 and gesture_duration < 0.2:
                         controller.click()

                # 3. Volume Control (Thumb Up / Down)
                if gesture == "THUMB_UP":
                    controller.volume_up()
                    cv2.putText(img, "VOL UP", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                    time.sleep(0.1)
                
                if gesture == "THUMB_DOWN":
                    controller.volume_down()
                    cv2.putText(img, "VOL DOWN", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                    time.sleep(0.1)
                
                # 4. App Switching (Thumb Left/Right)
                if gesture == "THUMB_RIGHT":
                     if gesture_duration > 0.5 and gesture_duration < 0.6:
                         controller.switch_window_right()
                         cv2.putText(img, "NEXT APP", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
                
                if gesture == "THUMB_LEFT":
                     if gesture_duration > 0.5 and gesture_duration < 0.6:
                         controller.switch_window_left()
                         cv2.putText(img, "PREV APP", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)

                # 5. Play/Pause (Fist)
                if gesture == "FIST":
                    if gesture_duration > 0.5 and gesture_duration < 0.6:
                        controller.play_pause()
                        cv2.putText(img, "PLAY/PAUSE", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)
                
                # 6. Screenshot (Peace)
                if gesture == "PEACE":
                    if gesture_duration > 1.0 and gesture_duration < 1.1:
                         controller.take_screenshot()
                         cv2.putText(img, "SCREENSHOT", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 255, 0), 3)

                
                # REMOVED: Rock On Mapping for Switch window (replaced by Swipe)

        # --- MODE: DRAWING ---
        elif mode == "DRAWING":
            # Overlay Canvas
            canvas_img = drawer.get_canvas()
            
            # Combine
            img_gray = cv2.cvtColor(canvas_img, cv2.COLOR_BGR2GRAY)
            _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
            img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
            img = cv2.bitwise_and(img, img_inv)
            img = cv2.bitwise_or(img, canvas_img)

            if lm_list:
                # Pointer Tip (Index)
                x, y = lm_list[8][1], lm_list[8][2]
                
                if gesture == "POINTING": # Draw with Index
                    drawer.draw(x, y, active=True)
                    cv2.circle(img, (x, y), 10, (0, 255, 255), cv2.FILLED)
                elif gesture == "OPEN_PALM": # Hover / Stop Drawing
                    drawer.draw(x, y, active=False)
                elif gesture == "FIST": # Clear
                    drawer.clear()
                    cv2.putText(img, "CLEARED", (50, 400), cv2.FONT_HERSHEY_PLAIN, 3, (0, 0, 255), 3)
                elif gesture == "PEACE": # Recognize
                    if gesture_duration > 1.0 and gesture_duration < 1.1:
                        shape = drawer.recognize_shape()
                        print(f"Recognized: {shape}")
                        cv2.putText(img, f"Shape: {shape}", (50, 450), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 0), 3)
        
        # Info Display
        fps = 1 / (time.time() - p_time)
        p_time = time.time()
        
        cv2.putText(img, f"FPS: {int(fps)}", (10, 50), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
        cv2.putText(img, f"Mode: {mode}", (10, 90), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
        cv2.putText(img, f"Gesture: {gesture}", (10, 130), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

        cv2.imshow("Image", img)
        key = cv2.waitKey(1)
        if key & 0xFF == ord('q'):
            break
        elif key & 0xFF == ord('d'):
            mode = "DRAWING"
            drawer.clear()
        elif key & 0xFF == ord('c'):
            mode = "CONTROL"

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
