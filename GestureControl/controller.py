
import pyautogui
import numpy as np
import os
from datetime import datetime

class Controller:
    def __init__(self):
        pyautogui.FAILSAFE = False

    def volume_up(self):
        pyautogui.press('volumeup')

    def volume_down(self):
        pyautogui.press('volumedown')
    
    def mute(self):
        pyautogui.press('volumemute')
        
    def scroll_up(self):
        pyautogui.scroll(100)
        
    def scroll_down(self):
        pyautogui.scroll(-100)

    def play_pause(self):
        pyautogui.press('playpause')

    def switch_window_right(self):
        pyautogui.hotkey('alt', 'tab')

    def switch_window_left(self):
        pyautogui.hotkey('alt', 'shift', 'tab')

    def take_screenshot(self):
        if not os.path.exists("screenshots"):
            os.makedirs("screenshots")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshots/screenshot_{timestamp}.png"
        pyautogui.screenshot(filename)
        print(f"Screenshot saved: {filename}")
    
    def move_mouse(self, x, y, screen_w, screen_h):
        # Convert camera coordinates (x, y) to screen coordinates.
        # Assuming x, y are normalized [0, 1] or need scaling
        # Camera is 640x480 usually.
        # Frame coordinates: x (0-w_cam), y (0-h_cam)
        
        # Interpolation / Mapping
        # Use a "Frame Reduction" to reach corners easily
        frame_r = 100 # Frame Reduction
        cam_w, cam_h = 640, 480
        
        # Screen dimensions
        sx, sy = pyautogui.size()
        
        # Clamp coordinates to the reduced frame
        if x < frame_r: x = frame_r
        if x > cam_w - frame_r: x = cam_w - frame_r
        if y < frame_r: y = frame_r
        if y > cam_h - frame_r: y = cam_h - frame_r
        
        # Map to screen
        screen_x =  np.interp(x, (frame_r, cam_w - frame_r), (0, sx))
        screen_y =  np.interp(y, (frame_r, cam_h - frame_r), (0, sy))
        
        # Smoothing could be added here (moving average) but basic version first
        # Invert X for mirror effect
        screen_x = sx - screen_x 
        
        pyautogui.moveTo(screen_x, screen_y)

    def click(self):
        pyautogui.click()
