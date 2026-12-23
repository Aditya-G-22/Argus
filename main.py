import requests
import base64
import io
import pyautogui
from PIL import Image
import json
import time

MAX_STEPS = 10

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break
    step = 0

    while step < MAX_STEPS : 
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

        prompt = f"""
        You are an agent that controls a Windows computer by looking at screenshots and choosing actions.

        Your goal: {goal}

        You are given a screenshot of the current screen. Decide the single next action that moves toward the goal. If the goal is already achieved, respond with the done action.

        Respond with ONLY one action as JSON, in one of these forms:
        - Click something:  {{"action": "click", "point_2d": [x, y]}}
        - Type text:        {{"action": "type", "text": "the text to type"}}
        - Press a key:      {{"action": "key", "key": "enter"}}
        - Goal is complete: {{"action": "done"}}

        The point_2d values are pixel coordinates in the screenshot. Output only the JSON, nothing else.
        """

        image_dict = {
            "model" : "qwen2.5vl:7b",
            "prompt" : prompt,
            "format" : "json",
            "images" : [image_str],
            "stream" : False 
        }

        response = requests.post(url = "http://localhost:11434/api/generate", json = image_dict)

        string = response.json()["response"]
        data = json.loads(string)
        print(data)

        # get the real screen width and height
        width, height = pyautogui.size()

        # compute the scale we need to do get the actual co-ordinates
        scale_x = width / new_width
        scale_y = height / new_height

        if data["action"] == "click" :
            coordinates = data["point_2d"]

            # define x and y values
            x = int(coordinates[0])
            y = int(coordinates[1])

            # actual x and y co-ordinates
            scaled_x = int(x * scale_x)
            scaled_y = int(y * scale_y)

            pyautogui.doubleClick(scaled_x, scaled_y)

        elif data["action"] == "type" :
            text = data["text"]
            pyautogui.write(text)

        elif data["action"] == "key" :
            key = data["key"]
            pyautogui.press(key)

        elif data["action"] == "done" :
            print("Done !!")
            break
        step += 1
        time.sleep(1.5)