import requests
import pyautogui
import re
import time
from PIL import Image
from utils import MAX_STEPS, new_width, new_height, scale_x, scale_y, pil_to_base64
from prompt import SYSTEM_PROMPT

def run_task(goal) :
    step = 0
    history = []

    while step < MAX_STEPS : 
        # capture screenshot in memory 
        screenshot = pyautogui.screenshot()
        resize_img = screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)

        image_str = pil_to_base64(resize_img)
        action_history = "\n".join(history)

        prompt = SYSTEM_PROMPT.format(action_history = action_history, goal = goal)      

        image_dict = {
            "model" : "ui-tars",
            "prompt" : prompt,
            "images" : [image_str],
            "stream" : False 
        }


        response = requests.post(url = "http://localhost:11434/api/generate", json = image_dict)

        string = response.json()["response"]
        parts = string.split("Action: ")
        if len(parts) >= 2 :
            action = parts[1]
            history.append(action)
            name_of_the_action = action.split("(")[0]

            if name_of_the_action == "click" :
                coordinates = re.findall(r"\d+", action) 
                print(coordinates)           

                # define x and y values
                x = int(coordinates[0])
                y = int(coordinates[1])

                # actual x and y co-ordinates
                scaled_x = int(x * scale_x)
                scaled_y = int(y * scale_y)

                pyautogui.click(scaled_x, scaled_y)

            elif name_of_the_action == "left_double" :
                coordinates = re.findall(r"\d+", action)            
                
                # define x and y values
                x = int(coordinates[0])
                y = int(coordinates[1])
                
                # actual x and y co-ordinates
                scaled_x = int(x * scale_x)
                scaled_y = int(y * scale_y)
                
                pyautogui.doubleClick(scaled_x, scaled_y)

            elif name_of_the_action == "right_single" :
                coordinates = re.findall(r"\d+", action)            
                
                # define x and y values
                x = int(coordinates[0])
                y = int(coordinates[1])
                
                # actual x and y co-ordinates
                scaled_x = int(x * scale_x)
                scaled_y = int(y * scale_y)
                
                pyautogui.rightClick(scaled_x, scaled_y)

            elif name_of_the_action == "type" :
                after = action.split("content='")[1]
                content = after.split("'")[0]
                pyautogui.write(content)

            elif name_of_the_action == "hotkey" :
                after = action.split("key='")[1].split("'")[0]
                keys = after.split()
                pyautogui.hotkey(*keys)

            elif name_of_the_action == "finished" :
                print("Done !!")
                break

        else :
            print(string)
        step += 1
        time.sleep(1.5)
