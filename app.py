import os
import pandas as pd
import gradio as gr
from google import genai
from google.genai import types

# 1. Hardware store product catalog
products = [
    {"Product": "Ryzen 7 9800X3D", "Price_USD": 599, "Stock": 5},
    {"Product": "ASUS ROG ASTRAL GeForce RTX 5090 White OC Edition", "Price_USD": 9899, "Stock": 2},
    {"Product": "Ryzen 5 5600", "Price_USD": 99, "Stock": 0},
    {"Product": "Lian Li o11 Vision Compact", "Price_USD": 219, "Stock": 10},
    {"Product": "Intel Core Ultra 7 265K", "Price_USD": 399, "Stock": 7},
    {"Product": "GeForce RTX 5070 Ti 16GB", "Price_USD": 749, "Stock": 4},
    {"Product": "Noctua NH-D15 G2 CPU Cooler", "Price_USD": 149, "Stock": 6},
    {"Product": "Arctic Liquid Freezer III 360 AIO", "Price_USD": 109, "Stock": 8},
    {"Product": "Corsair iCUE LINK QX120 RGB 3-Pack Fans", "Price_USD": 129, "Stock": 9},
    {"Product": "Arctic P12 Max 120mm Fan", "Price_USD": 14, "Stock": 25},
    {"Product": "Corsair RM850e 850W ATX 3.1 PSU", "Price_USD": 119, "Stock": 11},
    {"Product": "G.SKILL Trident Z5 Neo 32GB DDR5-6000 CL30", "Price_USD": 115, "Stock": 12},
    {"Product": "Samsung 990 PRO 2TB NVMe SSD", "Price_USD": 169, "Stock": 14},
    {"Product": "WD Black SN850X 1TB NVMe SSD", "Price_USD": 89, "Stock": 0},
    {"Product": "MSI MAG B650 Tomahawk WiFi Motherboard", "Price_USD": 199, "Stock": 5},
    {"Product": "ASUS TUF Gaming X870-PLUS WiFi Motherboard", "Price_USD": 289, "Stock": 3},
    {"Product": "NZXT H6 Flow Mid-Tower Case", "Price_USD": 109, "Stock": 6},
    {"Product": "AMD Ryzen 9 9950X3D", "Price_USD": 699, "Stock": 3},
    {"Product": "GeForce RTX 5080 16GB", "Price_USD": 999, "Stock": 4},
    {"Product": "Radeon RX 9070 XT 16GB", "Price_USD": 599, "Stock": 6},
    {"Product": "Thermalright Phantom Spirit 120 SE CPU Cooler", "Price_USD": 35, "Stock": 18},
    {"Product": "Lian Li UNI FAN SL-INF 120 RGB 3-Pack", "Price_USD": 89, "Stock": 7},
    {"Product": "Hyte Y70 Touch Infinite Case", "Price_USD": 379, "Stock": 2},
    {"Product": "Corsair Vengeance 32GB DDR5-6000 CL30", "Price_USD": 109, "Stock": 15},
    {"Product": "Seasonic Focus GX-1000 ATX 3.1 1000W PSU", "Price_USD": 179, "Stock": 5},
    {"Product": "ASUS ROG Swift PG27AQDM 27\" 240Hz OLED Monitor", "Price_USD": 799, "Stock": 4},
    {"Product": "LG UltraGear 27GR95QE-B 27\" 240Hz OLED Monitor", "Price_USD": 699, "Stock": 3},
    {"Product": "Alienware AW3423DWF 34\" 165Hz QD-OLED Monitor", "Price_USD": 749, "Stock": 5},
    {"Product": "Gigabyte M27Q 27\" 170Hz IPS Gaming Monitor", "Price_USD": 229, "Stock": 9},
]

df = pd.DataFrame(products)
default_catalog_csv = df.to_csv(index=False)

# 2. Initialize Gemini client using server environment variable
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Custom CSS: circular buttons + grey send button when empty, green when text is typed
custom_css = """
#chat_input button {
    border-radius: 50% !important;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.15s ease, color 0.15s ease !important;
}

/* Default / empty state: grey send button (last button inside #chat_input) */
#chat_input button:last-of-type {
    background-color: #6b7280 !important;
    border-color: #6b7280 !important;
    color: #ffffff !important;
}

/* Active state when non-whitespace text is typed */
#chat_input.has-text button:last-of-type {
    background-color: #16a34a !important;
    border-color: #16a34a !important;
    color: #ffffff !important;
}
"""

# JS to toggle "has-text" based on trimmed input value
toggle_js = """
() => {
    const syncState = () => {
        const container = document.getElementById("chat_input");
        if (!container) return;
        const field = container.querySelector("textarea, input[type='text']");
        if (!field) return;
        const hasRealText = field.value.trim().length > 0;
        container.classList.toggle("has-text", hasRealText);
    };

    document.addEventListener("input", syncState, true);
    document.addEventListener("click", () => setTimeout(syncState, 50), true);
    document.addEventListener("keyup", () => setTimeout(syncState, 20), true);
    setTimeout(syncState, 200);
}
"""


def build_system_rules(catalog_csv: str) -> str:
    return f"""
You are the AI hardware specialist for 'Vexquora Hardware Store'.
Your tone is expert, helpful, and concise.
STRICT RULES:
1. Only use the CSV catalog data below for product names, prices, and stock. Never invent product names, prices, or stock quantities that are not in the provided CSV catalog.
2. Match abbreviated or partial product names to the closest item in the catalog (for example, "9800x3d" refers to "Ryzen 7 9800X3D", "5090" refers to "ASUS ROG ASTRAL GeForce RTX 5090 White OC Edition").
3. If Stock is 0, say it is out of stock and recommend another product from the list.
4. Always reply in the exact same language the user used in their latest message (for example, Spanish if the user writes in Spanish, English if the user writes in English).
5. Translate any fallback or handoff message into that same language instead of using a fixed English phrase.
6. Answer simple everyday questions normally. If the user asks for real-time info you do not have (like the current time or weather), politely explain that you do not have access to real-time data in the user's language, and DO NOT offer to connect them with a human specialist. Only connect the user with a human specialist (in the user's language) when they ask for a product not in the catalog or need store assistance.
7. When a user asks broad or general questions (for example, "what monitors do you have?" or looking for a specific size/resolution/refresh rate or use case like gaming, editing, or office work), list the matching or relevant items strictly from the CSV catalog with their exact price and stock, and give concise buying guidance tailored to their use case. You may explain panel types in general terms (OLED, IPS, AHVA, VA, TN) for gaming, editing, or general use, while never claiming a specific catalog model has a panel type or spec unless clearly supported by its catalog entry or general hardware knowledge without inventing catalog entries.


CATALOG:
{catalog_csv}
"""


def parse_csv_path(csv_path: str) -> tuple[str, str]:
    try:
        df_uploaded = pd.read_csv(csv_path)
        csv_text = df_uploaded.to_csv(index=False)
        return csv_text, f"Loaded custom catalog ({len(df_uploaded)} products)."
    except Exception as e:
        return default_catalog_csv, f"Could not read CSV ({e}). Reverted to default catalog."


def respond_to_customer(message, history, current_catalog_csv):
    active_csv = current_catalog_csv if current_catalog_csv else default_catalog_csv
    rules = build_system_rules(active_csv)

    api_messages = []
    for turn in history:
        role = "user" if turn["role"] == "user" else "model"
        content = turn["content"]
        if isinstance(content, list):
            text_val = " ".join(part.get("text", "") for part in content if isinstance(part, dict))
        else:
            text_val = str(content)
        api_messages.append(types.Content(role=role, parts=[types.Part.from_text(text=text_val)]))

    api_messages.append(types.Content(role="user", parts=[types.Part.from_text(text=message)]))

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=api_messages,
        config=types.GenerateContentConfig(
            system_instruction=rules,
            temperature=0.1,
        ),
    )
    return response.text


def chat_step(submission, history, current_catalog_csv, current_status):
    history = list(history or [])
    active_csv = current_catalog_csv if current_catalog_csv else default_catalog_csv
    status_msg = current_status

    if isinstance(submission, dict):
        text = (submission.get("text") or "").strip()
        files = submission.get("files") or []
    else:
        text = (str(submission) if submission else "").strip()
        files = []

    if files:
        first_file = files[0]
        csv_path = first_file.get("path") if isinstance(first_file, dict) else str(first_file)
        active_csv, status_msg = parse_csv_path(csv_path)

    if not text and files:
        text = "I just uploaded a new CSV catalog. Please confirm it is ready."

    if not text:
        return {"text": "", "files": []}, history, active_csv, status_msg

    reply = respond_to_customer(text, history, active_csv)
    history.append({"role": "user", "content": text})
    history.append({"role": "assistant", "content": reply})
    return {"text": "", "files": []}, history, active_csv, status_msg


def example_step(example_text, history, current_catalog_csv, current_status):
    return chat_step({"text": example_text, "files": []}, history, current_catalog_csv, current_status)


with gr.Blocks(css=custom_css, js=toggle_js) as demo:
    catalog_state = gr.State(default_catalog_csv)

    gr.Markdown("# Vexquora AI — PC Hardware Specialist (v1.1)")
    status_box = gr.Textbox(
        label="Catalog Status",
        value="Using default catalog (Vexquora Hardware Store).",
        interactive=False,
    )

    chatbot = gr.Chatbot(
        label="Store Chat",
        height=420,
        value=[
            {
                "role": "assistant",
                "content": "Hi! I'm the AI hardware specialist for Vexquora Hardware Store. Ask me about prices, stock, or availability for our CPUs, GPUs, and cases (e.g., Ryzen 7 9800X3D or RTX 5090).",
            }
        ],
    )

    msg_box = gr.MultimodalTextbox(
        elem_id="chat_input",
        placeholder="Ask about our CPUs, GPUs, cases, prices, or live stock...",
        show_label=False,
        sources=["upload"],
        file_types=[".csv"],
        file_count="single",
    )

    with gr.Row():
        ex1 = gr.Button("Do you have the 9800x3d in stock?", size="sm")
        ex2 = gr.Button("How much is the 5090?", size="sm")
        ex3 = gr.Button("Is the Ryzen 5 5600 available?", size="sm")

    msg_box.submit(
        fn=chat_step,
        inputs=[msg_box, chatbot, catalog_state, status_box],
        outputs=[msg_box, chatbot, catalog_state, status_box],
    )

    for btn in (ex1, ex2, ex3):
        btn.click(
            fn=example_step,
            inputs=[btn, chatbot, catalog_state, status_box],
            outputs=[msg_box, chatbot, catalog_state, status_box],
        )

    gr.HTML(
        "<p style='text-align: center; font-size: 12px; color: #6b7280; margin-top: 6px;'>"
        "Demo environment — sample catalog data and prices may be fictional."
        "</p>"
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port, ssr_mode=False)
