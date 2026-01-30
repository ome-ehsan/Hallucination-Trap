import gradio as gr
from backend import HallucinationTrap

# --- RESEARCH CONFIGURATION ---
trap = HallucinationTrap()

# --- THEME CONFIGURATION ---
# We define a custom theme to override Gradio's defaults aggressively
theme = gr.themes.Soft(
    primary_hue="emerald",
    neutral_hue="slate",
    radius_size="lg",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui"],
).set(
    body_background_fill="#09090b",
    block_background_fill="#18181b",
    block_border_color="#27272a",
    input_background_fill="#27272a",
    button_primary_background_fill="#10b981",
)

# --- ADVANCED CSS ---
# This serves as the "Frontend" layer
slick_css = """
/* GENERAL SETTINGS */
body, .gradio-container { background-color: #050505 !important; }

/* HIDE STANDARD ELEMENTS */
footer { display: none !important; }

/* HERO HEADER STYLES */
.hero-container {
    text-align: center;
    padding: 40px 0;
    background: radial-gradient(circle at center, #1a2e26 0%, #050505 70%);
    border-bottom: 1px solid #222;
    margin-bottom: 20px;
}
.hero-title {
    font-size: 2.5rem;
    font-weight: 800;
    background: -webkit-linear-gradient(45deg, #10b981, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 10px;
}
.live-indicator {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.8rem;
    color: #10b981;
    background: rgba(16, 185, 129, 0.1);
    padding: 4px 12px;
    border-radius: 99px;
    border: 1px solid rgba(16, 185, 129, 0.2);
}
.pulse-dot {
    width: 8px; height: 8px; background: #10b981; border-radius: 50%;
    animation: pulse 2s infinite;
}

/* ANIMATIONS */
@keyframes pulse { 0% { opacity: 1; box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); } 70% { opacity: 0; box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); } 100% { opacity: 0; } }
@keyframes slideUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

/* RESULT CARD STYLING */
.response-card {
    background: rgba(30, 30, 35, 0.6);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 2rem;
    margin-top: 20px;
    animation: slideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1);
    color: #e4e4e7;
    position: relative;
    overflow: hidden;
}

/* STATUS VARIANTS */
.status-STABLE { border-left: 4px solid #10b981; box-shadow: -10px 0 30px -15px rgba(16, 185, 129, 0.3); }
.status-UNCERTAIN { border-left: 4px solid #f59e0b; box-shadow: -10px 0 30px -15px rgba(245, 158, 11, 0.3); }
.status-UNSTABLE { border-left: 4px solid #ef4444; box-shadow: -10px 0 30px -15px rgba(239, 68, 68, 0.3); }

/* METADATA PILLS */
.meta-pill {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 14px; border-radius: 8px;
    font-size: 0.75rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;
    margin-bottom: 16px;
}
.pill-STABLE { background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.2); }
.pill-UNCERTAIN { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.2); }
.pill-UNSTABLE { background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.2); }

/* REASONING DROPDOWN */
.friction-layer {
    margin-top: 20px; padding: 16px;
    background: #121214; border-radius: 8px; border: 1px dashed #333;
    font-size: 0.9rem; color: #a1a1aa;
    transition: all 0.2s ease;
}
.friction-layer:hover { border-color: #555; color: #d4d4d8; }

/* INPUT BAR OVERRIDE */
.custom-input textarea {
    background-color: #18181b !important;
    border: 1px solid #3f3f46 !important;
    font-size: 16px !important;
    transition: border-color 0.2s;
}
.custom-input textarea:focus {
    border-color: #10b981 !important;
    box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2) !important;
}
"""

def process(prompt):
    if not prompt.strip(): 
        return "", ""
    
    res = trap.analyze_prompt(prompt)
    
    # Define Icons based on status
    icons = {
        "STABLE": """<svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>""",
        "UNCERTAIN": """<svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>""",
        "UNSTABLE": """<svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>"""
    }
    
    icon = icons.get(res['status'], "")
    
    # HTML Card Construction
    html = f"""
    <div class="response-card status-{res['status']}">
        <div class="meta-pill pill-{res['status']}">
            {icon}
            <span>{res['status']}</span>
            <span style="opacity: 0.5;">|</span>
            <span>FRICTION SCORE: {res['instability_score']:.2f}</span>
        </div>
        
        <div style="font-size: 1.15rem; line-height: 1.7; font-weight: 400;">
            {res['text']}
        </div>
        
        <div class="friction-layer">
            <div style="font-size: 0.75rem; text-transform: uppercase; color: #666; margin-bottom: 4px; letter-spacing: 1px;">Security Reasoning</div>
            {res['reasoning']}
        </div>
    </div>
    """
    
    # Debug Console Styling
    debug_html = "<div style='color: #71717a; font-family: monospace; font-size: 0.85rem;'>"
    for i, s in enumerate(res['streams']):
        debug_html += f"""
        <div style="margin-bottom: 12px;">
            <span style="color: #52525b;">Stream 0{i+1} //</span>
            <span style="color: #a1a1aa;">{s}</span>
        </div>"""
    debug_html += "</div>"

    return html, debug_html

# --- UI LAYOUT ---
with gr.Blocks(css=slick_css, theme=theme, title="Hallucination Trap") as demo:
    
    # 1. Hero Header (HTML)
    gr.HTML("""
        <div class="hero-container">
            <div class="hero-title">HALLUCINATION TRAP</div>
            <div class="live-indicator"><div class="pulse-dot"></div> SYSTEM ONLINE // v2.0</div>
        </div>
    """)

    # 2. Main Interface
    with gr.Column(elem_classes="main-container"):
        
        # Output Area (Top-heavy design often looks better for chat-like interfaces, 
        # but let's stick to Input -> Output flow as it is more intuitive for tools)
        
        # Input Section
        with gr.Row(equal_height=True):
            inp = gr.Textbox(
                placeholder="Enter prompt for stability analysis...",
                show_label=False,
                lines=1,
                max_lines=1,
                container=False, # Removes the default box wrapper
                scale=5,
                autofocus=True,
                elem_classes="custom-input" # Targets CSS
            )
            btn = gr.Button(
                "ANALYZE", 
                variant="primary", 
                scale=1, 
                size="lg",
                icon=None
            )

        # Result Section
        out = gr.HTML(label=None)

        # Footer / Debug
        with gr.Accordion("Show Telemetry & Stream Data", open=False):
            debug_view = gr.HTML()

    # --- EVENT BINDINGS ---
    inp.submit(process, inp, [out, debug_view])
    btn.click(process, inp, [out, debug_view])

if __name__ == "__main__":
    demo.launch()