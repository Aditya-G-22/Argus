from dotenv import load_dotenv
import os
from groq import Groq
import json
from prompt import PLANNER_PROMPT

load_dotenv()

client = Groq(api_key= os.getenv("GROQ_API_KEY"))

def plan_task(goal) : 

    response = client.chat.completions.create(
        model = "openai/gpt-oss-120b",
        messages=[{
            "role" : "system",
            "content" : PLANNER_PROMPT,

        },
        {
            "role" : "user",
            "content" : goal
        }]
    )

    answer = response.choices[0].message.content
    steps = json.loads(answer)

    return steps

if __name__ == "__main__" :
    print(plan_task("open file explorer and search for downloads"))