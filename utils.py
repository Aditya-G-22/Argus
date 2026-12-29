# ============================================================
# Argus utils — shared helpers and constants
#
# Small bits used across the other files: Windows window controls
# (to minimise/restore the terminal), a screenshot->base64 helper,
# and the screen-size / scaling math.
# ============================================================

# ------------------------------------------------------------
# Imports
# ------------------------------------------------------------
import ctypes                    # lets Python call Windows system functions directly
import io                        # in-memory byte buffer (so we don't write a temp file)
import base64                    # encode the screenshot bytes into text for the model
import pyautogui                 # used here just to read the real screen size

# ------------------------------------------------------------
# Windows handles + constants
# ------------------------------------------------------------
# handles to two core Windows libraries we call into
kernel32 = ctypes.windll.kernel32
user32 = ctypes.windll.user32

# "ShowWindow" command codes (Windows constants): 6 = minimise, 9 = restore
SW_MINIMIZE = 6
SW_RESTORE = 9
# hard cap on how many steps the agent takes per goal, so it can't loop forever
MAX_STEPS = 5

# ------------------------------------------------------------
# get_terminal_hwnd — find our own terminal window
# ------------------------------------------------------------
# returns the handle (hwnd) of our terminal, so main.py can minimise/restore it
def get_terminal_hwnd() :
    hwnd = kernel32.GetConsoleWindow()   # the console window this program is running in

    # if there's no visible console (e.g. launched from some IDEs), fall back to
    # whatever window is currently in front
    if not hwnd or not user32.IsWindowVisible(hwnd) :
        hwnd = user32.GetForegroundWindow()
    return hwnd

# ------------------------------------------------------------
# pil_to_base64 — turn a screenshot into a text string
# ------------------------------------------------------------
# Convert PIL image directly to base64 in memory
def pil_to_base64(img) :
    buffer = io.BytesIO()            # a fake "file" that lives in memory
    img.save(
        buffer, format = "PNG"       # write the image into that buffer as PNG bytes
    )
    # turn those raw bytes into a base64 text string the model / API can accept
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

# ------------------------------------------------------------
# Screen size + scaling math
# ------------------------------------------------------------
# get the real screen width and height
width = pyautogui.size()[0]
height = pyautogui.size()[1]

# calculate half dimensions and resize
new_width =  width  // 2
new_height = height  // 2

# compute the scale we need to do get the actual co-ordinates
# (the model sees the half-size image, so multiply its coords by this to get real pixels)
scale_x = width / new_width
scale_y = height / new_height
