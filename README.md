# Ollama Local API Starter

Run a local Ollama model, list installed models, and send your first chat request from Python. Includes a dependency-free example and HTTP contract tests that do not require downloading a model.

## Run a model locally

1. Install and start [Ollama](https://ollama.com/download) on a supported computer.
2. Open a terminal and start the small example model below. The first run downloads the model.
3. Enter /bye to close the interactive chat.

~~~sh
ollama run gemma4:e2b
ollama list
~~~

You can substitute a model already listed by Ollama. The script uses the local endpoint at http://127.0.0.1:11434 and sends one non-streaming chat request.

## Make your first API request

~~~sh
python3 ollama_chat.py --list
python3 ollama_chat.py --model gemma4:e2b --prompt "Explain a URL in one short sentence."
~~~

The equivalent curl request on a POSIX shell:

~~~sh
curl http://127.0.0.1:11434/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4:e2b","messages":[{"role":"user","content":"Explain a URL."}],"stream":false}'
~~~

## Troubleshooting

- Connection refused means the local service is unreachable. Open the Ollama app or run ollama serve when your installation requires starting it manually.
- When a model is missing, use ollama list and pull a model for your hardware.
- The request can take longer during a cold model load. Increase --timeout as needed.
- This example is designed for a local computer. Keep the endpoint bound to loopback for this workflow.

## Tests

~~~sh
python3 -B -m unittest -v
~~~

The tests use a local mock HTTP endpoint and exercise list, chat and error handling. Actual inference requires a running Ollama installation and model.

[Ollama quickstart](https://docs.ollama.com/quickstart) · [Chat API](https://docs.ollama.com/api/chat) · [MIT license](LICENSE)
