import os
import html
import datetime
import requests
import gradio as gr

threads = [
    ("Student Pioneer", "I will complete my engineering degree and build technology that lifts others."),
    ("Courage Circle", "No one gets to decide my worth or my timeline except me."),
    ("Future Innovator", "My curiosity in physics and computing belongs in every room where decisions are made.")
]
is_open = False
is_disguised = False
stem_index = 0

STEM_NOTES = [
    (
        "✨ Women belong in STEM — let's find our inner problem-solving strength! ✨",
        "PHYS-301: Quantum Mechanics & Wavefunctions",
        [
            ("1. Time-Dependent Schrödinger Equation:", "iℏ (∂Ψ/∂t) = [ - (ℏ² / 2m) ∇² + V(r, t) ] Ψ"),
            ("2. Heisenberg Uncertainty Principle:", "Δx · Δp ≥ ℏ / 2"),
            ("3. Normalization Condition:", "∫ |Ψ(x, t)|² dx = 1  (from -∞ to +∞)")
        ]
    ),
    (
        "🚀 Every equation solved is proof that women's minds shape the universe! 🚀",
        "MATH-204: Vector & Multivariable Calculus",
        [
            ("1. Gauss's Divergence Theorem:", "∭_V (∇ · F) dV = ∬_S (F · n) dS"),
            ("2. Stokes' Theorem:", "∬_S (∇ × F) · dS = ∮_C F · dr"),
            ("3. Euler's Identity & Taylor Series:", "e^(iπ) + 1 = 0   |   f(x) = ∑ [ f⁽ⁿ⁾(a) / n! ] (x - a)ⁿ")
        ]
    ),
    (
        "⚛️ Curiosity has no gender — embrace the beauty of Quantum & Calculus! ⚛️",
        "PHYS-402: Quantum Operators & Fourier Analysis",
        [
            ("1. Canonical Commutation Relation:", "[ x̂, p̂ ] = x̂p̂ - p̂x̂ = iℏ"),
            ("2. Dirac Bra-Ket Expectation Value:", "⟨A⟩ = ⟨Ψ | Â | Ψ⟩ = ∫ Ψ*(x) Â Ψ(x) dx"),
            ("3. Fourier Transform Pair:", "f̂(k) = ∫ f(x) e^(-2πikx) dx")
        ]
    )
]

CUSTOM_CSS = """
.gradio-container { background: radial-gradient(circle at top, #131829 0%, #080b12 100%) !important; color: #f4f1fa !important; }
#door-toggle-btn { position: absolute !important; opacity: 0 !important; pointer-events: none !important; height: 0 !important; padding: 0 !important; margin: 0 !important; }
@keyframes tickerScroll { 0% { transform: translateX(100%); } 100% { transform: translateX(-100%); } }
.mission-ticker-wrap { width: 100%; overflow: hidden; background: linear-gradient(90deg, #0f3d3e, #241744, #0f3d3e); border: 1px solid #f3c65f; border-radius: 10px; padding: 8px 0; margin-bottom: 10px; }
.mission-ticker-text { display: inline-block; white-space: nowrap; color: #ffeaa7; font-family: Georgia, serif; font-size: 13.5px; animation: tickerScroll 24s linear infinite; }
@keyframes seamPulse { 0%, 100% { box-shadow: 0 0 10px #ffd700; opacity: 0.85; } 50% { box-shadow: 0 0 28px #fff3b0; opacity: 1; } }
.tapestry-viewport { position: relative; width: 100%; height: 245px; perspective: 1200px; border-radius: 16px; overflow: hidden; border: 3px double #e5b84b; background: radial-gradient(circle at center, #241744 0%, #0b0e17 100%); cursor: pointer; user-select: none; }
.tapestry-sanctum { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 24px; text-align: center; z-index: 1; }
.door-panel { position: absolute; top: 0; width: 50%; height: 100%; background: linear-gradient(135deg, #0f3d3e, #182c42); transition: transform 1.1s cubic-bezier(0.25, 1, 0.35, 1); z-index: 2; display: flex; flex-direction: column; justify-content: center; padding: 24px; box-sizing: border-box; }
.door-left { left: 0; transform-origin: left center; border-right: 3px dashed #ffd700; align-items: flex-end; text-align: right; }
.door-right { right: 0; transform-origin: right center; border-left: 3px dashed #ffd700; align-items: flex-start; text-align: left; }
.golden-tear { position: absolute; left: 50%; top: 0; transform: translateX(-50%); width: 6px; height: 100%; background: #ffd700; animation: seamPulse 2s infinite; z-index: 3; transition: opacity 0.4s ease; }
.tapestry-viewport.opened .door-left { transform: rotateY(-105deg); }
.tapestry-viewport.opened .door-right { transform: rotateY(105deg); }
.tapestry-viewport.opened .golden-tear { opacity: 0 !important; display: none !important; pointer-events: none; }
.prose h1, h1 { color: #ffd700 !important; }
.prose h3, h3 { color: #81ecec !important; }
button[role="tab"] { color: #e2e8f0 !important; font-weight: bold !important; }
button[role="tab"][aria-selected="true"] { color: #ffd700 !important; }
.prose li, ul li { color: #f8fafc !important; }
div[data-testid="chatbot"] *, .chatbot *, .message *, .message p, .message span, .message li, .message strong, .prose .message li { color: #0f172a !important; }
div[data-testid="bot"], .message.bot { background-color: #fef3c7 !important; border: 1px solid #f59e0b !important; }
div[data-testid="user"], .message.user { background-color: #e0f2fe !important; border: 1px solid #0284c7 !important; }
"""

def pick_distinct_gifs():
    files = []
    for folder in [".", "/content"]:
        if os.path.isdir(folder):
            for fn in sorted(os.listdir(folder)):
                if fn.lower().endswith((".gif", ".webp")) and not fn.startswith("clean_"):
                    files.append((fn.lower(), os.path.abspath(os.path.join(folder, fn))))
    def latest_matching(prefix, exclude_digit=False):
        matches = []
        for low, path in files:
            if low.startswith(prefix):
                if exclude_digit and len(low) > len(prefix) and low[len(prefix)].isdigit():
                    continue
                matches.append(path)
        return matches.pop() if matches else None

    g1 = latest_matching("merida", exclude_digit=True)
    g2 = latest_matching("merida2")
    g3 = latest_matching("merida3")
    g4 = latest_matching("merida4")
    valid = [g for g in [g1, g2, g3, g4] if g]
    fallback = valid.pop(0) if valid else None
    return g1 or fallback, g2 or fallback, g3 or fallback, g4 or fallback

GIF_WIKI_1, GIF_WIKI_2, GIF_ARIA, GIF_RIGHTS = pick_distinct_gifs()

def tag(name, attrs="", body=""):
    a = f" {attrs}" if attrs else ""
    return f"<{name}{a}>{body}</{name}>"

def render_tapestry_stage():
    cls = "opened" if is_open else ""
    hint = "Click anywhere on the sanctum to close the doors" if is_open else "✨ Click directly on the tapestry doors to swing them open ✨"
    left_d = tag("div", 'class="door-panel door-left"', tag("div", 'style="font-size:30px;"', "⚜️") + tag("h3", 'style="color:#f3c65f;margin:4px 0;font-family:Georgia,serif;"', "THE BROKEN") + tag("div", 'style="font-size:13px;color:#e2e8f0;"', "Silenced histories"))
    right_d = tag("div", 'class="door-panel door-right"', tag("div", 'style="font-size:30px;"', "🧶") + tag("h3", 'style="color:#f3c65f;margin:4px 0;font-family:Georgia,serif;"', "TAPESTRY") + tag("div", 'style="font-size:13px;color:#e2e8f0;"', "Touch golden seam to open"))
    sanctum = tag("div", 'class="tapestry-sanctum"',
        tag("div", 'style="font-size:28px;"', "👑 ✨ 🧶") +
        tag("h2", 'style="color:#ffd700;margin:6px 0;font-family:Georgia,serif;"', "THE UNBROKEN TAPESTRY") +
        tag("p", 'style="font-style:italic;font-size:18px;color:#ffeaa7;font-family:Georgia,serif;max-width:580px;margin:6px auto;"', '"Our fate lives within us. You only have to be brave enough to see it."') +
        tag("div", 'style="font-size:12px;color:#81ecec;margin-top:6px;"', f"{hint} • " + tag("b", 'style="color:#ffd700 !important;"', f"{len(threads)} Golden Threads Woven"))
    )
    return tag("div", f'class="tapestry-viewport {cls}" id="tapestry-box"', tag("div", 'class="golden-tear"') + left_d + right_d + sanctum)

def render_wall():
    cards = ""
    total = len(threads)
    for i, (a, t) in enumerate(reversed(threads)):
        cards += tag("div", 'style="background:#1b263b;border:1px solid #f3c65f;border-left:6px solid #ffd700;border-radius:10px;padding:14px;margin-bottom:10px;"',
            tag("p", 'style="color:#ffffff;font-family:Georgia,serif;font-size:15px;margin:0;"', f"“{html.escape(t)}”") +
            tag("div", 'style="color:#ffd700;font-size:11px;margin-top:6px;font-weight:bold;"', f"✨ THREAD #{total - i} • {html.escape(a).upper()}")
        )
    return tag("div", 'style="max-height:280px;overflow-y:auto;padding:10px;border-radius:10px;border:1px solid #3c325c;background:#0f1420;"', cards)

def build_certificate_html(author, text, thread_num):
    today = datetime.date.today().strftime("%B %d, %Y")
    cert_id = f"SDG5-{datetime.date.today().year}-{thread_num:03d}"
    return tag("div", 'style="background:linear-gradient(135deg,#1b1433,#0f292e,#1b1433);border:4px double #ffd700;border-radius:16px;padding:24px;margin:14px 0;text-align:center;"',
        tag("div", 'style="font-size:11px;letter-spacing:2px;color:#4ecdc4;font-weight:bold;"', "UNITED NATIONS SDG 5 • GENDER EQUALITY") +
        tag("div", 'style="font-size:30px;margin:6px 0;"', "🏅 ✨ 🧶") +
        tag("h2", 'style="color:#ffd700;font-family:Georgia,serif;margin:4px 0;"', "CERTIFICATE OF VOICE & ADVOCACY") +
        tag("p", 'style="color:#cbd5e1;font-size:13px;margin:4px 0;"', "This certifies that") +
        tag("div", 'style="font-size:22px;font-weight:bold;color:#fff;font-family:Georgia,serif;border-bottom:2px solid #f3c65f;display:inline-block;padding:2px 20px;margin-bottom:8px;"', html.escape(author)) +
        tag("div", 'style="background:rgba(0,0,0,0.35);border-left:4px solid #ffd700;border-right:4px solid #ffd700;padding:12px;margin:10px auto;max-width:540px;font-style:italic;color:#ffeaa7;font-family:Georgia,serif;font-size:16px;border-radius:8px;"', f"“{html.escape(text)}”") +
        tag("div", 'style="font-size:11px;color:#94a3b8;margin-top:12px;"', f"📅 {today} • 🔖 ID: " + tag("b", 'style="color:#ffd700;"', cert_id) + " • 🌍 Claim Your Voice")
    )

def toggle_doors():
    global is_open
    is_open = not is_open
    return render_tapestry_stage(), gr.update(visible=is_open)

def weave_voice(voice_text, author_name):
    import tempfile
    try:
        txt = (voice_text or "").strip()
        if not txt:
            return render_tapestry_stage(), render_wall(), gr.update(visible=False), gr.update(visible=False), "", ""
        auth = (author_name or "").strip() or "Unbroken Voice"
        threads.append((auth, txt))
        cert_html = build_certificate_html(auth, txt, len(threads))
        cert_path = os.path.join(tempfile.gettempdir(), f"SDG5_Certificate_{len(threads)}.html")
        with open(cert_path, "w", encoding="utf-8") as cf:
            cf.write(tag("html", "", tag("body", 'style="background:#0b0e17;padding:40px;"', cert_html)))
        return render_tapestry_stage(), render_wall(), gr.update(value=cert_html, visible=True), gr.update(value=cert_path, visible=True), "", ""
    except Exception as e:
        err_box = tag("div", 'style="color:#ff6b81;padding:12px;"', f"Notice: {html.escape(str(e))}")
        return render_tapestry_stage(), render_wall(), gr.update(value=err_box, visible=True), gr.update(visible=False), voice_text, author_name


def build_stem_decoy_html():
    global stem_index
    saying, title, eqs = STEM_NOTES[stem_index % len(STEM_NOTES)]
    stem_index += 1
    banner = tag("div", 'style="background:linear-gradient(90deg,#0f3d3e,#241744);color:#ffd700 !important;padding:12px 16px;border-radius:10px;font-weight:bold;text-align:center;margin-bottom:16px;font-size:15px;"', saying)
    heading = tag("h2", 'style="color:#0f172a !important;margin:0 0 8px 0;"', title) + "<hr style='border-color:#cbd5e1;'>"
    body = ""
    for label, formula in eqs:
        body += tag("p", 'style="color:#111827 !important;font-size:16px;margin:12px 0;"',
            tag("b", 'style="color:#0f3d3e !important;"', label + " ") +
            tag("span", 'style="font-family:monospace;background:#f1f5f9;color:#0f172a !important;padding:4px 8px;border-radius:6px;font-weight:bold;"', formula)
        )
    return tag("div", 'style="background:#ffffff;color:#111827 !important;padding:28px;border-radius:14px;border:2px solid #cbd5e1;font-family:Georgia,serif;"', banner + heading + body)

def toggle_quick_exit():
    global is_disguised
    is_disguised = not is_disguised
    btn_txt = "🔙 Women see the beauty in science" if is_disguised else "⚛️ STEM (Explore your strength)"
    html_val = build_stem_decoy_html() if is_disguised else ""
    return gr.update(visible=not is_disguised), gr.update(visible=is_disguised), btn_txt, html_val

def search_wikipedia(query):
    import wikipedia
    wikipedia.set_user_agent("ClaimYourVoiceSDG5/1.0 (https://huggingface.co; contact@claimyourvoice.org)")
    q = (query or "").strip()
    if not q:
        return tag("div", 'style="padding:12px;color:#ffeaa7;text-align:center;font-style:italic;"', "✨ Aim true — search any woman who changed STEM, business, or history ✨")
    try:
        titles = wikipedia.search(q, results=4)
        if not titles:
            return tag("div", 'style="padding:12px;color:#ff6b81;"', f"No results for '{html.escape(q)}'.")
        cards = ""
        for title in titles:
            try:
                page = wikipedia.page(title, auto_suggest=False)
                summary = wikipedia.summary(title, sentences=3, auto_suggest=False)
                img_url = next((u for u in page.images if u.lower().endswith((".jpg", ".jpeg", ".png")) and "icon" not in u.lower() and "logo" not in u.lower()), "")
                img = tag("img", f'src="{img_url}" style="width:72px;height:72px;object-fit:cover;border-radius:8px;margin-right:12px;"', "") if img_url else ""
                cards += tag("div", 'style="display:flex;background:#162133;border-left:4px solid #f3c65f;border-radius:8px;padding:12px;margin-bottom:10px;"',
                    img + tag("div", "",
                        tag("b", 'style="color:#ffd700;font-size:15px;"', html.escape(page.title)) +
                        tag("p", 'style="font-size:13px;margin:4px 0;color:#ffffff;"', html.escape(summary)) +
                        tag("a", f'href="{page.url}" target="_blank" style="color:#4ecdc4;font-size:12px;font-weight:bold;"', "📖 Read Full Wikipedia Bio →")
                    )
                )
            except Exception:
                continue
        return tag("div", 'style="max-height:360px;overflow-y:auto;padding:8px;"', cards) if cards else tag("div", 'style="padding:12px;color:#cbd5e1;"', "No readable summaries found. Try a full name.")
    except Exception as e:
        return tag("div", 'style="padding:12px;color:#ff6b81;"', f"Search error: {html.escape(str(e))}")

SYSTEM_PROMPT = "You are Aria, an empathetic women's empowerment counselor (UN SDG 5). Listen carefully, validate feelings naturally, and offer tailored strategies and exact boundary-setting words in 2-3 warm paragraphs."

def chat_with_aria(message, history):
    msg = (message or "").strip()
    if not msg:
        return history, ""
    history = list(history) if history else list()
    low = msg.lower()
    danger = ["forced marriage","violence","hit me","beating","abuse","threat","danger","suicide","kill myself","hurt myself","harass","stalk","blackmail","emergency","unsafe","assault"]
    if any(k in low for k in danger):
        crisis = "🚨 **IMMEDIATE SAFETY & HELPLINES (BANGLADESH)**\n\n- 📞 **Women & Children Helpline:** `109`\n- 🚨 **National Emergency:** `999`\n- 🛡️ **Police Cyber Support:** `01320-000888`\n- 🌐 **Free Legal Aid:** BLAST Legal Aid (blast.org.bd) | Ain o Salish Kendra (askbd.org)"
        history.extend([{"role":"user","content":msg},{"role":"assistant","content":crisis}])
        return history, ""

    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        history.extend([{"role":"user","content":msg},{"role":"assistant","content":"⚠️ Groq API key missing. Add GROQ_API_KEY in Colab Secrets."}])
        return history, ""

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + [{"role": t.get("role"), "content": str(t.get("content"))} for t in history] + [{"role": "user", "content": msg}]
    try:
        base_groq = "".join(["https://", "api.", "groq.", "com", "/openai/v1"])
        m_resp = requests.get(base_groq + "/models", headers={"Authorization": f"Bearer {key}"}, timeout=10).json()
        avail = [m.get("id") for m in m_resp.get("data", list()) if not any(x in m.get("id", "") for x in ["whisper", "guard", "tts", "safeguard"])]
        model_list = avail[:3] if avail else ["openai/gpt-oss-120b", "qwen/qwen3-32b", "meta-llama/llama-4-scout-17b-16e-instruct"]
        reply = None
        last_err = ""
        for model_id in model_list:
            r = requests.post(
                base_groq + "/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model_id, "messages": messages, "temperature": 0.7, "max_tokens": 500},
                timeout=15
            )
            data = r.json()
            if "choices" in data and len(data.get("choices")) > 0:
                first_choice = data.get("choices").pop(0)
                reply = first_choice.get("message", dict()).get("content")
                break
            last_err = data.get("error", dict()).get("message", str(data))
        if not reply:
            reply = f"⚠️ Groq API Error: {last_err}"
    except Exception as e:
        reply = f"⚠️ Connection Error: {e}"

    history.extend([{"role":"user","content":msg},{"role":"assistant","content":reply}])
    return history, ""

with gr.Blocks() as app:
    gr.HTML(tag("div", 'class="mission-ticker-wrap"', tag("div", 'class="mission-ticker-text"', "✨ CLAIM YOUR VOICE — Built on UN Sustainable Development Goal 5 (Gender Equality): Empowering Women in STEM, Leadership & Personal Agency • Inspired by Courage & Unbroken Histories ✨")))

    with gr.Row():
        gr.Markdown("# ✨ CLAIM YOUR VOICE (UN SDG 5)\n### The Unbroken Tapestry • Live Wikipedia Pioneers • Aria AI Counselor")
        quick_exit_btn = gr.Button("⚛️ STEM (Explore your strength)", variant="stop", scale=0)

    with gr.Column(visible=False) as decoy_screen:
        decoy_html = gr.HTML(build_stem_decoy_html())

    with gr.Column(visible=True) as main_app_screen:
        with gr.Tabs():
            with gr.Tab("🧶 The Unbroken Tapestry"):
                tapestry_stage = gr.HTML(render_tapestry_stage())
                hidden_door_btn = gr.Button("Toggle Doors", elem_id="door-toggle-btn")
                with gr.Group(visible=False) as loom_group:
                    voice_box = gr.Textbox(label="Enter Your Voice / SDG 5 Pledge", placeholder="Write your story, boundary, or dream to receive your Advocate Certificate...")
                    author_box = gr.Textbox(label="Your Name or Title", placeholder="e.g., Khadija • Future Physicist & Engineer")
                    weave_button = gr.Button("🧵 Weave Golden Thread & Generate Certificate", variant="primary")
                cert_display = gr.HTML(visible=False)
                cert_file = gr.File(label="📥 Download Your SDG 5 Advocate Certificate", visible=False)
                wall_view = gr.HTML(render_wall())
                hidden_door_btn.click(toggle_doors, outputs=[tapestry_stage, loom_group])
                weave_button.click(weave_voice, inputs=[voice_box, author_box], outputs=[tapestry_stage, wall_view, cert_display, cert_file, voice_box, author_box])

            with gr.Tab("🌐 Wikipedia Pioneer Search"):
                with gr.Row():
                    gr.Image(value=GIF_WIKI_1, show_label=False, height=210, interactive=False)
                    gr.Image(value=GIF_WIKI_2, show_label=False, height=210, interactive=False)
                with gr.Row():
                    wiki_input = gr.Textbox(label="Search Women Pioneers on Wikipedia", placeholder="Search any woman in STEM, Business, or History...", scale=4)
                    wiki_button = gr.Button("🔍 Search", variant="primary", scale=1)
                gr.Examples(examples=["Begum Rokeya", "Katherine Johnson", "Ada Lovelace", "Marie Curie", "Indra Nooyi"], inputs=wiki_input, label="✨ 1-Click Inspiring Pioneers")
                wiki_output = gr.HTML(tag("div", 'style="padding:10px;color:#ffeaa7;text-align:center;font-style:italic;"', "✨ Aim true — search any woman who changed STEM, business, or history ✨"))
                wiki_button.click(search_wikipedia, inputs=wiki_input, outputs=wiki_output)
                wiki_input.submit(search_wikipedia, inputs=wiki_input, outputs=wiki_output)

            with gr.Tab("💬 Aria AI Counselor & Helplines"):
                with gr.Row():
                    with gr.Column(scale=2):
                        chatbot = gr.Chatbot(value=[{"role":"assistant","content":"Hi! I'm Aria (powered by Groq AI). Tell me anything you're navigating—family expectations, self-doubt in STEM, workplace bias, or a serious safety emergency."}], height=340)
                        with gr.Row():
                            msg_box = gr.Textbox(label="Your Message", placeholder="Talk to Aria...", scale=4)
                            send_button = gr.Button("⚡ Send", variant="primary", scale=1)
                    with gr.Column(scale=1):
                        gr.Image(value=GIF_ARIA, show_label=False, height=280, interactive=False)
                        gr.HTML(tag("div", 'style="color:#ffeaa7;text-align:center;font-style:italic;font-size:13px;"', "✨ Speak your truth — Aria is listening ✨"))
                send_button.click(chat_with_aria, inputs=[msg_box, chatbot], outputs=[chatbot, msg_box])
                msg_box.submit(chat_with_aria, inputs=[msg_box, chatbot], outputs=[chatbot, msg_box])

            with gr.Tab("🛡️ BD Legal Rights & Helplines"):
                gr.Image(value=GIF_RIGHTS, show_label=False, height=230, interactive=False)
                gr.HTML(tag("div", 'style="background:#162133;border:1px solid #f3c65f;border-radius:12px;padding:18px;color:#ffffff;font-family:sans-serif;"',
                    tag("h3", 'style="color:#ffd700;margin-top:0;"', "🇧🇩 Essential Rights & Emergency Support (Bangladesh)") +
                    tag("ul", 'style="color:#ffffff !important;font-size:14px;line-height:1.8;"',
tag("li", "", tag("b", 'style="color:#ffd700;"', "109") + " — Women & Children Helpline (" + tag("a", 'href="tel:109" style="color:#ff6b81;"', "Tap to Call") + ")") +
tag("li", "", tag("b", 'style="color:#ffd700;"', "999") + " — National Emergency (" + tag("a", 'href="tel:999" style="color:#ff6b81;"', "Tap to Call") + ")") +
tag("li", "", tag("b", 'style="color:#ffd700;"', "01320-000888") + " — Police Cyber Support for Women (" + tag("a", 'href="tel:01320000888" style="color:#ff6b81;"', "Tap to Call") + ")") +
tag("li", "", tag("b", 'style="color:#ffd700;"', "Child Marriage Restraint Act 2017:") + " Legal minimum marriage age is 18 for women.") +
tag("li", "", tag("b", 'style="color:#ffd700;"', "Bangladesh Labour Act (Sec. 345):") + " Guarantees equal wages for equal work regardless of gender.") +
tag("li", "", tag("b", 'style="color:#ffd700;"', "Free Legal Aid:") + " " + tag("a", 'href="https://blast.org.bd" target="_blank" style="color:#4ecdc4;"', "BLAST Legal Aid") + " • " + tag("a", 'href="https://askbd.org" target="_blank" style="color:#4ecdc4;"', "Ain o Salish Kendra (ASK)"))
)
))
    quick_exit_btn.click(toggle_quick_exit, outputs=[main_app_screen, decoy_screen, quick_exit_btn, decoy_html])
    app.load(None, None, None, js="()=>{document.addEventListener('click',(e)=>{if(e.target.closest('#tapestry-box')){const btn=document.querySelector('#door-toggle-btn button')||document.getElementById('door-toggle-btn');if(btn)btn.click();}});}")


CUSTOM_CSS += """
div[data-testid="image"], .image-container {
  position: relative !important;
  overflow: hidden !important;
  background: radial-gradient(circle at center, #1f1635 0%, #0b0f19 100%) !important;
  border: 2px solid #f3c65f !important;
  border-radius: 16px !important;
  box-shadow: 0 8px 25px rgba(0,0,0,0.6) !important;
  padding: 8px !important;
}
div[data-testid="image"] img {
  position: relative !important;
  z-index: 3 !important;
  border-radius: 12px !important;
  border: 1px solid rgba(255,215,0,0.6) !important;
}
div[data-testid="image"] button { display: none !important; }
.eq-side {
  position: absolute; top: 50%; transform: translateY(-50%);
  font-family: 'Courier New', monospace; font-weight: bold; font-size: 13px;
  line-height: 2.2; pointer-events: none; z-index: 2; white-space: pre-line;
}
"""




with app:
    app.load(None, None, None, js="""() => {
      setInterval(() => {
        document.querySelectorAll('img').forEach(img => {
          const outer = img.closest('div[data-testid="image"]') || (img.parentElement && img.parentElement.parentElement);
          if (!outer || outer.querySelector('.eq-side')) return;
          if (outer.clientWidth < 460 || img.clientWidth < 120) return;

          const sideGap = Math.floor((outer.clientWidth - img.clientWidth) / 2) - 14;
          if (sideGap < 65) return;

          outer.style.position = 'relative';
          outer.style.overflow = 'hidden';
          img.style.position = 'relative';
          img.style.zIndex = '10';

          const left = document.createElement('div');
          left.className = 'eq-side';
          left.style.cssText = `position:absolute;left:12px;top:50%;width:${sideGap}px;transform:translateY(-50%) rotate(-4deg);font-family:monospace;font-weight:bold;font-size:12px;line-height:2.2;pointer-events:none;z-index:2;overflow:hidden;white-space:nowrap;`;
          left.innerHTML = '<span style="color:#ffd700;">iℏ ∂Ψ/∂t = ĤΨ</span><br><span style="color:#4ecdc4;">e^(iπ) + 1 = 0</span><br><span style="color:#ff6b81;">Δx · Δp ≥ ℏ/2</span><br><span style="color:#a29bfe;">E = mc²</span>';

          const right = document.createElement('div');
          right.className = 'eq-side';
          right.style.cssText = `position:absolute;right:12px;top:50%;width:${sideGap}px;text-align:right;transform:translateY(-50%) rotate(4deg);font-family:monospace;font-weight:bold;font-size:12px;line-height:2.2;pointer-events:none;z-index:2;overflow:hidden;white-space:nowrap;`;
          right.innerHTML = '<span style="color:#55efc4;">∇ · E = ρ/ε₀</span><br><span style="color:#ffeaa7;">[x̂, p̂] = iℏ</span><br><span style="color:#fd79a8;">∫ e^(-x²) dx = √π</span><br><span style="color:#74b9ff;">ds² = -c²dt² + dr²</span>';

          outer.appendChild(left);
          outer.appendChild(right);
        });
      }, 800);
    }""")

app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 10000)),
    css=CUSTOM_CSS,
)

