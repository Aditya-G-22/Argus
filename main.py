import time
from utils import get_terminal_hwnd, SW_MINIMIZE, user32, SW_RESTORE
from executor import run_task
from planner import plan_task

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break

    steps = plan_task(goal)
    print(steps)
    
    hwnd = get_terminal_hwnd()
    if hwnd :
        user32.ShowWindow(hwnd, SW_MINIMIZE)
        time.sleep(0.4)

    try : 
        for sub_goal in steps :
            run_task(sub_goal)
    
    finally :
        if hwnd :
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)