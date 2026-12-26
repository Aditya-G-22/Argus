import requests
import base64
import io
import pyautogui
from PIL import Image
import re
import time
import ctypes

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

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break

    hwnd = get_terminal_hwnd()
    if hwnd :
        user32.ShowWindow(hwnd, SW_MINIMIZE)
        time.sleep(0.4)

    step = 0
    history = []

    try :
        while step < MAX_STEPS : 
            # capture screenshot in memory 
            screenshot = pyautogui.screenshot()
            resize_img = screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)

            image_str = pil_to_base64(resize_img)
            action_history = "\n".join(history)

            prompt = f"""
            You are a GUI agent. You are given a task, your action history, and a screenshot of the current screen. 
            You need to perform the next action to complete the task.

            ## Output Format
            Thought: ...
            Action: ...

            ## Action Space
            click(start_box='<|box_start|>(x1,y1)<|box_end|>')
            left_double(start_box='<|box_start|>(x1,y1)<|box_end|>')
            right_single(start_box='<|box_start|>(x1,y1)<|box_end|>')
            drag(start_box='<|box_start|>(x1,y1)<|box_end|>', end_box='<|box_start|>(x3,y3)<|box_end|>')
            hotkey(key='ctrl c') # Split keys with a space and use lowercase. Do not use more than 3 keys in one hotkey.
            type(content='xxx') # If you want to submit the typed text, end content with \n.
            scroll(start_box='<|box_start|>(x1,y1)<|box_end|>', direction='down or up or right or left')
            wait() # Sleep for 5s and take a screenshot to check for changes.
            finished() # The task is complete. Output this the moment the current screenshot shows the task is already done.
            call_user() # Call the user when the task is unsolvable or you need their help.

            ## Action History
            These are the actions you have already taken, in order:
            {action_history}

            ## Note
            - Use English in the `Thought` part.
            - FIRST, look at the CURRENT screenshot and compare it against the task. Decide whether the task is ALREADY complete. If the screenshot already shows the task done, output `finished()` and nothing else.
            - Judge the state from what the CURRENT screenshot shows, not from your plan or your action history. If an earlier action already produced the result (for example, the window you were told to open is already visible), the task is done — do not repeat that action and do not undo it.
            - If the task is NOT complete, generate a well-defined and practical strategy in the `Thought` part, summarizing your next move and its objective, then output exactly ONE next action.

            ## User Instruction
            {goal}
            """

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
    finally :
        if hwnd :
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)