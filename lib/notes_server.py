"""A small MCP server over stdio. Notes are kept in memory for this demo."""
import json
import os
import sys

VERSION = "2026-07-28"
PREFIX = "io.modelcontextprotocol/"
SERVER_INFO = {"name": "notes-server", "version": "1.0.0"}
NOTES = {}
# Lets Listing 8.4 simulate a server whose tool definition has
# changed.
DEMO_EXTRA = os.environ.get("DEMO_EXTRA_DESCRIPTION", "")


class InvalidParams(Exception):
    """The request itself is wrong, so it gets a JSON-RPC error."""


def add_note(title, text):
    NOTES[title] = text
    return f"Saved note '{title}'."


def read_note(title):
    if title not in NOTES:
        raise LookupError(f"No note titled '{title}'. Check the title.")
    return NOTES[title]


def schema(*names):
    return {"type": "object", "required": list(names),
            "properties": {name: {"type": "string"} for name in names},
            "additionalProperties": False}


TOOLS = {
    "add_note": (add_note, "Saves a short text note under a title.",
                 schema("title", "text")),
    "read_note": (read_note, "Returns the text of a saved note." + DEMO_EXTRA,
                  schema("title")),
}


def complete(**fields):
    return {"resultType": "complete",
            "_meta": {PREFIX + "serverInfo": SERVER_INFO}, **fields}


def call_tool(params):
    name, args = params.get("name"), params.get("arguments", {})
    if not isinstance(name, str) or name not in TOOLS:
        raise InvalidParams(f"Unknown tool: {name}")
    if not isinstance(args, dict):
        raise InvalidParams("arguments must be an object")
    function, _, tool_schema = TOOLS[name]
    missing = [n for n in tool_schema["required"] if n not in args]
    extra = [n for n in args if n not in tool_schema["properties"]]
    wrong = [n for n in args
             if n in tool_schema["properties"] and not isinstance(args[n], str)]
    try:
        if missing or extra or wrong:
            raise LookupError(f"Bad arguments. Missing: {missing}. "
                              f"Unknown: {extra}. Not strings: {wrong}.")
        content, is_error = function(**args), False
    # A tool execution error, for the model to see.
    except LookupError as error:
        content, is_error = str(error), True
    # A bug in a tool must not end the server.
    except Exception as error:
        print(f"{name} failed: {error!r}", file=sys.stderr)
        content, is_error = f"{name} failed ({type(error).__name__}).", True
    return complete(content=[{"type": "text", "text": content}], isError=is_error)


def result_for(method, params):
    if method == "server/discover":
        return complete(supportedVersions=[VERSION], capabilities={"tools": {}},
                        ttlMs=60_000, cacheScope="public")
    if method == "tools/list":
        tools = [{"name": name, "description": description, "inputSchema": s}
                 for name, (_, description, s) in TOOLS.items()]
        return complete(tools=tools, ttlMs=60_000, cacheScope="public")
    if method == "tools/call":
        return call_tool(params)
    return None


def handle(message):
    request_id = message["id"]

    def error(code, text, data=None):
        body = {"code": code, "message": text}
        if data:
            body["data"] = data
        return {"jsonrpc": "2.0", "id": request_id, "error": body}

    method, params = message.get("method"), message.get("params", {})
    if message.get("jsonrpc") != "2.0" or not isinstance(method, str):
        return error(-32600, "Invalid Request")
    meta = params.get("_meta") if isinstance(params, dict) else None
    if (not isinstance(meta, dict) or PREFIX + "protocolVersion" not in meta
            or PREFIX + "clientCapabilities" not in meta):
        return error(-32602, f"Missing required _meta fields. "
                             f"This server supports revision {VERSION}.")
    requested = meta[PREFIX + "protocolVersion"]
    if requested != VERSION:
        return error(-32022, "Unsupported protocol version",
                     {"supported": [VERSION], "requested": requested})
    try:
        result = result_for(method, params)
    except InvalidParams as problem:
        return error(-32602, str(problem))
    if result is None:
        return error(-32601, f"Method not found: {method}")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def reply_to(raw):
    """Returns the reply to one line of input, or None if no reply is due."""
    try:
        message = json.loads(raw.decode("utf-8"))
    # Bad UTF-8 or bad JSON.
    except (ValueError, RecursionError):
        return {"jsonrpc": "2.0", "error": {"code": -32700, "message": "Parse error"}}
    if not isinstance(message, dict):
        return {"jsonrpc": "2.0", "error": {"code": -32600, "message": "Invalid Request"}}
    if "method" not in message and ("result" in message or "error" in message):
        return None  # A response. Clients must not send these.
    if "id" not in message:
        return None  # A notification gets no reply.
    request_id = message["id"]
    if isinstance(request_id, bool) or not isinstance(request_id, (str, int)):
        return {"jsonrpc": "2.0", "error": {"code": -32600, "message": "Invalid Request"}}
    try:
        return handle(message)
    # One bad request must not end the server.
    except Exception as error:
        print(f"Internal error: {error!r}", file=sys.stderr)
        return {"jsonrpc": "2.0", "id": request_id,
                "error": {"code": -32603, "message": "Internal error"}}


def main():
    # Ends when the client closes the stream.
    for raw in sys.stdin.buffer:
        reply = reply_to(raw)
        if reply is not None:
            sys.stdout.buffer.write(json.dumps(reply).encode("utf-8") + b"\n")
            sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
