To be able to run this you have to 

1. create a virtual environment
2. Install 

```
pip install fastapi uvicorn pydantic loguru boto3 botocore
```
3. Have a file named `BEDROCK_KEY` in the same folder with your bedrock key 
4. Run 

```
$ uvicorn altBedrock.app:app --host 0.0.0.0  --port 8001
INFO:     Started server process [1542141]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
```
