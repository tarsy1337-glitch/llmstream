import requests, json
from tools import tools, tools_runner
from rag import get_fragments, search_fragments


class MyLLM:

    def __init__(self, ai_token, completion_url, docs_dir):
        self._token = ai_token
        self._completion_url = completion_url
        self._messages = [
            {
                "role": "system",
                "content": "Ты отвечаешь коротко, дружелюбно",
            }
        ]
        self._fragments = get_fragments(docs_dir)

    def _send_request(self, messages, tools = None):
        resp = requests.post(
            self._completion_url,
            headers={
                "Authorization": f"Bearer {self._token}"
            },
            json={
                "model": "glm-5.3-flash",
                "messages": messages,
                "tools": tools or [],
                "temperature": 0
            }
        )
        resp.raise_for_status()
        return resp.json()

    def _make_user_message(self, text):
        should_use = False
        fragments_titles = "|".join([frag["title"] for frag in self._fragments])
        data = self._send_request(
            [
                {
                    "role": "user",
                    "content": f"ОТВЕТЬ ТОЛЬКО 1 или 0! СТРОГО. Нужно ли для запроса пользователя \"{text}\" использовать rag с такими разделами - {fragments_titles}"
                }
            ]
        )

        if len(data["choices"]) > 0:
            answer = data["choices"][0]["message"]["content"]
            if answer == "1":
                should_use = True
        
        if should_use:
            fragments = search_fragments(text, self._fragments)
            prompt = f"{text}, ответь по фрагментам если необходимо, не указывай никаких ссылок и референсов, просто отвечай на запрос {json.dumps(fragments)}"
        else:
            prompt = text
        
        self._messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

    def send_message(self, text):

        self._make_user_message(text)

        for _ in range(100):
            data = self._send_request(self._messages, tools)
            if len(data["choices"]) < 1:
                return None

            choice = data["choices"][0]
            message = choice["message"]

            self._messages.append(message)

            if message["content"]:
                yield message["content"]

            if choice["finish_reason"] == "stop":
                break

            if choice["finish_reason"] == "tool_calls":
                for call in message["tool_calls"]:
                    func = tools_runner.get(call["function"]["name"])
                    result = func(
                        **json.loads(call["function"]["arguments"])
                    )
                    self._messages.append({
                        "role": "tool",
                        "content": json.dumps(result),
                        "tool_call_id": call["id"]
                    })
            else:
                print("ЧТО-ТО НЕ ТАК", data)
                break

    