import os
from dotenv import load_dotenv

from llm import MyLLM

load_dotenv()
token = os.environ.get("AI_KEY")

llm = MyLLM(
    token,
    "https://gptunnel.ru/v1/chat/completions"
)
from time import sleep
def main():
    while True:
        inp = input("@> ")
        if not inp or inp == "q":
            break

        response = llm.send_message(inp)
        for content in response:
            sleep(0.1)
            print(content, end="")
        print()

if __name__ == "__main__":
    main()
