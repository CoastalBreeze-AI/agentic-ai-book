"""Generated from the book by tools/build_lib.py, following Appendix A. Do not edit."""
from dataclasses import dataclass, field
from typing import Any, Callable, Protocol


@dataclass
class ToolCall:
    id: str
    name: str
    args: Any


@dataclass
class ModelReply:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    stop_reason: str = "stop"  # or "length" or "content_filter"
    # opaque; stored untouched
    provider_data: dict = field(default_factory=dict)


class ModelError(Exception):
    """The model call failed."""


class TransientModelError(ModelError):
    """A temporary failure, such as a rate limit or server error."""


class PermanentModelError(ModelError):
    """A failure that retrying won't fix, such as an invalid API key."""


class Model(Protocol):
    def complete(self, system, messages, tools) -> ModelReply: ...


class ScriptedModel:
    """Returns prepared replies in order, or raises prepared exceptions."""

    def __init__(self, replies):
        self.replies = iter(replies)

    def complete(self, system, messages, tools):
        reply = next(self.replies, None)
        if reply is None:
            raise AssertionError("The script ran out of replies.")
        if isinstance(reply, Exception):
            raise reply
        return reply


import logging

TYPES = {"string": str, "integer": int, "number": (int, float),
         "boolean": bool, "array": list, "object": dict}


class ToolError(Exception):
    """An expected failure that the model may be able to fix."""


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    function: Callable[..., Any]

    def definition(self):
        return {"name": self.name, "description": self.description,
                "parameters": self.parameters}


def validate_args(schema, args):
    """Checks a small subset of JSON Schema. Returns a problem, or None."""
    if not isinstance(args, dict):
        return "arguments must be a JSON object"
    properties = schema.get("properties", {})
    for name in schema.get("required", []):
        if name not in args:
            return f"missing required argument '{name}'"
    for name, value in args.items():
        if "properties" in schema and name not in properties:
            return f"unknown argument '{name}'"
        spec = properties.get(name)
        if not isinstance(spec, dict):
            continue  # Nothing this small validator can check.
        kind = spec.get("type")
        expected = TYPES.get(kind) if isinstance(kind, str) else None
        if expected:
            wrong_bool = isinstance(value, bool) and expected is not bool
            if wrong_bool or not isinstance(value, expected):
                return f"argument '{name}' must be of type {kind}"
        if "enum" in spec and value not in spec["enum"]:
            return f"argument '{name}' must be one of {spec['enum']}"
    return None


def check_call(call, tools):
    """Returns a problem with this tool call, or None."""
    if not isinstance(call.name, str) or call.name not in tools:
        return (f"unknown tool '{call.name}'. "
                f"Available: {', '.join(sorted(tools))}")
    return validate_args(tools[call.name].parameters, call.args)


def execute(call, tools, max_chars=4000):
    """Runs a checked tool call. Returns (output text, is_error)."""
    try:
        output = str(tools[call.name].function(**call.args))
    except ToolError as error:
        return f"Error: {error}", True
    except Exception as error:
        logging.exception("Tool %s failed", call.name)
        return f"Error: {call.name} failed ({type(error).__name__}).", True
    if len(output) > max_chars:
        hidden = len(output) - max_chars
        output = output[:max_chars] + f"\n[truncated: {hidden} more characters]"
    return output, False


import json
import random
import time
from dataclasses import asdict


@dataclass
class Limits:
    max_steps: int = 20
    max_tokens: int = 200_000
    max_repeats: int = 3
    max_model_retries: int = 3
    max_backoff: float = 8.0


@dataclass
class RunResult:
    status: str
    answer: str = ""
    steps: int = 0
    tokens: int = 0
    system: str = ""
    messages: list = field(default_factory=list)


def call_model(model, system, messages, definitions, limits, sleep):
    """Calls the model, retrying transient failures with jittered backoff."""
    for attempt in range(limits.max_model_retries + 1):
        try:
            return model.complete(system, messages, definitions)
        except TransientModelError:
            if attempt == limits.max_model_retries:
                raise
            sleep(random.uniform(0, min(limits.max_backoff, 2 ** attempt)))


def perform(call, tools, approve):
    """Validates first, then asks for approval, then executes."""
    problem = check_call(call, tools)
    if problem:
        return f"Error: {problem}.", True
    if approve and not approve(call):
        return "Error: a person declined this action. Do not retry it.", True
    return execute(call, tools)


def run_agent(model, task, tools, system="", limits=None, approve=None,
              cancelled=None, sleep=time.sleep):
    limits = limits or Limits()
    definitions = [tool.definition() for tool in tools.values()]
    messages = [{"role": "user", "content": task}]
    step = tokens = repeats = 0
    last_outcome = None

    def result(status, answer=""):
        return RunResult(status, answer, step, tokens, system, messages)

    def add_tool_result(call, output, is_error):
        messages.append({"role": "tool", "tool_call_id": call.id,
                         "content": output, "is_error": is_error})

    while step < limits.max_steps:
        if cancelled and cancelled():
            return result("cancelled")
        step += 1
        try:
            reply = call_model(model, system, messages, definitions, limits, sleep)
        except ModelError as error:
            return result("model_error", str(error))
        tokens += reply.input_tokens + reply.output_tokens
        messages.append({"role": "assistant", "content": reply.text,
                         "tool_calls": [asdict(c) for c in reply.tool_calls],
                         "provider_data": reply.provider_data})

        over_budget = tokens > limits.max_tokens
        if over_budget or reply.stop_reason != "stop":
            # Leave no call unanswered.
            for call in reply.tool_calls:
                add_tool_result(call, "Error: not run; the run has stopped.", True)
            status = "budget_exceeded" if over_budget else "incomplete"
            return result(status, reply.text)
        if not reply.tool_calls:
            return result("completed", reply.text)

        for call in reply.tool_calls:
            output, is_error = perform(call, tools, approve)
            add_tool_result(call, output, is_error)
            args = json.dumps(call.args, sort_keys=True)
            outcome = (call.name, args, output)
            repeats = repeats + 1 if outcome == last_outcome else 1
            last_outcome = outcome
        if repeats >= limits.max_repeats:
            return result("stuck")
    return result("step_limit")


import os
import subprocess
import sys
from pathlib import Path


def workspace_tools(root):
    root = Path(root).resolve()

    def resolve(path):
        target = (root / path).resolve()
        if not target.is_relative_to(root):
            raise ToolError(f"'{path}' is outside the workspace.")
        return target

    def list_files():
        names = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts]
        return "\n".join(sorted(names)) or "(no files)"

    def read_file(path, start_line=1, max_lines=200):
        target = resolve(path)
        if not target.is_file():
            raise ToolError(f"'{path}' is not a file. Use list_files.")
        try:
            lines = target.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            raise ToolError(f"'{path}' is not UTF-8 text.") from None
        first = max(start_line, 1) - 1
        last = min(first + max(max_lines, 1), len(lines))
        text = "\n".join(lines[first:last])
        if last < len(lines):
            text += (f"\n[showing lines {first + 1}-{last} of {len(lines)}; "
                     "use start_line to read more]")
        return text

    def write_file(path, content):
        target = resolve(path)
        if target.is_dir():
            raise ToolError(f"'{path}' is a directory.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="")
        return f"Wrote {len(content)} characters to '{path}'."

    def run_tests():
        try:
            # -B avoids reusing stale bytecode.
            done = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(root)],
                cwd=root, capture_output=True, encoding="utf-8", errors="replace",
                stdin=subprocess.DEVNULL, timeout=60,
                env={**os.environ, "PYTHONUTF8": "1"})
        except subprocess.TimeoutExpired:
            raise ToolError("Tests timed out after 60 seconds. "
                            "Look for an infinite loop or a blocking call.") from None
        if "Ran 0 tests" in done.stderr or "NO TESTS RAN" in done.stderr:
            verdict = "NO TESTS RAN"
        else:
            verdict = "PASSED" if done.returncode == 0 else "FAILED"
        output = done.stdout + done.stderr
        if len(output) > 2000:
            omitted = len(output) - 2000
            output = f"[{omitted} earlier characters omitted]\n" + output[-2000:]
        return f"{verdict}\n{output}"

    no_args = {"type": "object", "properties": {}}
    read_args = {"type": "object", "required": ["path"],
                 "properties": {"path": {"type": "string"},
                                "start_line": {"type": "integer"},
                                "max_lines": {"type": "integer"}}}
    write_args = {"type": "object", "required": ["path", "content"],
                  "properties": {"path": {"type": "string"},
                                 "content": {"type": "string"}}}
    tools = [
        Tool("list_files", "Lists all files in the project.", no_args, list_files),
        Tool("read_file", "Reads a project file by relative path, up to "
             "max_lines lines (default 200) from start_line (default 1).",
             read_args, read_file),
        Tool("write_file", "Replaces a project file's entire contents. Read "
             "the whole file first.", write_args, write_file),
        Tool("run_tests", "Runs the unit tests and reports PASSED, FAILED, or "
             "NO TESTS RAN.", no_args, run_tests),
    ]
    return {tool.name: tool for tool in tools}


import http.client
import urllib.error
import urllib.request


class ChatCompletionsModel:
    def __init__(self, base_url, model, api_key="none", timeout=120):
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model, self.api_key, self.timeout = model, api_key, timeout

    def complete(self, system, messages, tools):
        body = {"model": self.model,
                "messages": self._to_wire(system, messages)}
        if tools:
            body["tools"] = [{"type": "function", "function": t} for t in tools]
        request = urllib.request.Request(
            self.url, data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}",
                     "User-Agent": "base-agent-lab/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.load(response)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")[:500]
            retry = error.code in (408, 409, 429) or error.code >= 500
            kind = TransientModelError if retry else PermanentModelError
            raise kind(f"HTTP {error.code}: {detail}") from error
        except (OSError, http.client.HTTPException) as error:
            raise TransientModelError(str(error)) from error
        except ValueError as error:
            raise PermanentModelError("Server returned non-JSON.") from error
        return self._from_wire(data, body)

    def _to_wire(self, system, messages):
        wire = [{"role": "system", "content": system}] if system else []
        for message in messages:
            if message["role"] == "assistant":
                entry = {"role": "assistant", "content": message["content"]}
                if message["tool_calls"]:
                    entry["tool_calls"] = [
                        {"id": c["id"], "type": "function",
                         "function": {"name": c["name"],
                                      "arguments": json.dumps(c["args"] or {})}}
                        for c in message["tool_calls"]]
                wire.append(entry)
            elif message["role"] == "tool":
                wire.append({"role": "tool", "content": message["content"],
                             "tool_call_id": message["tool_call_id"]})
            else:
                wire.append(message)
        return wire

    def _from_wire(self, data, body):
        try:
            choice = data["choices"][0]
            message = choice["message"]
            calls = []
            for index, item in enumerate(message.get("tool_calls") or []):
                raw = item["function"]["arguments"]
                try:
                    args = raw if isinstance(raw, dict) else json.loads(raw)
                except (json.JSONDecodeError, TypeError):
                    # check_call() reports this to the model.
                    args = None
                # Some models send null for unused
                if isinstance(args, dict):
                    args = {k: v for k, v in args.items() if v is not None}
                calls.append(ToolCall(item.get("id") or f"call_{index}",
                                      item["function"]["name"], args))
        except (KeyError, IndexError, TypeError) as error:
            raise PermanentModelError(
                f"Unexpected response: {str(data)[:500]}") from error
        usage = data.get("usage") or {}
        finish = choice.get("finish_reason")
        stop = finish if finish in ("length", "content_filter") else "stop"
        # If a server omits usage, estimate about 4 characters
        # per token.
        return ModelReply(
            message.get("content") or "", calls,
            usage.get("prompt_tokens", len(json.dumps(body)) // 4),
            usage.get("completion_tokens", len(json.dumps(message)) // 4),
            stop)


def use(number, tool, **args):
    return ModelReply(tool_calls=[ToolCall(f"c{number}", tool, args)],
                      input_tokens=500, output_tokens=50)


def say(text):
    return ModelReply(text=text, input_tokens=500, output_tokens=50)
