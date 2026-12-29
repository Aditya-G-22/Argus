# ============================================================
# Argus planner — the "brain"
#
# Talks to a cloud model (Groq's gpt-oss-120b) that CANNOT see the screen.
# It reads the running conversation (the goal + everything that has happened)
# and returns the single next step: a LAUNCH / TYPE / HOTKEY directive,
# a sub-task, or DONE.
# ============================================================

# ------------------------------------------------------------
# Imports
# ------------------------------------------------------------
from dotenv import load_dotenv     # loads secrets from the .env file
import os                          # to read the API key out of the environment
from groq import Groq              # the Groq API client
from prompt import PLANNER_PROMPT  # the big instruction sheet telling the planner its job

load_dotenv()   # pull the variables from .env into the environment

# create the Groq client using the key kept in .env (never hard-code the key in here —
# the repo is public, a leaked key gets scraped within minutes)
client = Groq(api_key= os.getenv("GROQ_API_KEY"))

# ------------------------------------------------------------
# init_messages — start a fresh conversation for a new goal
# ------------------------------------------------------------
# builds the STARTING conversation: the system prompt + the user's goal.
# main.py then keeps appending to this list as the task runs, so the planner remembers.
def init_messages(goal) :
    message = [{
        "role" : "system",
        "content" : PLANNER_PROMPT
    },
    {
        "role" : "user",
        "content" : f"Overall goal {goal}"
    }]

    return message

# ------------------------------------------------------------
# plan_task — ask the planner for the next decision
# ------------------------------------------------------------
# send the current conversation to the planner and get back its next step
def plan_task(message) :

    # hand the whole message list to the model and let it reply
    response = client.chat.completions.create(
        model = "openai/gpt-oss-120b",
        messages= message
    )

    answer = response.choices[0].message.content   # the raw text the planner replied with
    status = answer.strip()                         # trim stray spaces / newlines around it


    return status

# ------------------------------------------------------------
# quick manual test — run "python planner.py" on its own to
# sanity-check the planner in isolation, without the full loop
# ------------------------------------------------------------
if __name__ == "__main__" :
    print(plan_task(init_messages("open notepad and type hello world")))
