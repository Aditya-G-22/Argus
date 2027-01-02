# ============================================================
# Argus executor — the "hands and eyes" of the agent
#
# The planner (planner.py) decides WHAT to do next. This file carries ONE
# step out: it screenshots the screen, asks the local vision model (UI-TARS)
# WHERE/HOW to act, then actually moves the mouse / types to do it.
# One call to run_task() = one action.
# ============================================================

# ------------------------------------------------------------
# Imports
# ------------------------------------------------------------
import requests                 # used to POST the screenshot to the local Ollama server
import pyautogui                # moves the mouse, types, and grabs screenshots
import re                       # pulls the coordinate numbers out of UI-TARS's text reply
import time                     # small pauses (give the screen a moment to catch up)
from PIL import Image           # resize the screenshot before sending it
from PIL import ImageChops      # subtract two images to see what changed between them
from PIL import ImageStat       # turn that pixel difference into a single number
from utils import new_width, new_height, scale_x, scale_y, pil_to_base64
from prompt import SYSTEM_PROMPT  # the instructions we hand UI-TARS on every call


def run_task(goal, counter) :

    # ------------------------------------------------------------
    # 1. Grab what's on screen right now (our "before" picture)
    # ------------------------------------------------------------
    # capture screenshot in memory
    screenshot = pyautogui.screenshot()

    # shrink to half size so the model runs faster and uses less memory
    resize_img = screenshot.resize((new_width, new_height), Image.Resampling.LANCZOS)

    # save a copy to disk, handy for debugging / seeing exactly what the model saw
    resize_img.save(f"Step{counter}.png")

    # ------------------------------------------------------------
    # 2. Package the screenshot + instructions and send to UI-TARS
    # ------------------------------------------------------------
    # the model can't take a raw image, so encode it into a base64 text string
    image_str = pil_to_base64(resize_img)

    # drop the current sub-goal into the system prompt so the model knows the target
    prompt = SYSTEM_PROMPT.format(goal = goal)

    # the request body Ollama expects. temperature 0 = as un-random as possible, so the
    # same screen gives the same action instead of creative (hallucinated) guesses
    image_dict = {
        "model" : "ui-tars",
        "prompt" : prompt,
        "images" : [image_str],
        "stream" : False,
        "options" : {"temperature" : 0}
    }


    # fire the request at the local Ollama server running on this machine
    timee = time.time()
    response = requests.post(url = "http://localhost:11434/api/generate", json = image_dict)
    print(f"UI-TARS inference : {time.time() - timee:.2f}s")

    # ------------------------------------------------------------
    # 3. Read the model's reply and split it into its two halves
    # ------------------------------------------------------------
    # UI-TARS answers in the shape: "<thought about the screen> Action: <command>"
    string = response.json()["response"]
    parts = string.split("Action: ")

    # only proceed if the reply actually had an "Action:" part (len 2 = thought + action)
    if len(parts) >= 2 :
        thoughts = parts[0]        # everything the model "said" about the screen
        print(thoughts)            # print the reasoning so we can watch it think, live
        action = parts[1]          # the actual command, e.g. click(start_box='(100,200)')
        print(action)              # print the chosen action so we see exactly what it'll do

        # the action name is whatever comes before the "(" — "click", "scroll", "type"...
        name_of_the_action = action.split("(")[0]

        # ------------------------------------------------------------
        # 4. Run whichever action the model picked
        # ------------------------------------------------------------

        # single left click at a point
        if name_of_the_action == "click" :
            coordinates = re.findall(r"\d+", action)         # pull every number out of the string

            # define x and y values  (first two numbers = the target point)
            x = int(coordinates[0])
            y = int(coordinates[1])

            # actual x and y co-ordinates  (model works in half-size; scale back up to real pixels)
            scaled_x = int(x * scale_x)
            scaled_y = int(y * scale_y)

            pyautogui.click(scaled_x, scaled_y)

        # double click (e.g. to open a file or folder)
        elif name_of_the_action == "left_double" :
            coordinates = re.findall(r"\d+", action)

            # define x and y values
            x = int(coordinates[0])
            y = int(coordinates[1])

            # actual x and y co-ordinates
            scaled_x = int(x * scale_x)
            scaled_y = int(y * scale_y)

            pyautogui.doubleClick(scaled_x, scaled_y)

        # right click (opens context menus)
        elif name_of_the_action == "right_single" :
            coordinates = re.findall(r"\d+", action)

            # define x and y values
            x = int(coordinates[0])
            y = int(coordinates[1])

            # actual x and y co-ordinates
            scaled_x = int(x * scale_x)
            scaled_y = int(y * scale_y)

            pyautogui.rightClick(scaled_x, scaled_y)

        # scroll in a direction at a point (for long pages / lists)
        elif name_of_the_action == "scroll" :
            coordinates = re.findall(r"\d+", action)

            x = int(coordinates[0])
            y = int(coordinates[1])

            scaled_x = int(x * scale_x)
            scaled_y = int(y * scale_y)

            # the scroll command also carries a direction like direction='down' — grab that word
            after = action.split("direction='")[1]
            direction = after.split("'")[0]

            # vertical uses scroll(), horizontal uses hscroll(). The sign is the direction,
            # the number (500) is how far it scrolls.
            if direction == "up" :
                pyautogui.scroll(500, x = scaled_x, y = scaled_y)
            elif direction == "down" :
                pyautogui.scroll(-500, x = scaled_x, y = scaled_y)
            elif direction == "left" :
                pyautogui.hscroll(-500, x = scaled_x, y = scaled_y)
            elif direction == "right" :
                pyautogui.hscroll(500, x = scaled_x, y = scaled_y)

        # drag from one point to another (move files, drag sliders, select text)
        elif name_of_the_action == "drag" :
            coordinates = re.findall(r"\d+", action)     # this one has FOUR numbers: start + end

            start_x = int(coordinates[0])
            start_y = int(coordinates[1])
            end_x = int(coordinates[2])
            end_y = int(coordinates[3])

            scaled_start_x = int(start_x * scale_x)
            scaled_start_y = int(start_y * scale_y)
            scaled_end_x   = int(end_x * scale_x)
            scaled_end_y   = int(end_y * scale_y)


            # go to the start, then drag to the end. duration=0.5 makes it a smooth drag so
            # apps actually register it (an instant drag often gets ignored)
            pyautogui.moveTo(scaled_start_x, scaled_start_y)
            pyautogui.dragTo(scaled_end_x, scaled_end_y, duration=0.5, button="left")

        # just pause and look again next round (used when the screen is still loading)
        elif name_of_the_action == "wait" :
            time.sleep(5)

        # type text — the text to type sits inside content='...'
        elif name_of_the_action == "type" :
            after = action.split("content='")[1]
            content = after.split("'")[0]
            pyautogui.write(content)

        # press a keyboard shortcut — the keys sit inside key='...' (e.g. key='ctrl a')
        elif name_of_the_action == "hotkey" :
            after = action.split("key='")[1].split("'")[0]
            keys = after.split()
            pyautogui.hotkey(*keys)

        # anything we don't have a branch for (including "finished") — just print the raw reply
        else :
            print(string)

        # ------------------------------------------------------------
        # 5. Did that action actually change anything? (before vs after)
        # ------------------------------------------------------------
        time.sleep(0.3)   # give the UI a moment to update before we photograph it again

        # take the "after" picture, same size as the before one so they line up
        after_image = pyautogui.screenshot().resize((new_width, new_height), Image.Resampling.LANCZOS)
        diff = ImageChops.difference(resize_img, after_image)   # subtract before from after
        magnitude = sum(ImageStat.Stat(diff).sum)               # roll it into one "how much changed" number

        # a tiny number means basically nothing moved — tell the planner this step did nothing,
        # so it doesn't just keep re-issuing the same dead action
        if magnitude < 1000000 :
            screen_changed = "No"
            thoughts = f" Action performed : {action} : Screen changed : {screen_changed} : Observation : {thoughts} (from vision model, may be wrong)"
        else :
            screen_changed = "Yes"
            thoughts = f" Action performed : {action} : Screen changed : {screen_changed} : Observation : {thoughts} (from vision model, may be wrong)"
        # ------------------------------------------------------------
        # 6. Hand the result back to the loop
        # ------------------------------------------------------------
        # if the model said "finished", return True so the loop knows this sub-task is done...
        if name_of_the_action == "finished" :
          return [thoughts, True]
        else :
            return[thoughts, False]   # ...otherwise return the thought + "not finished yet"

    # the reply had no "Action:" at all — hand back the raw text and say "not finished"
    else :
        return [string, False]