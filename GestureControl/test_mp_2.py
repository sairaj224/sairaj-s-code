
try:
    from mediapipe import solutions
    print("Imported solutions successfully")
    print(solutions.hands)
except ImportError as e:
    print("Failed to import solutions:", e)

try:
    import mediapipe.python.solutions as mps
    print("Imported mediapipe.python.solutions successfully")
except ImportError as e:
    print("Failed to import mediapipe.python.solutions:", e)
