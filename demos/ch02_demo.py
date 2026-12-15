"""Chapter 2 demonstrations: Listing 2.1.

Generated from the chapter, so it matches the printed code.
Run it from the folder that contains demos/ and lib/:
    python demos/ch02_demo.py
"""


# ---- Listing 2.1 ----
import json


def get_weather(city):
    return {"city": city, "forecast": "rain"}


TOOLS = {"get_weather": get_weather}


class ScriptedModel:
    """Stands in for an LLM by returning prepared replies in order."""

    def __init__(self, replies):
        self.replies = iter(replies)

    def complete(self, messages):
        return next(self.replies)


def run(model, task, tools, max_steps=5):
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = json.loads(model.complete(messages))
        if "answer" in reply:
            return reply["answer"]
        result = tools[reply["tool"]](**reply["args"])
        messages.append({"role": "assistant", "content": json.dumps(reply)})
        messages.append({"role": "tool", "content": json.dumps(result)})
    return "Stopped: step limit reached"


model = ScriptedModel([
    '{"tool": "get_weather", "args": {"city": "Menlo Park"}}',
    '{"answer": "Yes, bring an umbrella."}',
])
print(run(model, "Do I need an umbrella in Menlo Park today?", TOOLS))
