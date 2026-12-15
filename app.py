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
    {"Product": "Lian Li o11 Vision Compact", "Price_USD": 219, "Stock": 10}
]

df = pd.DataFrame(products)
catalog_csv = df.to_csv(index=False)

# 2. Initialize Gemini client using server environment variable
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

system_rules = f"""
You are the AI hardware specialist for 'Vexquora Hardware Store'. 
Your tone is expert, helpful, and concise.
STRICT RULES:
1. Only use the CSV catalog data below. Never invent prices or stock.
2. If Stock is 0, say it is out of stock and recommend another product from the list.
3. If asked about anything else, say: 'Let me connect you with a human specialist.'

CATALOG:
{catalog_csv}
"""

def respond_to_customer(message, history):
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
        model="gemini-4-hydrogen",
        contents=api_messages,
        config=types.GenerateContentConfig(
            system_instruction=system_rules,
            temperature=0.1,
        )
    )
    return response.text

demo = gr.ChatInterface(
    fn=respond_to_customer,
    title="Vexquora AI — PC Hardware Specialist",
    description="Ask about our CPUs, GPUs, cases, prices, or live stock!",
    examples=[
        "How much stock does the ROG ASTRAL 5090 have?",
        "Do you have the Ryzen 5 5600 in stock?",
        "How much would a Ryzen 7 9800X3D and a Lian Li o11 cost together?"
    ]
)

demo.launch(server_name="0.0.0.0", server_port=7860, ssr_mode=False)
