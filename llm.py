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
                "temperature": 0,
                "stream": True,
            },
            stream=True
        )
        resp.raise_for_status()

        for line in resp.iter_lines(chunk_size=64):
            if not line.startswith(b"data:"):
                continue
            chunk = line[5:].strip()
            if chunk == b"[DONE]":
                return
            yield json.loads(chunk)

    def send_message(self, text):
        self._messages.append(
            {
                "role": "user",
                "content": text,
            }
        )

        for i in range(50):
            content = ""
            tool_calls = {}
            for data in self._send_request(self._messages, tools):
                if len(data["choices"]) < 1:
                    continue

                delta = data["choices"][0]["delta"]
                
                chunk_content = delta.get("content")
                if chunk_content:
                    content += chunk_content
                    yield chunk_content

                for call in delta.get("tool_calls", []):
                    idx = call["index"]
                    if idx not in tool_calls:
                        tool_calls[idx] = {
                            "id": "",
                            "type": "function",
                            "function": {
                                "name": "",
                                "arguments": "",
                            }
                        }

                    tool_calls[idx]["id"] += call["id"]
                    func = call.get("function", {})
                    if func.get("name"):
                        tool_calls[idx]["function"]["name"] += func["name"]
                    if func.get("arguments"):
                        tool_calls[idx]["function"]["arguments"] += func["arguments"]

            self._messages.append({
                "role": "assistant",
                "content": content,
            })
            if not tool_calls:
                break

            self._messages.append({
                "role": "assistant",
                "content": "",
                "tool_calls": [tool_calls[i] for i in sorted(tool_calls.keys())]
            })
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
            
        yield "\n"

    