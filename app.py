import os
import io
import json
import base64
import sys
import tempfile
import mimetypes
import pandas as pd
import gradio as gr
from google import genai
from google.genai import types

products = [
    {"Product": "Ryzen 7 9800X3D", "Price_USD": 599, "Stock": 5},
    {"Product": "ASUS ROG ASTRAL GeForce RTX 5090 White OC Edition", "Price_USD": 9899, "Stock": 2},
    {"Product": "Ryzen 5 5600", "Price_USD": 129, "Stock": 0},
    {"Product": "Lian Li o11 Vision Compact", "Price_USD": 219, "Stock": 10},
    {"Product": "Intel Core Ultra 7 265K", "Price_USD": 399, "Stock": 7},
    {"Product": "GeForce RTX 5070 Ti 16GB", "Price_USD": 1099, "Stock": 4},
    {"Product": "Noctua NH-D15 G2 CPU Cooler", "Price_USD": 149, "Stock": 6},
    {"Product": "Arctic Liquid Freezer III 360 AIO", "Price_USD": 109, "Stock": 8},
    {"Product": "Corsair iCUE LINK QX120 RGB 3-Pack Fans", "Price_USD": 129, "Stock": 9},
    {"Product": "Arctic P12 Max 120mm Fan", "Price_USD": 16, "Stock": 25},
    {"Product": "Corsair RM850e 850W ATX 3.1 PSU", "Price_USD": 129, "Stock": 11},
    {"Product": "G.SKILL Trident Z5 Neo 32GB DDR5-6000 CL30", "Price_USD": 620, "Stock": 12},
    {"Product": "Samsung 990 PRO 2TB NVMe SSD", "Price_USD": 379, "Stock": 14},
    {"Product": "WD Black SN850X 1TB NVMe SSD", "Price_USD": 249, "Stock": 0},
    {"Product": "MSI MAG B650 Tomahawk WiFi Motherboard", "Price_USD": 219, "Stock": 5},
    {"Product": "ASUS TUF Gaming X870-PLUS WiFi Motherboard", "Price_USD": 299, "Stock": 3},
    {"Product": "NZXT H6 Flow Mid-Tower Case", "Price_USD": 119, "Stock": 6},
    {"Product": "AMD Ryzen 9 9950X3D", "Price_USD": 699, "Stock": 3},
    {"Product": "GeForce RTX 5080 16GB", "Price_USD": 1799, "Stock": 4},
    {"Product": "Radeon RX 9070 XT 16GB", "Price_USD": 899, "Stock": 6},
    {"Product": "Thermalright Phantom Spirit 120 SE CPU Cooler", "Price_USD": 39, "Stock": 18},
    {"Product": "Lian Li UNI FAN SL-INF 120 RGB 3-Pack", "Price_USD": 99, "Stock": 7},
    {"Product": "Hyte Y70 Touch Infinite Case", "Price_USD": 379, "Stock": 2},
    {"Product": "Corsair Vengeance 32GB DDR5-6000 CL30", "Price_USD": 540, "Stock": 15},
    {"Product": "Seasonic Focus GX-1000 ATX 3.1 1000W PSU", "Price_USD": 189, "Stock": 5},
    {"Product": "ASUS ROG Swift PG27AQDM 27\" 240Hz OLED Monitor", "Price_USD": 799, "Stock": 4},
    {"Product": "LG UltraGear 27GR95QE-B 27\" 240Hz OLED Monitor", "Price_USD": 699, "Stock": 3},
    {"Product": "Alienware AW3423DWF 34\" 165Hz QD-OLED Monitor", "Price_USD": 749, "Stock": 5},
    {"Product": "Gigabyte M27Q 27\" 170Hz IPS Gaming Monitor", "Price_USD": 229, "Stock": 9},
    {"Product": "NVIDIA GeForce RTX 5090 Founders Edition", "Price_USD": 4299, "Stock": 2},
    {"Product": "NVIDIA GeForce RTX 5080 Founders Edition", "Price_USD": 1699, "Stock": 5},
    {"Product": "MSI GeForce RTX 5080 GAMING TRIO OC 16GB", "Price_USD": 1999, "Stock": 4},
    {"Product": "Gigabyte GeForce RTX 5070 Ti GAMING OC 16GB", "Price_USD": 1179, "Stock": 6},
    {"Product": "ASUS TUF Gaming GeForce RTX 5070 Ti OC 16GB", "Price_USD": 1229, "Stock": 3},
    {"Product": "Sapphire PULSE Radeon RX 9070 XT 16GB", "Price_USD": 949, "Stock": 8},
    {"Product": "Sapphire NITRO+ Radeon RX 9070 XT 16GB", "Price_USD": 1149, "Stock": 4},
    {"Product": "Gigabyte Radeon RX 9070 XT GAMING OC 16GB", "Price_USD": 979, "Stock": 5},
    {"Product": "Gigabyte Radeon RX 9070 GAMING OC 16GB", "Price_USD": 879, "Stock": 5},
    {"Product": "Sapphire PULSE Radeon RX 9060 XT 16GB", "Price_USD": 649, "Stock": 7},
    {"Product": "Intel Arc B580 Limited Edition 12GB", "Price_USD": 429, "Stock": 6},
    {"Product": "ASRock Intel Arc B580 Challenger OC 12GB", "Price_USD": 459, "Stock": 5},
    {"Product": "ASRock Intel Arc B570 Challenger OC 10GB", "Price_USD": 349, "Stock": 8},
    {"Product": "Patriot Viper Venom 32GB DDR5-6000 CL30", "Price_USD": 485, "Stock": 9},
    {"Product": "Kingston NV3 1TB PCIe 4.0 NVMe SSD", "Price_USD": 159, "Stock": 12},
    {"Product": "Samsung 9100 PRO 1TB PCIe 5.0 NVMe SSD", "Price_USD": 269, "Stock": 4},
    {"Product": "be quiet! Pure Power 12 M 750W ATX 3.1 PSU", "Price_USD": 109, "Stock": 8},
    {"Product": "Fractal Design North Mesh Case", "Price_USD": 139, "Stock": 6},
    {"Product": "Sapphire PULSE Radeon RX 9070 16GB", "Price_USD": 849, "Stock": 7},
    {"Product": "Sapphire NITRO+ Radeon RX 9070 16GB", "Price_USD": 969, "Stock": 3},
    {"Product": "ASUS TUF Gaming Radeon RX 9070 XT OC 16GB", "Price_USD": 1099, "Stock": 4},
    {"Product": "ASUS Prime Radeon RX 9070 XT OC 16GB", "Price_USD": 959, "Stock": 6},
    {"Product": "PowerColor Hellhound Radeon RX 9070 XT 16GB", "Price_USD": 989, "Stock": 5},
    {"Product": "PowerColor Red Devil Radeon RX 9070 XT 16GB", "Price_USD": 1169, "Stock": 2},
    {"Product": "ASRock Steel Legend Radeon RX 9070 XT 16GB", "Price_USD": 969, "Stock": 5},
    {"Product": "XFX Swift Radeon RX 9070 XT Triple Fan 16GB", "Price_USD": 929, "Stock": 6},
    {"Product": "Sparkle Intel Arc B580 TITAN OC 12GB", "Price_USD": 449, "Stock": 4},
    {"Product": "Acer Nitro Intel Arc B580 OC 12GB", "Price_USD": 439, "Stock": 5},
    {"Product": "Sparkle Intel Arc B570 GUARDIAN OC 10GB", "Price_USD": 339, "Stock": 6},
    {"Product": "ASUS TUF Gaming VG249Q1A 24\" 165Hz IPS Monitor", "Price_USD": 189, "Stock": 10},
    {"Product": "AOC 24G4 24\" 180Hz IPS Gaming Monitor", "Price_USD": 169, "Stock": 12},
    {"Product": "BenQ ZOWIE XL2546K 24.5\" 240Hz TN Esports Monitor", "Price_USD": 349, "Stock": 5},
    {"Product": "ASUS ROG Swift Pro PG248QP 24.1\" 540Hz TN Esports Monitor", "Price_USD": 899, "Stock": 3},
    {"Product": "Alienware AW2524HF 24.5\" 500Hz IPS Esports Monitor", "Price_USD": 649, "Stock": 4},
    {"Product": "ASUS ROG Swift OLED PG27AQDP 27\" 480Hz OLED Esports Monitor", "Price_USD": 999, "Stock": 2},
    {"Product": "MSI MPG 271QRX QD-OLED 27\" 360Hz 1440p Gaming Monitor", "Price_USD": 799, "Stock": 4},
    {"Product": "ASUS ROG Swift PG27UCDM 27\" 4K 240Hz OLED Monitor", "Price_USD": 1099, "Stock": 3},
    {"Product": "Gigabyte M28U 28\" 4K 144Hz IPS Gaming Monitor", "Price_USD": 479, "Stock": 6},
]

df = pd.DataFrame(products)
default_catalog_csv = df.to_csv(index=False)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

custom_css = """
#composer_wrapper {
    position: relative !important;
    overflow: visible !important;
}

#composer_wrapper.has-attached-photo #chat_input {
    border-radius: 24px !important;
    padding: 12px 14px 10px 14px !important;
}

#composer_wrapper.has-attached-photo #chat_input > div,
#composer_wrapper.has-attached-photo #chat_input .input-row,
#composer_wrapper.has-attached-photo #chat_input [class*="row"] {
    flex-wrap: wrap !important;
    align-items: center !important;
    position: relative !important;
}

#attached_photo_preview {
    display: none;
    position: relative;
    width: 92px;
    height: 92px;
    flex: 0 0 92px;
    margin: 0 12px 10px 2px;
    border-radius: 16px;
    overflow: hidden;
    background-color: #f3f4f6;
    border: 1px solid rgba(255, 255, 255, 0.14);
}

#composer_wrapper.has-attached-photo #attached_photo_preview {
    display: block !important;
}

#attached_photo_preview img {
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
    display: block !important;
}

#attached_photo_preview .remove-photo-btn {
    position: absolute;
    top: 5px;
    right: 5px;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: none;
    background: rgba(20, 21, 24, 0.78);
    color: #ffffff;
    font-size: 14px;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    opacity: 0;
    transition: opacity 0.14s ease, background-color 0.14s ease;
}

#attached_photo_preview:hover .remove-photo-btn,
#attached_photo_preview .remove-photo-btn:focus {
    opacity: 1;
}

#attached_photo_preview .remove-photo-btn:hover {
    background: rgba(15, 16, 18, 0.95);
}

#composer_wrapper.has-attached-photo #chat_input textarea {
    order: 2;
    width: auto !important;
    flex: 1 1 calc(100% - 165px) !important;
    min-width: 140px !important;
    min-height: 52px !important;
    margin-bottom: 8px !important;
}

#composer_wrapper.has-attached-photo #chat_input button.vex-send-btn {
    order: 3;
    margin-left: auto !important;
    margin-bottom: 42px !important;
}

#composer_wrapper.has-attached-photo #inline_plus_btn {
    order: 4;
    position: absolute !important;
    right: 1px !important;
    bottom: 4px !important;
    margin: 0 !important;
}

/* Circular '+' trigger button inside #chat_input */
#inline_plus_btn {
    border-radius: 50% !important;
    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    max-width: 34px !important;
    min-height: 34px !important;
    max-height: 34px !important;
    padding: 0 !important;
    margin: 0 8px 0 4px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    background-color: #282a2c !important;
    border: 1px solid #3c4043 !important;
    color: #e3e3e3 !important;
    font-size: 20px !important;
    font-weight: 400 !important;
    line-height: 1 !important;
    cursor: pointer !important;
    flex: 0 0 34px !important;
    align-self: center !important;
    transition: transform 0.16s ease, background-color 0.16s ease !important;
}

#inline_plus_btn:hover {
    background-color: #333537 !important;
}

#inline_plus_btn.is-open {
    transform: rotate(45deg) !important;
    background-color: #333537 !important;
}

/* Circular send button inside #chat_input */
#chat_input button.vex-send-btn {
    border-radius: 50% !important;
    width: 36px !important;
    height: 36px !important;
    min-width: 36px !important;
    max-width: 36px !important;
    min-height: 36px !important;
    max-height: 36px !important;
    padding: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    background-color: #3f4147 !important;
    border: 1px solid #3f4147 !important;
    color: #e4e4e7 !important;
    transition: background-color 0.15s ease, color 0.15s ease !important;
}

#chat_input button.vex-send-btn.is-active {
    background-color: #16a34a !important;
    border-color: #16a34a !important;
    color: #ffffff !important;
}

/* Floating dark minimalist overlay menu */
#plus_menu {
    position: absolute !important;
    bottom: calc(100% + 8px) !important;
    left: 6px !important;
    z-index: 9999 !important;
    width: 215px !important;
    min-width: 215px !important;
    background-color: #1e1f22 !important;
    border: 1px solid #333538 !important;
    border-radius: 16px !important;
    padding: 6px !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55) !important;
    display: none;
    flex-direction: column !important;
    gap: 2px !important;
}

#plus_menu.open {
    display: flex !important;
}

.plus-menu-item {
    display: flex !important;
    align-items: center !important;
    gap: 10px !important;
    width: 100% !important;
    height: 38px !important;
    background: transparent !important;
    border: none !important;
    border-radius: 10px !important;
    color: #e3e3e3 !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    padding: 0 12px !important;
    cursor: pointer !important;
    text-align: left !important;
}

.plus-menu-item:hover {
    background-color: #2c2e32 !important;
    color: #ffffff !important;
}

.plus-menu-item svg {
    width: 16px !important;
    height: 16px !important;
    min-width: 16px !important;
    flex: 0 0 16px !important;
    stroke: #c4c7c5 !important;
}

/* Keep mounted in DOM so Gradio change event always fires */
#csv_payload_box,
#photo_payload_box {
    position: fixed !important;
    left: -9999px !important;
    top: -9999px !important;
    width: 1px !important;
    height: 1px !important;
    opacity: 0 !important;
    pointer-events: none !important;
}
"""

setup_js = """
() => {
    const setFieldValue = (el, val) => {
        if (!el) return;
        const proto = el.tagName === "TEXTAREA"
            ? window.HTMLTextAreaElement.prototype
            : window.HTMLInputElement.prototype;
        const desc = Object.getOwnPropertyDescriptor(proto, "value");
        if (desc && desc.set) {
            desc.set.call(el, val);
        } else {
            el.value = val;
        }
        el.dispatchEvent(new Event("input", { bubbles: true }));
        el.dispatchEvent(new Event("change", { bubbles: true }));
    };

    const findSendBtn = (container) => {
        if (!container) return null;
        const buttons = Array.from(container.querySelectorAll("button")).filter(
            (b) => b.id !== "inline_plus_btn" && !b.classList.contains("remove-photo-btn")
        );
        return buttons.length ? buttons[buttons.length - 1] : null;
    };

    const syncSendBtnState = () => {
        const container = document.getElementById("chat_input");
        const wrapper = document.getElementById("composer_wrapper");
        if (!container || !wrapper) return;

        const field = container.querySelector("textarea, input[type='text']");
        const hasRealText = field ? field.value.trim().length > 0 : false;
        const hasPhoto = wrapper.classList.contains("has-attached-photo");
        const isActive = hasRealText || hasPhoto;

        container.classList.toggle("has-text", hasRealText);

        const sendBtn = findSendBtn(container);
        if (sendBtn) {
            sendBtn.classList.add("vex-send-btn");
            sendBtn.style.setProperty("border-radius", "50%", "important");
            sendBtn.style.setProperty("width", "36px", "important");
            sendBtn.style.setProperty("height", "36px", "important");
            sendBtn.style.setProperty("min-width", "36px", "important");
            sendBtn.style.setProperty("max-width", "36px", "important");
            sendBtn.style.setProperty("min-height", "36px", "important");
            sendBtn.style.setProperty("max-height", "36px", "important");
            sendBtn.style.setProperty("padding", "0", "important");

            if (isActive) {
                sendBtn.classList.add("is-active");
                sendBtn.disabled = false;
                sendBtn.style.setProperty("background-color", "#16a34a", "important");
                sendBtn.style.setProperty("border-color", "#16a34a", "important");
                sendBtn.style.setProperty("color", "#ffffff", "important");
            } else {
                sendBtn.classList.remove("is-active");
                sendBtn.style.setProperty("background-color", "#3f4147", "important");
                sendBtn.style.setProperty("border-color", "#3f4147", "important");
                sendBtn.style.setProperty("color", "#e4e4e7", "important");
            }
        }
    };

    const clearPhotoPreview = () => {
        const wrapper = document.getElementById("composer_wrapper");
        const preview = document.getElementById("attached_photo_preview");
        if (wrapper) wrapper.classList.remove("has-attached-photo");
        if (preview) {
            preview.innerHTML = "";
        }
        const photoBox = document.getElementById("photo_payload_box");
        const photoInput = photoBox ? photoBox.querySelector("textarea, input[type='text']") : null;
        if (photoInput) setFieldValue(photoInput, "");
        syncSendBtnState();
    };

    const renderPhotoPreview = (fileName, dataUrl) => {
        const container = document.getElementById("chat_input");
        const wrapper = document.getElementById("composer_wrapper");
        if (!container || !wrapper) return;

        const field = container.querySelector("textarea, input[type='text']");
        const inputRow = field ? field.parentElement : container;

        let preview = document.getElementById("attached_photo_preview");
        if (!preview) {
            preview = document.createElement("div");
            preview.id = "attached_photo_preview";
            preview.style.order = "1";
        }
        if (inputRow && preview.parentElement !== inputRow) {
            inputRow.insertBefore(preview, field || null);
        }
    
        wrapper.classList.add("has-attached-photo");
        preview.innerHTML = `
            <img src="${dataUrl}" alt="${fileName}" />
            <button type="button" class="remove-photo-btn" aria-label="Remove photo">&times;</button>
        `;
        const removeBtn = preview.querySelector(".remove-photo-btn");
        if (removeBtn) {
            removeBtn.addEventListener("click", (e) => {
                e.preventDefault();
                e.stopPropagation();
                clearPhotoPreview();
            });
        }
        syncSendBtnState();
    };

    const ensureNativePhotoInput = () => {
        let input = document.getElementById("native_photo_file_input");
        if (!input) {
            input = document.createElement("input");
            input.id = "native_photo_file_input";
            input.type = "file";
            input.accept = ".png,.jpg,.jpeg,.webp,.gif,image/png,image/jpeg,image/webp,image/gif";
            input.style.display = "none";
            document.body.appendChild(input);

            input.addEventListener("change", () => {
                const file = input.files && input.files[0];
                if (!file) return;
                const reader = new FileReader();
                reader.onload = () => {
                    const dataUrl = typeof reader.result === "string" ? reader.result : "";
                    if (!dataUrl) return;
                    renderPhotoPreview(file.name, dataUrl);
                    const boxWrapper = document.getElementById("photo_payload_box");
                    const targetInput = boxWrapper ? boxWrapper.querySelector("textarea, input[type='text']") : null;
                    if (targetInput) {
                        const payload = JSON.stringify({
                            name: file.name,
                            data_url: dataUrl,
                            ts: Date.now()
                        });
                        setFieldValue(targetInput, payload);
                    }
                    const chatField = document.querySelector("#chat_input textarea, #chat_input input[type='text']");
                    if (chatField) chatField.focus();
                };
                reader.readAsDataURL(file);
                input.value = "";
            });
        }
        return input;
    };

    const ensureNativeCsvInput = () => {
        let input = document.getElementById("native_csv_file_input");
        if (!input) {
            input = document.createElement("input");
            input.id = "native_csv_file_input";
            input.type = "file";
            input.accept = ".csv,text/csv";
            input.style.display = "none";
            document.body.appendChild(input);

            input.addEventListener("change", async () => {
                const file = input.files && input.files[0];
                if (!file) return;
                const content = await file.text();
                const boxWrapper = document.getElementById("csv_payload_box");
                const targetInput = boxWrapper ? boxWrapper.querySelector("textarea, input[type='text']") : null;
                if (targetInput) {
                    const payload = JSON.stringify({
                        name: file.name,
                        content: content,
                        ts: Date.now()
                    });
                    setFieldValue(targetInput, payload);
                }
                input.value = "";
            });
        }
        return input;
    };

    const ensureUI = () => {
        ensureNativePhotoInput();
        ensureNativeCsvInput();

        const container = document.getElementById("chat_input");
        const wrapper = document.getElementById("composer_wrapper");
        if (!container || !wrapper) return;

        const field = container.querySelector("textarea, input[type='text']");
        if (field) {
            if (!document.getElementById("inline_plus_btn")) {
                const plusBtn = document.createElement("button");
                plusBtn.id = "inline_plus_btn";
                plusBtn.type = "button";
                plusBtn.setAttribute("aria-label", "More options");
                plusBtn.textContent = "+";

                plusBtn.addEventListener("click", (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    const menu = document.getElementById("plus_menu");
                    if (!menu) return;
                    const willOpen = !menu.classList.contains("open");
                    menu.classList.toggle("open", willOpen);
                    plusBtn.classList.toggle("is-open", willOpen);
                }, true);

                const inputRow = field.parentElement;
                if (inputRow) {
                    inputRow.style.display = "flex";
                    inputRow.style.alignItems = "center";
                    inputRow.insertBefore(plusBtn, field);
                }
            }
        }

        if (!document.getElementById("plus_menu")) {
            const menu = document.createElement("div");
            menu.id = "plus_menu";
            menu.innerHTML = `
                <button type="button" id="menu_upload_photo" class="plus-menu-item">
                    <svg viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <rect x="3" y="4" width="18" height="16" rx="2.5"></rect>
                        <circle cx="8.5" cy="9.5" r="1.5"></circle>
                        <path d="M21 16l-5-5-6 6-2-2-5 5"></path>
                    </svg>
                    <span>Upload Photo</span>
                </button>
                <button type="button" id="menu_upload_csv" class="plus-menu-item">
                    <svg viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
                    </svg>
                    <span>Upload CSV</span>
                </button>
            `;
            wrapper.appendChild(menu);

            const closeMenu = () => {
                menu.classList.remove("open");
                const plusBtn = document.getElementById("inline_plus_btn");
                if (plusBtn) plusBtn.classList.remove("is-open");
            };

            document.getElementById("menu_upload_photo").addEventListener("click", (e) => {
                e.preventDefault();
                e.stopPropagation();
                closeMenu();
                ensureNativePhotoInput().click();
            });

            document.getElementById("menu_upload_csv").addEventListener("click", (e) => {
                e.preventDefault();
                e.stopPropagation();
                closeMenu();
                ensureNativeCsvInput().click();
            });

            document.addEventListener("click", (e) => {
                if (!menu.contains(e.target) && e.target.id !== "inline_plus_btn") {
                    closeMenu();
                }
            });
        }

        syncSendBtnState();
    };

    document.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            const chatField = document.querySelector("#chat_input textarea, #chat_input input[type='text']");
            if (chatField && e.target === chatField) {
                setTimeout(clearPhotoPreview, 120);
            }
        }
    }, true);

    document.addEventListener("click", (e) => {
        const sendBtn = e.target.closest("#chat_input button.vex-send-btn");
        if (sendBtn) {
            setTimeout(clearPhotoPreview, 120);
        }
        setTimeout(ensureUI, 50);
    }, true);

    document.addEventListener("input", ensureUI, true);
    document.addEventListener("keyup", () => setTimeout(ensureUI, 20), true);
    setInterval(syncSendBtnState, 200);
    setTimeout(ensureUI, 150);
    setTimeout(ensureUI, 500);
}
"""


def build_system_rules(catalog_csv: str) -> str:
    return f"""
You are the AI hardware specialist for 'Vexquora Hardware Store'.
Your tone is expert, helpful, and concise.
STRICT RULES:
1. Only use the CSV catalog data below for product names, prices, and stock. Never invent product names, prices, or stock quantities that are not in the provided CSV catalog.
2. Match abbreviated or partial product names to the closest item in the catalog (for example, "9800x3d" refers to "Ryzen 7 9800X3D", "5090" refers to "ASUS ROG ASTRAL GeForce RTX 5090 White OC Edition" or "NVIDIA GeForce RTX 5090 Founders Edition", "b580" refers to Intel Arc B580 models in the catalog).
3. If Stock is 0, say it is out of stock and recommend another product from the list.
4. Always reply in the exact same language the user used in their latest message (for example, Spanish if the user writes in Spanish, English if the user writes in English).
5. Translate any fallback or handoff message into that same language instead of using a fixed English phrase.
6. Answer simple everyday questions normally. If the user asks for real-time info you do not have (like the current time or weather), politely explain that you do not have access to real-time data in the user's language, and DO NOT offer to connect them with a human specialist. Only connect the user with a human specialist (in the user's language) when they ask for a product not in the catalog or need store assistance.
7. When a user asks broad or general questions (for example, "what GPUs or monitors do you have?", looking for a specific resolution/refresh rate/wattage/size, or asking for recommendations for gaming, editing, streaming, or a PC build), list the matching or relevant items strictly from the CSV catalog with their exact price and stock, and give concise buying guidance tailored to their use case. If no catalog item matches a requested spec (such as a resolution or refresh rate not listed in the active catalog), state that clearly without inventing items, suggest the closest alternatives in the catalog, and only offer human specialist help if they want to check for special orders outside the catalog. You may explain panel types (OLED, IPS, AHVA, VA, TN) or general differences between Founders Edition and AIB/partner cards (such as Sapphire, Gigabyte, ASUS, MSI, ASRock, PowerColor, XFX, Sparkle, and Acer coolers, acoustics, or factory clocks) in general hardware terms without inventing catalog entries or unverified specs.
8. When the user provides an image, inspect it carefully to identify hardware, components, labels, or setups, answer their question or give practical guidance, and only cite product names, prices, or stock from the CSV catalog when matching items to the catalog.


CATALOG:
{catalog_csv}
"""


def parse_csv_content(csv_content: str, file_name: str = "catalog.csv") -> tuple[str, str]:
    try:
        df_uploaded = pd.read_csv(io.StringIO(csv_content))
        if df_uploaded.empty:
            return default_catalog_csv, f"CSV '{file_name}' is empty. Reverted to default catalog."
        csv_text = df_uploaded.to_csv(index=False)
        return csv_text, f"Loaded custom catalog ({len(df_uploaded)} products) from {file_name}."
    except Exception as e:
        return default_catalog_csv, f"Could not read CSV ({e}). Reverted to default catalog."


def _save_data_url_to_temp(data_url: str, file_name: str = "image.png") -> str | None:
    if not data_url or "," not in data_url:
        return None
    header, b64_data = data_url.split(",", 1)
    ext = ".png"
    if "jpeg" in header or "jpg" in header:
        ext = ".jpg"
    elif "webp" in header:
        ext = ".webp"
    elif "gif" in header:
        ext = ".gif"
    elif file_name and "." in file_name:
        ext = os.path.splitext(file_name)[1].lower() or ".png"

    try:
        raw_bytes = base64.b64decode(b64_data)
        tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        tmp_file.write(raw_bytes)
        tmp_file.flush()
        tmp_file.close()
        return tmp_file.name
    except Exception:
        return None


def _extract_file_path(item) -> str | None:
    if isinstance(item, dict):
        return item.get("path") or item.get("url")
    if isinstance(item, (list, tuple)) and item:
        return _extract_file_path(item[0])
    return str(item) if item else None


def _build_image_part(image_path: str) -> types.Part | None:
    if not image_path or not os.path.exists(image_path):
        return None
    mime_type, _ = mimetypes.guess_type(image_path)
    if not mime_type or not mime_type.startswith("image/"):
        mime_type = "image/png" if image_path.lower().endswith(".png") else "image/jpeg"
    with open(image_path, "rb") as f:
        data = f.read()
    return types.Part.from_bytes(data=data, mime_type=mime_type)


def _extract_turn_parts(content) -> list[types.Part]:
    parts: list[types.Part] = []
    if isinstance(content, list):
        for item in content:
            parts.extend(_extract_turn_parts(item))
    elif isinstance(content, dict):
        if content.get("text"):
            parts.append(types.Part.from_text(text=str(content["text"])))
        p_path = content.get("path") or content.get("url")
        if p_path:
            img_part = _build_image_part(str(p_path))
            if img_part is not None:
                parts.append(img_part)
    elif isinstance(content, (tuple, set)):
        for item in content:
            parts.extend(_extract_turn_parts(item))
    elif content is not None:
        obj_path = getattr(content, "path", None)
        if isinstance(obj_path, str) and os.path.exists(obj_path):
            img_part = _build_image_part(obj_path)
            if img_part is not None:
                parts.append(img_part)
            return parts

        text_val = str(content).strip()
        if text_val:
            if os.path.exists(text_val):
                img_part = _build_image_part(text_val)
                if img_part is not None:
                    parts.append(img_part)
            else:
                parts.append(types.Part.from_text(text=text_val))
    return parts


def respond_to_customer(message, history, current_catalog_csv, image_paths=None):
    active_csv = current_catalog_csv if current_catalog_csv else default_catalog_csv
    rules = build_system_rules(active_csv)

    api_messages = []
    for turn in (history or []):
        if not isinstance(turn, dict):
            continue
        role = "user" if turn.get("role") == "user" else "model"
        turn_parts = _extract_turn_parts(turn.get("content"))
        if turn_parts:
            api_messages.append(types.Content(role=role, parts=turn_parts))

    user_parts = []
    for img_path in (image_paths or []):
        part = _build_image_part(img_path)
        if part is not None:
            user_parts.append(part)

    clean_msg = (message or "").strip()
    if clean_msg:
        user_parts.append(types.Part.from_text(text=clean_msg))
    elif user_parts:
        user_parts.append(types.Part.from_text(text="Please inspect this image and help me with it."))

    if not user_parts:
        return ""

    api_messages.append(types.Content(role="user", parts=user_parts))

    print(
        f"[VEXQUORA CHAT] Message: {clean_msg!r} | Images: {len(image_paths or [])}",
        file=sys.stdout,
        flush=True,
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=api_messages,
        config=types.GenerateContentConfig(
            system_instruction=rules,
            temperature=0.1,
        ),
    )
    return response.text or ""


def handle_photo_payload(payload_str, current_photo_path):
    if not payload_str or not payload_str.strip():
        return None
    try:
        data = json.loads(payload_str)
        file_name = data.get("name") or "image.png"
        data_url = data.get("data_url") or ""
        saved_path = _save_data_url_to_temp(data_url, file_name=file_name)
        return saved_path or current_photo_path
    except Exception:
        return current_photo_path


def handle_csv_payload(payload_str, history, current_catalog_csv, current_status):
    history = list(history or [])
    if not payload_str or not payload_str.strip():
        return current_catalog_csv, current_status, history

    try:
        data = json.loads(payload_str)
        file_name = data.get("name") or "catalog.csv"
        csv_content = data.get("content") or ""
    except Exception:
        file_name = "catalog.csv"
        csv_content = payload_str

    active_csv, status_msg = parse_csv_content(csv_content, file_name=file_name)
    reply = respond_to_customer(
        "I just uploaded a new CSV catalog. Please confirm it is loaded and summarize what's available.",
        history,
        active_csv,
    )
    history.append({"role": "user", "content": f"Uploaded catalog: {file_name}"})
    history.append({"role": "assistant", "content": reply})
    return active_csv, status_msg, history


def _build_user_chat_entry(image_paths: list[str], text: str):
    """Build valid Chatbot message entries for image(s) and/or text."""
    entries = []
    for img in (image_paths or []):
        if img and os.path.exists(img):
            entries.append({"role": "user", "content": gr.Image(img)})
    clean_text = (text or "").strip()
    if clean_text:
        entries.append({"role": "user", "content": clean_text})
    return entries


def chat_step(submission, attached_photo_path, photo_payload_str, history, current_catalog_csv, current_status):
    history = list(history or [])
    active_csv = current_catalog_csv if current_catalog_csv else default_catalog_csv
    status_msg = current_status

    if isinstance(submission, dict):
        text = (submission.get("text") or "").strip()
        files = submission.get("files") or []
    else:
        text = (str(submission) if submission else "").strip()
        files = []

    resolved_photo = attached_photo_path
    if not resolved_photo and photo_payload_str and photo_payload_str.strip():
        resolved_photo = handle_photo_payload(photo_payload_str, None)

    image_paths = []
    if resolved_photo and os.path.exists(resolved_photo):
        image_paths.append(resolved_photo)

    for f_item in files:
        f_path = _extract_file_path(f_item)
        if not f_path:
            continue
        if f_path.lower().endswith(".csv"):
            try:
                with open(f_path, "r", encoding="utf-8", errors="replace") as f:
                    active_csv, status_msg = parse_csv_content(f.read(), file_name=os.path.basename(f_path))
            except Exception as e:
                status_msg = f"Could not read CSV ({e})."
        elif f_path not in image_paths:
            image_paths.append(f_path)

    if not text and files and not image_paths:
        text = "I just uploaded a new CSV catalog. Please confirm it is ready."

    if not text and not image_paths:
        return {"text": "", "files": []}, None, "", history, active_csv, status_msg

        print(
            f"[VEXQUORA EVENT] New submission -> text={text!r}, photos={len(image_paths)}, catalog={status_msg!r}",
            file=sys.stdout,
            flush=True,
        )
    
    reply = respond_to_customer(text, history, active_csv, image_paths=image_paths)
    history.extend(_build_user_chat_entry(image_paths, text))
    history.append({"role": "assistant", "content": reply})
    return {"text": "", "files": []}, None, "", history, active_csv, status_msg


def example_step(example_text, attached_photo_path, photo_payload_str, history, current_catalog_csv, current_status):
    return chat_step(
        {"text": example_text, "files": []},
        attached_photo_path,
        photo_payload_str,
        history,
        current_catalog_csv,
        current_status,
    )


with gr.Blocks() as demo:
    catalog_state = gr.State(default_catalog_csv)
    attached_photo_state = gr.State(None)

    gr.Markdown("# Vexquora AI — PC Hardware Specialist (v1.2)")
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
                "content": "Hi! I'm the AI hardware specialist for Vexquora Hardware Store. Ask me about prices, stock, or availability, or click '+' to upload an image or a CSV catalog.",
            }
        ],
    )

    csv_payload_box = gr.Textbox(
        elem_id="csv_payload_box",
        value="",
        visible=True,
    )

    photo_payload_box = gr.Textbox(
        elem_id="photo_payload_box",
        value="",
        visible=True,
    )

    with gr.Group(elem_id="composer_wrapper"):
        msg_box = gr.MultimodalTextbox(
            elem_id="chat_input",
            placeholder="Ask about our CPUs, GPUs, cases, prices, or live stock...",
            show_label=False,
            sources=[],
            file_count="single",
        )

    with gr.Row():
        ex1 = gr.Button("Do you have the 9800x3d in stock?", size="sm")
        ex2 = gr.Button("How much is the 5090?", size="sm")
        ex3 = gr.Button("Is the Ryzen 5 5600 available?", size="sm")

    photo_payload_box.change(
        fn=handle_photo_payload,
        inputs=[photo_payload_box, attached_photo_state],
        outputs=[attached_photo_state],
    )

    csv_payload_box.change(
        fn=handle_csv_payload,
        inputs=[csv_payload_box, chatbot, catalog_state, status_box],
        outputs=[catalog_state, status_box, chatbot],
    )

    msg_box.submit(
        fn=chat_step,
        inputs=[msg_box, attached_photo_state, photo_payload_box, chatbot, catalog_state, status_box],
        outputs=[msg_box, attached_photo_state, photo_payload_box, chatbot, catalog_state, status_box],
    )

    for btn in (ex1, ex2, ex3):
        btn.click(
            fn=example_step,
            inputs=[btn, attached_photo_state, photo_payload_box, chatbot, catalog_state, status_box],
            outputs=[msg_box, attached_photo_state, photo_payload_box, chatbot, catalog_state, status_box],
        )

    gr.HTML(
        "<p style='text-align: center; font-size: 12px; color: #6b7280; margin-top: 6px;'>"
        "Demo environment — sample catalog data and prices may be fictional."
        "</p>"
    )

if __name__ == "__main__":
    gr.close_all()
    port = int(os.environ["PORT"]) if os.environ.get("PORT") else None
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        ssr_mode=False,
        css=custom_css,
        js=setup_js,
    )
