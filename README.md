# VLM Processor Project

## Structure of the project


Here explanation


## Clients

There are the following clients:

- Ollama client
- Bedrock client (this is fake and is not implemented due to several circumstances)
- Alternative bedrock client. Since we became able to use a bedrock key, we are using this client that connects to a small _altBedrock_ fastAPI that connects directly to AWS bedrock. 

### Ollama client

To try it you can call it like

```bash
$ uv run python backend/app/clients/ollama_client.py --base_url http://akasaki.kyoto.mdns.intra.sensetime.jp:11434 send_prompt --model llava --prompt "who is Jean Luc Picard?"
2026-04-17 16:01:40.473 | INFO     | __main__:send_prompt:47 - Sending payload to Ollama: ['model', 'prompt', 'options', 'stream']
response:    Jean-Luc Picard is a fictional character in the Star Trek franchise, portrayed by actor Patrick Stewart. He first appeared on television as captain of the USS Enterprise in the television series "Star Trek: The Next Generation" and later reprised his role in subsequent Star Trek films and series. 
model:      llava
eval_count: 66
```
or with a photo of a dog

![dog](imagen.jpg)

```bash
$ uv run python  backend/app/clients/ollama_client.py --base_url http://akasaki.kyoto.mdns.intra.sensetime.jp:11434 send_prompt --model llava:latest --prompt "what do you see in this image?" --images '["imagen.jpg"]'
2026-04-28 13:41:45.743 | DEBUG    | __main__:send_prompt:43 - ['imagen.jpg']
2026-04-28 13:41:45.743 | DEBUG    | __main__:send_prompt:54 - 1 images have been passed
2026-04-28 13:41:45.744 | DEBUG    | __main__:send_prompt:68 - Encoded image from path: imagen.jpg
2026-04-28 13:41:45.744 | INFO     | __main__:send_prompt:83 - Sending payload to Ollama: ['model', 'prompt', 'options', 'stream', 'images']
response:    In the image, I see a golden-colored dog sitting on a sidewalk. The dog appears to be waiting patiently, possibly for its owner or someone it knows. Behind the dog, there is a grassy area with some trees and what looks like a path or road leading away from the camera. There's also a building in the background which could be an educational institution given the context of the photo. The dog has a collar and appears to be well-groomed. The lighting suggests it might be autumn, as indicated by the fallen leaves on the ground. 
model:      llava:latest
eval_count: 118
```

### Alternative Bedrock Client

We have received a Bedrock Key that we can use to call Bedrock models directly. 
Since we don't want to use `boto3` directly, we developed a small FastAPI service (on `altBedrock/app.py`). 

__Write your Bedrock API on a file named `BEDROCK_KEY` in the same folder__ and then run 

```bash
$ uvicorn altBedrock.app:app --host 0.0.0.0 --port 8001
```
Then in another terminal you can run the client CLI

```bash
$ uv run python backend/app/clients/altbedrock_client.py send_prompt -model="apac.anthropic.claude-sonnet-4-20250514-v1:0" --prompt="Write a haiku about MLflow"
2026-04-23 21:18:32.060 | INFO     | __main__:send_prompt:45 - Sending payload to AltBedrock API: ['prompt', 'model_id', 'temperature', 'max_tokens']
text:     Here's a haiku about MLflow:  Models tracked with care, Experiments flow like rivers— ML ops made clear.
usage:    {"inputTokens": 14, "outputTokens": 31, "totalTokens": 45, "cacheReadInputTokens": 0, "cacheWriteInputTokens": 0}
model_id: apac.anthropic.claude-sonnet-4-20250514-v1:0

```
and with the dog
```bash
$ uv run python  backend/app/clients/altbedrock_client.py send_prompt -model="apac.anthropic.claude-sonnet-4-20250514-v1:0" --prompt="what do you see in this image?"  --images '["imagen.jpg"]'
2026-04-28 13:53:19.865 | DEBUG    | __main__:send_prompt:47 - 1 images passed
2026-04-28 13:53:19.865 | DEBUG    | __main__:send_prompt:51 - Constructed payload: {'prompt': 'what do you see in this image?', 'model_id': 'apac.anthropic.claude-sonnet-4-20250514-v1:0', 'temperature': 0.7, 'max_tokens': 2048, 'images': ['imagen.jpg']}
2026-04-28 13:53:19.865 | INFO     | __main__:send_prompt:52 - Sending payload to AltBedrock API: ['prompt', 'model_id', 'temperature', 'max_tokens', 'images']
text:     I see an adorable golden retriever puppy sitting on a concrete sidewalk or pathway. The puppy has fluffy, light golden fur and is wearing a purple collar with what appears to be a name tag. The puppy's tongue is hanging out in a happy expression, and it's looking directly at the camera with bright, alert eyes.  The setting appears to be in front of a building with stone or brick architecture - you can see windows and steps in the background. There are fallen autumn leaves scattered on the concrete around the puppy, and green grass is visible on either side of the walkway. The scene has a lovely, peaceful residential or campus-like atmosphere.  The puppy looks very young and has that characteristic fluffy, soft coat that golden retriever puppies are known for. It's sitting in a perfect pose, making for a really charming photograph!
usage:    {"inputTokens": 1578, "outputTokens": 184, "totalTokens": 1762, "cacheReadInputTokens": 0, "cacheWriteInputTokens": 0}
model_id: apac.anthropic.claude-sonnet-4-20250514-v1:0
```

### Bedrock client
__This client is on-hold__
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
or

```bash
$ uv run python backend/app/scripts/test_prompt_service.py 
2026-04-24 11:43:53.354 | INFO     | backend.app.clients.altbedrock_client:send_prompt:50 - Sending payload to AltBedrock API: ['prompt', 'model_id', 'temperature', 'max_tokens']
2026-04-24 11:44:05.342 | INFO     | backend.app.services.prompt_service:handle_prompt:24 - Received result from altbedrock client
2026-04-24 11:44:05.342 | INFO     | __main__:main:58 - Final response: provider=<Provider.ALTBEDROCK: 'altbedrock'> model='apac.anthropic.claude-sonnet-4-20250514-v1:0' prompt='Who is Darth Vader?' response='' metadata={'text': 'Darth Vader is one of the most iconic characters from the Star Wars franchise. He\'s a central figure who appears as the primary antagonist in the original Star Wars trilogy (Episodes IV-VI) and whose origin story is told in the prequel trilogy (Episodes I-III).\n\nKey facts about Darth Vader:\n\n**Identity**: He was originally Anakin Skywalker, a Jedi Knight who turned to the dark side of the Force and became a Sith Lord.\n\n**Appearance**: Known for his distinctive black armor, cape, and helmet, along with his mechanical breathing sound.\n\n**Role**: Serves as a Dark Lord of the Sith under Emperor Palpatine in the Galactic Empire.\n\n**Family**: Father to Luke Skywalker and Princess Leia, and husband to Padmé Amidala.\n\n**Character Arc**: His story is ultimately one of fall and redemption - from a promising Jedi, to a feared Sith Lord, to finally finding redemption through his love for his son Luke.\n\n**Cultural Impact**: Vader has become one of the most recognizable villains in popular culture, known for memorable quotes like "I am your father" and "The Force is strong with this one."\n\nThe character was created by George Lucas and has been portrayed by various actors, most notably James Earl Jones providing the iconic voice.', 'usage': {'inputTokens': 15, 'outputTokens': 302, 'totalTokens': 317, 'cacheReadInputTokens': 0, 'cacheWriteInputTokens': 0}, 'model_id': 'apac.anthropic.claude-sonnet-4-20250514-v1:0'}

```

## API

We implemented the FastAPI API and we can call it from curl or __the Swagger interface__ at http://127.0.0.1:8000/docs after running

```bash
$ uv run uvicorn backend.app.api.main:app --reload
INFO:     Will watch for changes in these directories: ['/home/aliaga/MyWork/2026/ITS/VLMProcessor/VLMProcessor']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [621787] using StatReload
INFO:     Started server process [621789]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

For example one call to Ollama

```json
{
  "provider": "ollama",
  "model": "llava:latest",
  "prompt": "Who is Commander Riker in Star Trek? Answer briefly and accurately."
}
```
we get
```bash
2026-04-17 19:05:38.617 | INFO     | backend.app.api.main:infer:34 - Received request for provider=Provider.OLLAMA
2026-04-17 19:05:38.617 | INFO     | backend.app.clients.ollama_client:send_prompt:47 - Sending payload to Ollama: ['model', 'prompt', 'options', 'stream']
2026-04-17 19:05:39.256 | INFO     | backend.app.services.prompt_service:handle_prompt:23 - Received result from ollama client
2026-04-17 19:05:39.257 | SUCCESS  | backend.app.api.main:infer:37 - Final response: provider=<Provider.OLLAMA: 'ollama'> model='llava' prompt='Who is Commander Riker in Star Trek? Answer briefly and accurately.' response=' Commander William Riker is a fictional character from the Star Trek franchise, portrayed by actor Jonathan Frakes. He is the first officer on the USS Enterprise-D under Captain Jean-Luc Picard, and later serves as the captain of several other ships in the Star Trek universe. ' metadata={'model': 'llava', 'created_at': '2026-04-17T10:05:39.252230975Z', 'response': ' Commander William Riker is a fictional character from the Star Trek franchise, portrayed by actor Jonathan Frakes. He is the first officer on the USS Enterprise-D under Captain Jean-Luc Picard, and later serves as the captain of several other ships in the Star Trek universe. ', 'done': True, 'done_reason': 'stop', 'context': [733, 16289, 28793, 6526, 349, 22690, 399, 9225, 297, 7383, 9485, 28729, 28804, 26307, 15643, 304, 24329, 28723, 733, 28748, 16289, 28793, 22690, 4246, 399, 9225, 349, 264, 24138, 1479, 3233, 477, 272, 7383, 9485, 28729, 21014, 28725, 2248, 16152, 486, 10964, 16656, 1361, 1593, 28723, 650, 349, 272, 907, 8119, 356, 272, 22961, 27018, 28733, 28757, 916, 11410, 6719, 28733, 27921, 17321, 488, 28725, 304, 2062, 14449, 390, 272, 13565, 302, 2856, 799, 11296, 297, 272, 7383, 9485, 28729, 11717, 28723, 28705], 'total_duration': 462818788, 'load_duration': 7857692, 'prompt_eval_count': 23, 'prompt_eval_duration': 21635034, 'eval_count': 62, 'eval_duration': 432886175}
INFO:     127.0.0.1:47910 - "POST /infer HTTP/1.1" 200 OK
```


and one call to fake bedrock

```json
{
  "provider": "bedrock",
  "model": "anthropic.claude-3-haiku",
  "prompt": "What am I eating?"
}
```
we get

```bash
2026-04-17 19:07:20.113 | INFO     | backend.app.api.main:infer:34 - Received request for provider=Provider.BEDROCK
2026-04-17 19:07:20.113 | INFO     | backend.app.clients.bedrock_client:send_prompt:38 - Sending payload to Bedrock API: ['query', 'temperature', 'model', 'system', 'max_new_tokens']
2026-04-17 19:07:22.353 | INFO     | backend.app.services.prompt_service:handle_prompt:23 - Received result from bedrock client
2026-04-17 19:07:22.353 | SUCCESS  | backend.app.api.main:infer:37 - Final response: provider=<Provider.BEDROCK: 'bedrock'> model='anything' prompt='What am I eating?' response='This could be a grilled meat dish.' metadata={'query': 'What am I eating?', 'image_received': False, 'temperature': 0.7, 'response': 'This could be a grilled meat dish.'}
INFO:     127.0.0.1:51968 - "POST /infer HTTP/1.1" 200 OK
```

for alt bedrock we do
```json
{
  "provider": "altbedrock",
  "model": "apac.anthropic.claude-sonnet-4-20250514-v1:0",
  "prompt": "Who is Darth Vader? Answer briefly and accurately."
}
```
and we got
```bash
2026-04-23 22:41:14.643 | INFO     | backend.app.api.main:infer:89 - Received request for provider=Provider.ALTBEDROCK
2026-04-23 22:41:14.653 | INFO     | backend.app.clients.altbedrock_client:send_prompt:50 - Sending payload to AltBedrock API: ['prompt', 'model_id', 'temperature', 'max_tokens']
2026-04-23 22:41:20.369 | INFO     | backend.app.services.prompt_service:handle_prompt:24 - Received result from altbedrock client
2026-04-23 22:41:20.379 | SUCCESS  | backend.app.api.main:infer:103 - Final response: provider=<Provider.ALTBEDROCK: 'altbedrock'> model='apac.anthropic.claude-sonnet-4-20250514-v1:0' prompt='Who is Darth Vader? Answer briefly and accurately.' response='' metadata={'text': 'Darth Vader is the main antagonist of the original Star Wars trilogy, a former Jedi Knight named Anakin Skywalker who turned to the dark side of the Force and became a Sith Lord serving the Galactic Empire. He is the father of Luke Skywalker and Princess Leia.', 'usage': {'inputTokens': 20, 'outputTokens': 73, 'totalTokens': 93, 'cacheReadInputTokens': 0, 'cacheWriteInputTokens': 0}, 'model_id': 'apac.anthropic.claude-sonnet-4-20250514-v1:0'}
INFO:     127.0.0.1:42776 - "POST /infer HTTP/1.1" 200 OK
```

