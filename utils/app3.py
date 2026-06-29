import gradio as gr
import requests
import base64
import mimetypes
from loguru import logger
import yaml
import time
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "models.yaml"

with open(CONFIG_FILE, "r") as f:
    MODEL_CONFIG = yaml.safe_load(f)

API_URL = "http://localhost:8000/infer"

def get_models(provider):
    return (
        MODEL_CONFIG.get("providers", {})
        .get(provider, {})
        .get("models", [])
    )



def image_to_data_url(image_path: str) -> str:
    mime, _ = mimetypes.guess_type(image_path)

    logger.info(f"Guessed MIME type: {mime} for file: {image_path}")

    if mime is None:
        mime = "image/png"

    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    return f"data:{mime};base64,{b64}"


def prepare_gallery(files):

    if files is None:
        return [], [], None

    file_paths = [f.name for f in files]

    # gallery expects images
    gallery_items = file_paths

    # default selected image = first one
    selected_image = file_paths[0] if file_paths else None

    return gallery_items, file_paths, selected_image


def select_gallery_image(evt: gr.SelectData, file_paths):

    if file_paths is None:
        return None

    index = evt.index

    if index >= len(file_paths):
        return None

    return file_paths[index]


def call_api(provider, model, prompt, image, mode, temperature):

    if image is None:
        return (
            "Please upload/select an image.",
            "⏱️ Response Time: -"
        )
    
    start_time = time.perf_counter()

    image_path = image

    if mode == "file_path":
        images = [image_path]

    elif mode == "data_url":
        images = [image_to_data_url(image_path)]

    else:
        return (
            "Invalid mode",
            "⏱️ Response Time: -"
        )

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

        elapsed = time.perf_counter() - start_time

        result = response.json()

        return result.get("response") or result.get("text") or str(result),  f"⏱️ Response Time: {elapsed:.2f} sec"

    except Exception as e:
        elapsed = time.perf_counter() - start_time
        return f"Error: {e}",  f"⏱️ Response Time: {elapsed:.2f} sec"

def update_models(provider):

    models = get_models(provider)

    if not models:
        return gr.Dropdown(
            choices=[],
            value=None
        )

    return gr.Dropdown(
        choices=models,
        value=models[0]
    )

with gr.Blocks() as demo:

    gr.Markdown("# VLM Tester (Ollama / Bedrock)")

    # SESSION STATE
    uploaded_file_paths = gr.State([])
    selected_gallery_image = gr.State(None)

    with gr.Row():

        provider = gr.Radio(
            choices=["ollama", "altbedrock"],
            value="ollama",
            label="Provider"
        )

        # model = gr.Textbox(
        #     label="Model name",
        #     placeholder="e.g. llava, claude-sonnet..."
        # )

        model = gr.Dropdown(
            choices=get_models("ollama"),
            value=get_models("ollama")[0],
            label="Model"
        )

    prompt = gr.Textbox(label="Prompt", lines=4)

    #
    # IMAGE SECTION
    #
    with gr.Tabs():

        #
        # TAB 1: Single image
        #
        with gr.Tab("Single Image"):

            image = gr.Image(
                type="filepath",
                label="Upload Image"
            )

        #
        # TAB 2: Multi image gallery
        #
        with gr.Tab("Gallery"):

            multi_images = gr.File(
                file_count="multiple",
                file_types=["image"],
                label="Upload Multiple Images"
            )

            gallery = gr.Gallery(
                label="Image Gallery",
                columns=4,
                height="auto",
                preview=True
            )

            selected_preview = gr.Image(
                label="Selected Image",
                type="filepath"
            )

    #
    # Gallery logic
    #
    multi_images.upload(
        fn=prepare_gallery,
        inputs=multi_images,
        outputs=[
            gallery,
            uploaded_file_paths,
            selected_gallery_image
        ]
    )

    gallery.select(
        fn=select_gallery_image,
        inputs=uploaded_file_paths,
        outputs=selected_gallery_image
    )

    #
    # Sync selected image preview
    #
    selected_gallery_image.change(
        fn=lambda x: x,
        inputs=selected_gallery_image,
        outputs=selected_preview
    )

    #
    # Hidden "active image"
    #
    active_image = gr.State()

    #
    # If single image changes -> active image
    #
    image.change(
        fn=lambda x: x,
        inputs=image,
        outputs=active_image
    )

    #
    # If gallery image changes -> active image
    #
    selected_gallery_image.change(
        fn=lambda x: x,
        inputs=selected_gallery_image,
        outputs=active_image
    )

    mode = gr.Radio(
        choices=["data_url", "file_path"],
        value="data_url",
        label="Image Sending Mode"
    )

    temperature = gr.Slider(
        minimum=0.0,
        maximum=1.0,
        value=0.0,
        step=0.01,
        label="Temperature"
    )

    output = gr.Textbox(label="Response", lines=10)

    response_time = gr.Markdown("⏱️ Response Time: -")

    btn = gr.Button("Send")

    btn.click(
        fn=call_api,
        inputs=[
            provider,
            model,
            prompt,
            active_image,
            mode,
            temperature
        ],
        outputs=[output, response_time],
    )

    provider.change(
        fn=update_models,
        inputs=provider,
        outputs=model
    )

demo.launch(server_name="0.0.0.0", server_port=7861)