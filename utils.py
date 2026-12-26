import ctypes
import io
import base64
import pyautogui

kernel32 = ctypes.windll.kernel32
user32 = ctypes.windll.user32

SW_MINIMIZE = 6
SW_RESTORE = 9
MAX_STEPS = 10

def get_terminal_hwnd() :
    hwnd = kernel32.GetConsoleWindow()

    if not hwnd or not user32.IsWindowVisible(hwnd) :
        hwnd = user32.GetForegroundWindow()
    return hwnd

# Convert PIL image directly to base64 in memory
def pil_to_base64(img) :
    buffer = io.BytesIO()
    img.save(
        buffer, format = "PNG"
    )
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

# get the real screen width and height
width = pyautogui.size()[0]
height = pyautogui.size()[1]

# calculate half dimensions and resize 
new_width =  width  // 2
new_height = height  // 2

# compute the scale we need to do get the actual co-ordinates
scale_x = width / new_width
scale_y = height / new_height