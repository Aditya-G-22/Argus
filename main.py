import requests
import base64
import io
import pyautogui
from PIL import Image
import re
import time

MAX_STEPS = 10

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break
    step = 0
    history = []

    while step < MAX_STEPS : 
        # capture screenshot in memory 
        screenshot = pyautogui.screenshot()


        # calculate half dimensions and resize 
        new_width =  (screenshot.width * 2) // 3
        new_height = (screenshot.height * 2) // 3
        resize_img = screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # get the real screen width and height
        width, height = pyautogui.size()

        # compute the scale we need to do get the actual co-ordinates
        scale_x = width / new_width
        scale_y = height / new_height

        # Convert PIL image directly to base64 in memory
        def pil_to_base64(img) :
            buffer = io.BytesIO()
            img.save(
                buffer, format = "PNG"
            )
            return base64.b64encode(buffer.getvalue()).decode("utf-8")

        image_str = pil_to_base64(resize_img)
        action_history = "\n".join(history)

        prompt = f"""You are a GUI agent. 
        You are given a task, your past actions, and screenshots of the screen. 
        You need to perform the next action to complete the task.

        ## Output Format
        Thought: ...
        Action: ...

        ## Action Space
        click(start_box='<|box_start|>(x1,y1)<|box_end|>')
        left_double(start_box='<|box_start|>(x1,y1)<|box_end|>')
        right_single(start_box='<|box_start|>(x1,y1)<|box_end|>')
        drag(start_box='<|box_start|>(x1,y1)<|box_end|>', end_box='<|box_start|>(x3,y3)<|box_end|>')
        hotkey(key='ctrl c')
        type(content='xxx')
        scroll(start_box='<|box_start|>(x1,y1)<|box_end|>', direction='down or up or right or left')
        wait()
        finished()
        call_user()

        ## Action History
        These are actions you have already taken, in order. Do NOT repeat an action that already worked — look at the current screenshot and decide the NEXT step. If the task is already done, output finished().
        {action_history}

        ## Note
        - Use English in the `Thought` part.
        - Write a small plan and summarize your next action in one sentence in the `Thought` part.

        ## User Instruction
        {goal}
        """

            
        image_dict = {
            "model" : "ui-tars",
            "prompt" : prompt,
            "images" : [image_str],
            "options" : {"num_ctx" : 8192},
            "stream" : False 
        }


        response = requests.post(url = "http://localhost:11434/api/generate", json = image_dict)
        print(response.json())

        string = response.json()["response"]
        parts = string.split("Action: ")
        if len(parts) >= 2 :
            action = parts[1]
            history.append(action)
            name_of_the_action = action.split("(")[0]

            if name_of_the_action == "click" :
                coordinates = re.findall(r"\d+", action)            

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

            # elif data["action"] == "type" :
            #     text = data["text"]
            #     pyautogui.write(text)

            # elif data["action"] == "key" :
            #     key = data["key"]
            #     pyautogui.press(key)

            elif name_of_the_action == "finished" :
                print("Done !!")
                break

        else :
            print(string)
        step += 1
        time.sleep(1.5)