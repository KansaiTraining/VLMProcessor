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


## Services

The service can be tested by running the script `scripts/test_prompt_service.py` . You can manually edit it to test Ollama or Bedrock
then

```bash
$ uv run python backend/app/scripts/test_prompt_service.py 
2026-04-17 18:43:45.724 | INFO     | backend.app.clients.bedrock_client:send_prompt:38 - Sending payload to Bedrock API: ['query', 'temperature', 'model', 'system', 'max_new_tokens']
2026-04-17 18:43:47.809 | INFO     | backend.app.services.prompt_service:handle_prompt:23 - Received result from bedrock client
2026-04-17 18:43:47.809 | INFO     | __main__:main:48 - Final response: provider=<Provider.BEDROCK: 'bedrock'> model='fake-model' prompt='What is this image?' response='Possibly a spicy meal with rich flavors.' metadata={'query': 'What is this image?', 'image_received': False, 'temperature': 0.7, 'response': 'Possibly a spicy meal with rich flavors.'}
```

or

```bash
$ uv run python backend/app/scripts/test_prompt_service.py 
2026-04-17 18:44:11.668 | INFO     | backend.app.clients.ollama_client:send_prompt:47 - Sending payload to Ollama: ['model', 'prompt', 'options', 'stream']
2026-04-17 18:44:14.574 | INFO     | backend.app.services.prompt_service:handle_prompt:23 - Received result from ollama client
2026-04-17 18:44:14.575 | INFO     | __main__:main:48 - Final response: provider=<Provider.OLLAMA: 'ollama'> model='llava' prompt='Who is Jean Luc Picard?' response=' Jean-Luc Picard is a fictional character from the Star Trek franchise. He is played by actor Patrick Stewart and appears in several television series and films, most notably as the captain of the USS Enterprise in the television series Star Trek: The Next Generation and its subsequent feature films.\n\nPicard is known for his leadership, intelligence, and calm demeanor in the face of difficult situations. He is also known for his love of tea and his appreciation of literature and art.\n\nThe character has been well-received by audiences and critics alike, and he is considered an iconic figure in the Star Trek franchise. ' metadata={'model': 'llava', 'created_at': '2026-04-17T09:44:14.571699305Z', 'response': ' Jean-Luc Picard is a fictional character from the Star Trek franchise. He is played by actor Patrick Stewart and appears in several television series and films, most notably as the captain of the USS Enterprise in the television series Star Trek: The Next Generation and its subsequent feature films.\n\nPicard is known for his leadership, intelligence, and calm demeanor in the face of difficult situations. He is also known for his love of tea and his appreciation of literature and art.\n\nThe character has been well-received by audiences and critics alike, and he is considered an iconic figure in the Star Trek franchise. ', 'done': True, 'done_reason': 'stop', 'context': [733, 16289, 28793, 6526, 349, 6719, 6689, 17321, 488, 28804, 733, 28748, 16289, 28793, 6719, 28733, 27921, 17321, 488, 349, 264, 24138, 1479, 3233, 477, 272, 7383, 9485, 28729, 21014, 28723, 650, 349, 4226, 486, 10964, 13687, 20681, 304, 8045, 297, 2856, 8575, 3518, 304, 9922, 28725, 1080, 27886, 390, 272, 13565, 302, 272, 22961, 27018, 297, 272, 8575, 3518, 7383, 9485, 28729, 28747, 415, 8580, 26802, 304, 871, 14235, 4480, 9922, 28723, 13, 13, 28753, 294, 488, 349, 2651, 354, 516, 9802, 28725, 10895, 28725, 304, 10325, 340, 13646, 271, 297, 272, 2105, 302, 3796, 11846, 28723, 650, 349, 835, 2651, 354, 516, 2016, 302, 9510, 304, 516, 26020, 302, 11354, 304, 1524, 28723, 13, 13, 1014, 3233, 659, 750, 1162, 28733, 267, 9110, 486, 24460, 304, 20557, 21892, 28725, 304, 400, 349, 4525, 396, 9460, 294, 5248, 297, 272, 7383, 9485, 28729, 21014, 28723, 28705], 'total_duration': 2620559745, 'load_duration': 1583654506, 'prompt_eval_count': 15, 'prompt_eval_duration': 108332095, 'eval_count': 134, 'eval_duration': 928037560}

```