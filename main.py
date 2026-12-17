import os
from dotenv import load_dotenv
from time import sleep
from llm import MyLLM

load_dotenv()
token = os.environ.get("AI_KEY")

llm = MyLLM(
    token,
    "https://gptunnel.ru/v1/chat/completions"
)

def main():
    while True:
        inp = input("@> ")
        if not inp or inp == "q":
            break

        response = llm.send_message(inp)
        for content in response:
            print(content, end="", flush=True)
        print()

    print(llm._messages)

if __name__ == "__main__":
    main()
