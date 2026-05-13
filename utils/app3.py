import gradio as gr
import requests
import base64
import mimetypes
from loguru import logger

API_URL = "http://localhost:8000/infer"  # your main API


def image_to_data_url(image_path: str) -> str:
    mime, _ = mimetypes.guess_type(image_path)
    logger.info(f"Guessed MIME type: {mime} for file: {image_path}")
    if mime is None:
        mime = "image/png"
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{b64}"


def call_api(provider, model, prompt, image, mode, temperature):
    if image is None:
        return "Please upload an image."

    image_path = image  # Gradio gives a temp file path

    if mode == "file_path":
        images = [image_path]

    elif mode == "data_url":
        images = [image_to_data_url(image_path)]

    else:
        return "Invalid mode"

    payload = {
        "provider": provider,
        "model": model,
        "prompt": prompt,
        "images": images,
        "temperature": temperature,
    }

    try:
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        result = response.json()

        # unify output (since your providers differ slightly)
        return result.get("response") or result.get("text") or str(result)

    except Exception as e:
        return f"Error: {e}"


with gr.Blocks() as demo:
    gr.Markdown("# VLM Tester (Ollama / Bedrock)")

    with gr.Row():
        provider = gr.Radio(
            choices=["ollama", "altbedrock"], value="ollama", label="Provider"
        )

        model = gr.Textbox(
            label="Model name", placeholder="e.g. llava, claude-sonnet..."
        )

    prompt = gr.Textbox(label="Prompt", lines=4)

    image = gr.Image(type="filepath", label="Upload Image")

    mode = gr.Radio(
        choices=["data_url", "file_path"], value="data_url", label="Image Sending Mode"
    )

    temperature = gr.Slider(
        minimum=0.0, maximum=1.0, value=0.0, step=0.01, label="Temperature"
    )

    output = gr.Textbox(label="Response", lines=10)

    btn = gr.Button("Send")

    btn.click(
        fn=call_api,
        inputs=[provider, model, prompt, image, mode, temperature],
        outputs=output,
    )

demo.launch(server_name="0.0.0.0", server_port=7861)
