"""A dependency-free client for Ollama's local chat and model list endpoints."""
import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

LOCAL_API = "http://127.0.0.1:11434"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(path, *, payload=None, timeout=60.0, base=LOCAL_API):
    request = Request(
        base + path,
        data=None if payload is None else json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"} if payload is not None else {},
    )
    opener = build_opener(ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Ollama returned HTTP {error.code} for {path}.") from error
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"Cannot reach Ollama at {base}. Check that it is running.") from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise RuntimeError("Ollama returned an invalid JSON response.") from error


def models(**kwargs):
    result = request_json("/api/tags", **kwargs)
    if not isinstance(result, dict) or not isinstance(result.get("models"), list):
        raise RuntimeError("Ollama returned an unexpected model list.")
    return [
        model["name"] for model in result["models"]
        if isinstance(model, dict) and isinstance(model.get("name"), str)
    ]


def chat(model, prompt, **kwargs):
    result = request_json("/api/chat", payload={
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }, **kwargs)
    message = result.get("message") if isinstance(result, dict) else None
    if not isinstance(message, dict) or not isinstance(message.get("content"), str):
        raise RuntimeError("Ollama returned no readable chat message.")
    return message["content"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="list installed models")
    parser.add_argument("--model", help="installed Ollama model tag")
    parser.add_argument("--prompt", help="send one chat message")
    parser.add_argument("--timeout", type=int, default=60, help="seconds to wait")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if args.list and (args.model or args.prompt):
        parser.error("--list cannot be combined with --model or --prompt")
    if not args.list and not (args.model and args.prompt):
        parser.error("provide --list or both --model and --prompt")
    try:
        if args.list:
            for model in models(timeout=args.timeout):
                print(model)
        else:
            print(chat(args.model, args.prompt, timeout=args.timeout))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
