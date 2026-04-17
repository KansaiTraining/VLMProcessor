# VLM Processor Project

## Structure of the project


Here explanation


## Clients

There are the following clients:

- Ollama client
- Bedrock client

### Ollama client

To try it you can call it like

```bash
$ uv run python backend/app/clients/ollama_client.py --base_url http://akasaki.kyoto.mdns.intra.sensetime.jp:11434 send_prompt --model llava --prompt "who is Jean Luc Picard?"
2026-04-17 16:01:40.473 | INFO     | __main__:send_prompt:47 - Sending payload to Ollama: ['model', 'prompt', 'options', 'stream']
response:    Jean-Luc Picard is a fictional character in the Star Trek franchise, portrayed by actor Patrick Stewart. He first appeared on television as captain of the USS Enterprise in the television series "Star Trek: The Next Generation" and later reprised his role in subsequent Star Trek films and series. 
model:      llava
eval_count: 66
```

### Bedrock client

We are still using a fake client (we don't want to pay for bedrock use yet) but we can try (I have obscurd the url sorry) the API with

```bash
$ uv run python backend/app/clients/bedrock_client.py --base_url https://XXXXXXXX.execute-api.us-east-1.amazonaws.com/dev send_prompt --model fake --prompt "what is in this image?"
2026-04-17 16:19:28.381 | INFO     | __main__:send_prompt:38 - Sending payload to Bedrock API: ['query', 'temperature', 'model', 'system', 'max_new_tokens']
query:          what is in this image?
image_received: false
temperature:    0.7
response:       This might be a dessert, possibly cake.
```