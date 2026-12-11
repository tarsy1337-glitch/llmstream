import requests


def get_weather(city):
    print("ВЫЗОВ ТУЛЗЫ ДЛЯ ПОГОДЫ")
    resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city, 
            "count": 1,
            "language": "ru"
        }
    )

    if not resp.ok:
        return

    try:
        data = resp.json()
    except requests.JSONDecodeError:
        return

    if "results" not in data:
        return

    if len(data["results"]) < 1:
        return

    city_data = data["results"][0]
   
    resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": city_data["latitude"],
            "longitude": city_data["longitude"],
            "current": "temperature_2m"
        }
    )

    if not resp.ok:
        return

    try:
        data = resp.json()
    except requests.JSONDecodeError:
        return

    if "current" not in data or "current_units" not in data:
        return

    return {
        "temp": data["current"]["temperature_2m"],
        "temp_unit": data["current_units"]["temperature_2m"]
    }    


def calc(expr):
    print("ВЫЗОВ ТУЛЗЫ КАЛЬКУЛЯТОР")
    return eval(expr)


tools_runner = {
    "calc": calc,
    "get_weather": get_weather,
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Вернуть текущую погоду по городу",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calc",
            "description": "Исполнить математическое выражение в синтаксисе Python",
            "parameters": {
                "type": "object",
                "properties": {"expr": {"type": "string"}},
                "required": ["expr"],
                "additionalProperties": False,
            },
        },
    }
]
