import requests, json
from tools import tools, tools_runner

class MyLLM:

    def __init__(self, ai_token, completion_url):
        self._token = ai_token
        self._completion_url = completion_url
        self._messages = [
            {
                "role": "system",
                "content": "Ты отвечаешь коротко, дружелюбно",
            }
        ]

    def _send_request_sync(self, messages, tools = None):
        resp = requests.post(
            self._completion_url,
            headers={
                "Authorization": f"Bearer {self._token}"
            },
            json={
                "model": "glm-5.3-flash",
                "messages": messages,
                "tools": tools or [],
                "temperature": 0,
            },
        )
        resp.raise_for_status()

        return resp.json()


    def _summarize(self):
        olds, last = self._messages[:-3], self._messages[-3:]

        resp = self._send_request_sync(
            [{
                "role": "user",
                "content": f"Выпиши очень коротко факты без воды и небольшие референсы из контекста {json.dumps(olds)}"
            }]
        )

        if len(resp["choices"]) > 0:
            content = resp["choices"][0]["message"]["content"]

            self._messages = [
                {
                    "role": "assistant",
                    "content": content,
                },
                *last,
            ]


    def _send_request_stream(self, messages, tools = None):
        resp = requests.post(
            self._completion_url,
            headers={
                "Authorization": f"Bearer {self._token}"
            },
            json={
                "model": "glm-5.3-flash",
                "messages": messages,
                "tools": tools or [],
                "temperature": 0,
                "stream": True
            },
            stream=True,
        )
        resp.raise_for_status()

        for line in resp.iter_lines(chunk_size=32):
            if not line.startswith(b"data:"):
                continue

            chunk = line[5:].strip()

            if chunk == b"[DONE]":
                break

            yield json.loads(chunk.decode("utf8"))


    def send_message(self, text):
        self._messages.append(
            {
                "role": "user",
                "content": text,
            }
        )

        prompt_token = 0
        for _ in range(100):
            content = ""
            tool_calls = {}
            
            for data in self._send_request_stream(self._messages, tools):
                if len(data["choices"]) < 1:
                    continue

                usage = data.get("usage")
                if usage:
                    prompt_token = usage["prompt_tokens"]
                    print(prompt_token)
                   
                
                delta = data["choices"][0]["delta"]
                cnt = delta.get("content")
                if cnt:
                    content += cnt
                    yield cnt

                new_calls = delta.get("tool_calls", [])
                for call in new_calls:
                    if call["index"] not in tool_calls:
                        tool_calls[call["index"]] = {
                            "id": "",
                            "type": "function",
                            "function": {
                                "name": "",
                                "arguments": ""
                            }
                        }

                    tool_calls[call["index"]]["id"] += call["id"]
                    tool_calls[call["index"]]["function"]["name"] += call["function"]["name"]
                    tool_calls[call["index"]]["function"]["arguments"] += call["function"]["arguments"]

                    
            self._messages.append({
                "role": "assistant",
                "content": content,
                "tool_calls": list(tool_calls.values())
            })
            
            if not tool_calls:
                if prompt_token > 300:
                    print("пошла суммаризация")
                    self._summarize()
                break

            for call in tool_calls.values():
                func = tools_runner.get(call["function"]["name"])
                result = func(
                    **json.loads(call["function"]["arguments"])
                )
                self._messages.append({
                    "role": "tool",
                    "content": json.dumps(result),
                    "tool_call_id": call["id"]
                })

    