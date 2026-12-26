
import mediapipe as mp
import cv2
import math

class GestureRecognizer:
    def __init__(self, mode=False, max_hands=1, detection_con=0.7, track_con=0.7):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.lm_list = []

    def find_hands(self, img, draw=True):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img

    def find_position(self, img, hand_no=0, draw=True):
        self.lm_list = []
        if self.results.multi_hand_landmarks:
            my_hand = self.results.multi_hand_landmarks[hand_no]
            for id, lm in enumerate(my_hand.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lm_list.append([id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED) # Increased size to 10
        return self.lm_list

    def get_finger_status(self):
        # Existing logic is okay for basic count, but we need more context for specific gestures.
        # Let's keep this helper for "Extension" but do classification in recognize_gesture
        fingers = []
        if len(self.lm_list) == 0:
            return []

        # WRIST = 0
        wrist_x, wrist_y = self.lm_list[0][1], self.lm_list[0][2]

        # Thumb Extension Check (Geometry based)
        # Tip(4), IP(3), MCP(2). 
        # Check if Tip is further directly away from MCP
        # Distance 4-2 vs Distance 3-2? 
        # Simpler: Thumb is extended if angle 2-3-4 is straight.
        # Or just use the robust Tip-Wrist > PIP-Wrist check like other fingers?
        # Thumb PIP is really MCP (2). Thumb has CMC(1), MCP(2), IP(3), Tip(4).
        # Let's compare dist(4, 2) vs dist(3, 2). If 4 is further from 2, it's extended.
        
        # Actually, let's stick to the previous simple logic for "Extension" list, 
        # but refine specific gesture checks inside recognize_gesture using raw coordinates.
        # Existing thumb logic (x-check) is flawed for rotation.
        # Let's use: Tip(4) distance to IndexMCP(5) vs IP(3) distance to IndexMCP(5).
        # If Tip is further -> Extended.
        
        thumb_tip = self.lm_list[4]
        thumb_ip = self.lm_list[3]
        index_mcp = self.lm_list[5]
        
        dist_tip_idx = math.hypot(thumb_tip[1]-index_mcp[1], thumb_tip[2]-index_mcp[2])
        dist_ip_idx = math.hypot(thumb_ip[1]-index_mcp[1], thumb_ip[2]-index_mcp[2])
        
        if dist_tip_idx > dist_ip_idx:
            fingers.append(1)
        else:
            fingers.append(0)

        # 4 Fingers: Tip vs PIP distance to Wrist
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18] 
        
        for tip, pip in zip(tips, pips):
            # Calculate distance squared to wrist
            dist_tip = (self.lm_list[tip][1] - wrist_x)**2 + (self.lm_list[tip][2] - wrist_y)**2
            dist_pip = (self.lm_list[pip][1] - wrist_x)**2 + (self.lm_list[pip][2] - wrist_y)**2
            
            if dist_tip > dist_pip: 
                fingers.append(1)
            else:
                fingers.append(0)
        
        return fingers

    def recognize_gesture(self, fingers):
        if not fingers:
            return "UNKNOWN"
            
        wrist = self.lm_list[0]
        index_mcp = self.lm_list[5]
        thumb_tip = self.lm_list[4]
        thumb_ip = self.lm_list[3]

        # Calculate Orientation
        # Vertical Hand: Wrist Y > Index MCP Y (Pixel coordinates increase downwards) (Normal Upright)
        # Horizontal Hand: abs(Wrist Y - Index MCP Y) small?
        
        dy = wrist[2] - index_mcp[2] # Positive if hand is upright
        dx = wrist[1] - index_mcp[1]
        
        # is_upright = dy > abs(dx) # Vertical dominates (Old logic)
        is_vertical = abs(dy) > abs(dx)
        is_horizontal = abs(dx) > abs(dy)

        # THUMB GESTURES
        # Thumb Only Extended (or Thumb + Index closed? mainly [1,0,0,0,0])
        if fingers == [1, 0, 0, 0, 0]:
            if is_vertical:
                # Check if Thumb is pointing UP. Tip Y < IP Y
                if thumb_tip[2] < thumb_ip[2]:
                    return "THUMB_UP"
                # Check if Thumb is pointing DOWN. Tip Y > IP Y
                elif thumb_tip[2] > thumb_ip[2]:
                    return "THUMB_DOWN"
            elif is_horizontal:
                # Check Direction.
                # Right Hand Logic (Mirroring affects this!).
                # Let's rely on Screen coordinates.
                # Tip X > IP X -> Pointing Right
                if thumb_tip[1] > thumb_ip[1]:
                    return "THUMB_RIGHT"
                else:
                    return "THUMB_LEFT"

        # PEACE / SCREENSHOT
        # [0, 1, 1, 0, 0]
        # Strict check: Ring and Pinky must be curled.
        if fingers == [0, 1, 1, 0, 0]:
            return "PEACE"

        # FIST
        if fingers == [0, 0, 0, 0, 0]:
            return "FIST"

        # OPEN PALM
        if fingers == [1, 1, 1, 1, 1]:
            return "OPEN_PALM"
            
        # OK SIGN
        # Thumb and Index touching. Other 3 extended. 
        # Fingers might read [0, 0, 1, 1, 1] OR [1, 1, 1, 1, 1] depending on threshold
        if fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
            # Check Thumb Tip close to Index Tip
            dist = math.hypot(thumb_tip[1]-self.lm_list[8][1], thumb_tip[2]-self.lm_list[8][2])
            if dist < 40: # Threshold depending on Z logic/scale
                return "OK"

        # POINTING (Index only)
        if fingers == [0, 1, 0, 0, 0] or fingers == [1, 1, 0, 0, 0]: # Thumb might be loosely out
             return "POINTING"

        return "UNKNOWN"

    def recognize_gesture(self, fingers):
        if not fingers:
            return "UNKNOWN"
        
        # [Thumb, Index, Middle, Ring, Pinky]
        
        if fingers == [0, 0, 0, 0, 0]:
            return "FIST"
        if fingers == [1, 1, 1, 1, 1]:
            return "OPEN_PALM"
        if fingers == [0, 1, 1, 0, 0]:
            return "PEACE"
        if fingers == [1, 1, 0, 0, 0]: # Thumb + Index extended
            return "THUMB_INDEX" # Often used for Pointing/Gun but strict Pointing is 01000
        if fingers == [0, 1, 0, 0, 0]:
            return "POINTING"
        if fingers == [1, 0, 0, 0, 0]:
            return "THUMB_UP" # Needs orientation check actually (Thumb tip above), but simplified
        if fingers == [0, 1, 1, 1, 0]:
            return "OK" # OK is tricky: Thumb and Index touch, others open. 
            # If thumb/index touch, they might look "closed" or distinct. 
            # A true OK classifier needs distance check between 4 and 8.
            pass
        if fingers == [0, 1, 0, 0, 1] or fingers == [1, 1, 0, 0, 1]:
             return "ROCK"

        # Special Case for OK:
        # Check distance between Thumb(4) and Index(8)
        # And Middle(12), Ring(16), Pinky(20) are UP
        # Fingers check says 0,0,1,1,1 for Thumb/Index "Closed"? 
        # Actually usually Thumb/Index touch means they are not "straight up".
        # Let's rely on checking distance 4-8 is small
        return "UNKNOWN"
