import time
from utils import get_terminal_hwnd, SW_MINIMIZE, user32, SW_RESTORE
from executor import run_task

while True : 
    goal = input("What do you want the agent to do? : ")

    if goal == "exit" :
        break

    hwnd = get_terminal_hwnd()
    if hwnd :
        user32.ShowWindow(hwnd, SW_MINIMIZE)
        time.sleep(0.4)

    try : 
        run_task(goal)
    
    finally :
        if hwnd :
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)