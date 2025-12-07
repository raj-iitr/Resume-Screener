import os

from groq import Groq
from dotenv import load_dotenv, dotenv_values
load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
)
def groq_infr(sys_prompt, message):
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": sys_prompt
            },
            {
                "role": "user",
                "content": message
            }
        ],
        temperature=0.7,
        max_tokens=1024,
        top_p=1,
        stream=False,
        stop=None,
    )

    return completion.choices[0].message.content



