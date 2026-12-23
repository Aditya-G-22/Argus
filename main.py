import requests
import base64
import io
import pyautogui
from PIL import Image
import json

# capture screenshot in memory 
screenshot = pyautogui.screenshot()

# calculate half dimensions and resize 
new_width =  screenshot.width // 2
new_height = screenshot.height // 2
resize_img = screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)

# Convert PIL image directly to base64 in memory
def pil_to_base64(img) :
    buffer = io.BytesIO()
    img.save(
        buffer, format = "PNG"
    )
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

image_str = pil_to_base64(resize_img)

prompt = """
Point to the folder named Aditya on the desktop. 
Output only its center coordinates as JSON: [{"point_2d": [x, y], "label": "Folder"}]
"""

image_dict = {
    "model" : "qwen2.5vl:7b",
    "prompt" : prompt,
    "format" : "json",
    "images" : [image_str],
    "stream" : False 
}

response = requests.post(url = "http://localhost:11434/api/generate", json = image_dict)

# parse out the co-ordinates from model response
string = response.json()["response"]
points = json.loads(string)
coordinates = points["point_2d"]

# define x and y values
x = int(coordinates[0])
y = int(coordinates[1])

# get the real screen width and height
width, height = pyautogui.size()

# compute the scale we need to do get the actual co-ordinates
scale_x = width / new_width
scale_y = height / new_height

# actual x and y co-ordinates
scaled_x = int(x * scale_x)
scaled_y = int(y * scale_y)


pyautogui.doubleClick(scaled_x, scaled_y)