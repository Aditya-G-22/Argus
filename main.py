import time
from utils import get_terminal_hwnd, SW_MINIMIZE, user32, SW_RESTORE, MAX_STEPS
from executor import run_task
from planner import plan_task

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break
    
    hwnd = get_terminal_hwnd()
    if hwnd :
        user32.ShowWindow(hwnd, SW_MINIMIZE)

    try : 
        description = "Nothing has happened yet, fresh desktop"
        countr = 0
        while countr < MAX_STEPS :
            next_goal = plan_task(goal, description)

            if next_goal == "DONE" :
                break
       
            description, finished = run_task(next_goal)
            countr += 1
    
    finally :
        if hwnd :
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)