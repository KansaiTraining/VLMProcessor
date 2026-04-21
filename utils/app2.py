# frontend/app.py
import gradio as gr
import json
import requests
import base64
from io import BytesIO

API_URL = "http://localhost:8000/infer"


# =========================
# Helpers
# =========================
def encode_image(image):
    if image is None:
        return None
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def submit_with_system(
    prompt,
    system,
    image,
    temperature,
    model,
    provider,
    schema,
    format_mode,
):
    try:
        image_b64 = encode_image(image)

        payload = {
            "provider": provider,
            "model": model,
            "prompt": prompt,
            "system": system,
            "temperature": temperature,
        }

        # Format handling
        if format_mode == "json":
            payload["format"] = "json"
        elif format_mode == "schema" and schema:
            payload["format"] = schema

        if image_b64:
            payload["images"] = [image_b64]

        response = requests.post(API_URL, json=payload)

        if response.status_code != 200:
            return f"❌ Error {response.status_code}:\n{response.text}"

        data = response.json()

        return f"{data.get('response')}\n\n---\n\n{json.dumps(data.get('metadata', {}), indent=2)}"

    except Exception as e:
        return f"❌ Exception:\n{str(e)}"


# =========================
# Few-shot state
# =========================
accumulated_examples = []
example_count = 1


def add_example(example_text):
    global accumulated_examples, example_count
    if example_text.strip():
        accumulated_examples.append(example_text.strip())
        example_count += 1
    combined = "\n\n---\n\n".join(accumulated_examples)
    return combined, gr.update(label=f"Example {example_count}", value="")


def clear_examples():
    global accumulated_examples, example_count
    accumulated_examples = []
    example_count = 1
    return "", gr.update(label=f"Example {example_count}", value="")


# =========================
# Schema Builder
# =========================
class SchemaBuilder:
    def __init__(self):
        self.schema = {"type": "object", "properties": {}, "required": []}

    def add_field(self, field_name, field_type, is_required):
        if field_name:
            self.schema["properties"][field_name] = {"type": field_type}
            if is_required:
                if field_name not in self.schema["required"]:
                    self.schema["required"].append(field_name)
            else:
                if field_name in self.schema["required"]:
                    self.schema["required"].remove(field_name)
        return json.dumps(self.schema, indent=2), ""

    def clear_schema(self):
        self.schema = {"type": "object", "properties": {}, "required": []}
        return json.dumps(self.schema, indent=2), ""


builder = SchemaBuilder()

# =========================
# UI
# =========================
with gr.Blocks(title="LLM API Tester") as demo:

    gr.Markdown("## 🧪 LLM API Tester (Connected to FastAPI)")

    # Provider + Model
    with gr.Row():
        provider_input = gr.Dropdown(
            choices=["ollama", "bedrock"],
            label="Provider",
            value="ollama",
        )
        model_input = gr.Textbox(
            label="Model",
            placeholder="e.g. llava",
        )

    # System Prompt
    with gr.Accordion("System Prompt (none)", open=False) as system_accordion:
        system_prompt = gr.Textbox(
            label="System Prompt",
            lines=3,
            value="",
        )

    def update_system_label(text):
        if text and text.strip():
            return gr.Accordion(label="System Prompt (custom)")
        return gr.Accordion(label="System Prompt (none)")

    system_prompt.change(
        fn=update_system_label,
        inputs=system_prompt,
        outputs=system_accordion,
    )

    # Prompt
    prompt_input = gr.Textbox(
        label="Prompt",
        lines=5,
    )

    # Temperature
    temperature_input = gr.Slider(
        minimum=0.0,
        maximum=1.0,
        step=0.01,
        value=0.7,
        label="Temperature",
    )

    # Image
    with gr.Accordion("Optional Image (empty)", open=False) as image_accordion:
        image_input = gr.Image(type="pil")

    def update_image_label(image):
        if image is None:
            return gr.Accordion(label="Optional Image (empty)")
        return gr.Accordion(label="Optional Image (loaded)")

    image_input.change(
        fn=update_image_label,
        inputs=image_input,
        outputs=image_accordion,
    )

    # =========================
    # Prompt Engineering
    # =========================
    gr.Markdown("---")
    gr.Markdown("### 🛠️ Prompt Engineering")

    enable_prompt_eng = gr.Checkbox(value=False)

    with gr.Group(visible=False) as prompt_eng_group:
        with gr.Tabs():

            with gr.Tab("Few-Shot"):
                with gr.Row():
                    with gr.Column():
                        example_input = gr.Textbox(
                            label=f"Example {example_count}",
                            lines=5,
                        )
                        add_example_btn = gr.Button("Add Example")
                        clear_examples_btn = gr.Button("Clear All")

                    with gr.Column():
                        accumulated_display = gr.Textbox(
                            label="Accumulated Examples",
                            lines=15,
                        )

                add_example_btn.click(
                    fn=add_example,
                    inputs=[example_input],
                    outputs=[accumulated_display, example_input],
                )

                clear_examples_btn.click(
                    fn=clear_examples,
                    outputs=[accumulated_display, example_input],
                )

    enable_prompt_eng.change(
        fn=lambda x: gr.update(visible=x),
        inputs=enable_prompt_eng,
        outputs=prompt_eng_group,
    )

    # =========================
    # Schema Builder
    # =========================
    gr.Markdown("---")
    gr.Markdown("### 🧩 JSON Schema Builder")

    format_mode = gr.Radio(
        choices=["none", "json", "schema"],
        value="none",
        label="Output Format",
        info="Choose structured output format"
    )

    enable_schema = gr.Checkbox(
        label="Enable JSON Schema Builder",
        value=False,
        info="Check this to define a custom output schema",
    )

    with gr.Group(visible=False) as schema_group:
        with gr.Row():
            with gr.Column(scale=1):
                field_name = gr.Textbox(
                    label="Field Name",
                    placeholder="e.g., age, available",
                )
                field_type = gr.Dropdown(
                    choices=["integer", "boolean", "string", "number"],
                    label="Data Type",
                    value="string",
                )
                is_required = gr.Checkbox(
                    label="Required Field", value=True
                )
                add_btn = gr.Button("Add Field", variant="primary")
                clear_btn = gr.Button("Clear All", variant="secondary")

            with gr.Column(scale=2):
                schema_output = gr.JSON(
                    label="Generated JSON Schema",
                    value=builder.schema,
                )

        add_btn.click(
            fn=builder.add_field,
            inputs=[field_name, field_type, is_required],
            outputs=[schema_output, field_name],
        )

        clear_btn.click(
            fn=builder.clear_schema,
            outputs=[schema_output, field_name],
        )

    enable_schema.change(
        fn=lambda x: gr.update(visible=x),
        inputs=enable_schema,
        outputs=schema_group,
    )

    # =========================
    # Output
    # =========================
    output_text = gr.Textbox(
        label="Response",
        lines=12,
    )

    submit_btn = gr.Button("Submit")

    submit_btn.click(
        fn=submit_with_system,
        inputs=[
            prompt_input,
            system_prompt,
            image_input,
            temperature_input,
            model_input,
            provider_input,
            schema_output,   # 👈 already exists
            format_mode,     # 👈 NEW
        ],
        outputs=output_text,
    )


if __name__ == "__main__":
    demo.launch()