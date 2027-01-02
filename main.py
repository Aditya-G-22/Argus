# ============================================================
# Argus main loop — the conductor
#
# This is the file you actually run. It takes a goal from you, then loops:
# ask the planner for the next step -> carry that step out -> tell the planner
# what happened, round after round, until the planner says DONE (or we hit
# the step limit).
# ============================================================

# ------------------------------------------------------------
# Imports
# ------------------------------------------------------------
import time                     # for the small pauses while launching apps
import pyautogui                # to type text / press keys for the deterministic steps
from utils import get_terminal_hwnd, SW_MINIMIZE, user32, SW_RESTORE, MAX_STEPS
from executor import run_task   # runs ONE vision-based action (click, scroll, drag...)
from planner import plan_task, init_messages  # the "brain" that decides each next step

# keep taking goals forever, one task after another, until the user types "exit"
while True :
    goal = input("What do you want the agent to do? : ")

    # a simple way to quit the program
    if goal == "exit" :
        break

    # ------------------------------------------------------------
    # minimise our terminal so it's not in front of the agent's work
    # ------------------------------------------------------------
    # find our own terminal window and minimise it, so it isn't sitting in front of
    # whatever app the agent is about to work on (and screenshots stay clean)
    hwnd = get_terminal_hwnd()
    if hwnd :
        user32.ShowWindow(hwnd, SW_MINIMIZE)

    # try/finally: no matter what happens below (even a crash), the finally block
    # always runs so we never leave the terminal stuck minimised
    try :
        # start a fresh conversation with the planner for this goal (system prompt + goal)
        messages = init_messages(goal)
        countr = 0

        # run at most MAX_STEPS steps, so a confused agent can't loop forever
        while countr < MAX_STEPS :

            # ask the planner what to do next, given the whole history so far
            next_goal = plan_task(messages)
            print(next_goal)       # print the planner's decision so we can follow along

            # save the planner's own answer into the conversation (its "assistant" turn)
            messages.append({
                "role" : "assistant",
                "content" : next_goal
            })

            # the planner replies DONE once it believes the goal is achieved — stop here
            if next_goal == "DONE" :
                break

            if next_goal.startswith("FAILED:") :
                reason = next_goal.removeprefix("FAILED:").strip()
                print(f"Agent couldn't finish : {reason}")
                break

            # ------------------------------------------------------------
            # the planner's answer is one of a few kinds; work out which one
            # ------------------------------------------------------------

            # LAUNCH: open an app reliably with the keyboard (Win -> type name -> Enter)
            try :
                if next_goal.startswith("LAUNCH:") :
                    app_name = next_goal.removeprefix("LAUNCH:").strip()  # pull out the app name
                    pyautogui.press("win")        # open the Start menu (its search box is focused)
                    time.sleep(0.5)               # wait for the menu to actually appear
                    pyautogui.write(app_name)     # type the app name into search
                    time.sleep(1)                 # wait for the result before hitting Enter
                    pyautogui.press("enter")      # launch the top result
                    
                    opened = False
                    i = 0

                    for i in range(25) :
                        if any(app_name.lower() in t.lower() for t in pyautogui.getAllTitles()) :
                            opened = True
                            break
                        time.sleep(0.2)

                    if opened :
                        description = f"{app_name} was launched"   # what we'll report back to the planner
                    else :
                        description = f"{app_name} did not open"
                        
                # HOTKEY: press a keyboard shortcut deterministically (e.g. ctrl s, alt f4)
                elif next_goal.startswith("HOTKEY:") :
                    hotkey = next_goal.removeprefix("HOTKEY:").strip()  # e.g. "ctrl s"
                    keys = hotkey.split()                               # -> ["ctrl", "s"]
                    pyautogui.hotkey(*keys)                             # press them together
                    description = f"pressed {hotkey}"

                # TYPE: type exact text into whatever field is already open/focused
                elif next_goal.startswith("TYPE:") :
                    text = next_goal.removeprefix("TYPE:").strip()
                    pyautogui.write(text)
                    description = f"{text} was typed into that field"

                # anything else = a normal sub-task that needs the eyes/hands of the vision model
                else :
                    description, finished = run_task(next_goal, countr)
            except Exception as e :
                description = f"That step failed with an error : {e}"

            countr += 1   # one more step used up
            # record what actually happened as the planner's "user" turn, so next round
            # it can see the result of the step it just asked for
            messages.append({
                "role" : "user",
                "content" : description
            })

        else :
            print("Hit the step limit without finishing....")

    # ------------------------------------------------------------
    # always runs (success OR crash): restore the terminal
    # ------------------------------------------------------------
    finally :
        if hwnd :
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
