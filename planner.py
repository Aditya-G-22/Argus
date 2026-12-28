from dotenv import load_dotenv
import os
from groq import Groq
from prompt import PLANNER_PROMPT

load_dotenv()

client = Groq(api_key= os.getenv("GROQ_API_KEY"))

def plan_task(goal, description) : 

    response = client.chat.completions.create(
        model = "openai/gpt-oss-120b",
        messages=[{
            "role" : "system",
            "content" : PLANNER_PROMPT,

        },
        {
            "role" : "user",
            "content" : f"Overall goal {goal} : Current Screen Details {description}"
        }]
    )

    answer = response.choices[0].message.content
    status = answer.strip()


    return status

if __name__ == "__main__" :
    print(plan_task("open notepad and type hello world", "Notepad is open with 'hello world' typed in it"))