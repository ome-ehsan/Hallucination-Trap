import reflex as rx
import asyncio
from backend import HallucinationTrap
from typing import List

# --- INIT ---
trap = HallucinationTrap()

# --- DATA MODELS ---
class TextSegment(rx.Base):
    text: str
    score: float

class ChatMessage(rx.Base):
    role: str
    segments: List[TextSegment]
    streams: List[str] = []

# --- STATE ---
class State(rx.State):
    sidebar_open: bool = True
    experiment_mode: bool = False 
    current_prompt: str = ""
    chat_history: List[ChatMessage] = [] 
    is_processing: bool = False

    async def handle_submit(self):
        if not self.current_prompt.strip():
            return
        
        prompt = self.current_prompt
        self.current_prompt = ""
        self.is_processing = True
        
        # Add user message
        self.chat_history.append(
            ChatMessage(
                role="user", 
                segments=[TextSegment(text=prompt, score=0.0)],
                streams=[]
            )
        )
        yield

        # Run backend
        result = await asyncio.to_thread(trap.analyze_granular, prompt)
        
        # Convert to Reflex objects
        new_segments = [
            TextSegment(text=s["text"], score=s["score"]) 
            for s in result["segments"]
        ]

        # Add AI response
        self.chat_history.append(
            ChatMessage(
                role="assistant",
                segments=new_segments,
                streams=result["full_streams"]
            )
        )
        
        self.is_processing = False

    def toggle_mode(self):
        self.experiment_mode = not self.experiment_mode

# --- COMPONENTS ---

def render_segment(segment: TextSegment):
    """Renders a single text segment with color coding"""
    score = segment.score
    text_content = segment.text + " "
    
    # Use rx.cond for ALL conditionals with State vars
    return rx.cond(
        State.experiment_mode,
        # EXPERIMENT MODE - with color coding
        rx.cond(
            score > 0.6,
            # Red - Hallucination
            rx.text(
                text_content,
                as_="span",
                color="#ff4d4d",
                font_weight="600",
                text_decoration="underline",
                text_decoration_color="#ff4d4d",
                display="inline",
                transition="all 0.2s ease",
                _hover={"background": "rgba(255, 77, 77, 0.1)", "border_radius": "4px"}
            ),
            rx.cond(
                score > 0.3,
                # Yellow - Uncertain
                rx.text(
                    text_content,
                    as_="span",
                    color="#ffd700",
                    font_weight="500",
                    display="inline",
                    transition="all 0.2s ease",
                    _hover={"background": "rgba(255, 215, 0, 0.1)", "border_radius": "4px"}
                ),
                # Green - Stable
                rx.text(
                    text_content,
                    as_="span",
                    color="#00e676",
                    display="inline",
                    transition="all 0.2s ease"
                )
            )
        ),
        # NORMAL MODE - no highlighting
        rx.text(
            text_content,
            as_="span",
            color="#ececf1",
            display="inline"
        )
    )

def message_bubble(msg: ChatMessage):
    """Renders a single message bubble"""
    is_user = msg.role == "user"
    
    return rx.box(
        rx.hstack(
            # Avatar
            rx.box(
                rx.text(
                    rx.cond(is_user, "U", "AI"),
                    font_weight="bold",
                    font_size="14px",
                    color="white"
                ),
                width="32px",
                height="32px",
                border_radius="50%",
                background=rx.cond(is_user, "#555", "#00897b"),
                display="flex",
                align_items="center",
                justify_content="center",
                flex_shrink="0"
            ),
            
            # Message content
            rx.vstack(
                rx.text(
                    rx.cond(is_user, "You", "AI Assistant"), 
                    font_weight="600", 
                    font_size="14px", 
                    color="#b0b0b0",
                    margin_bottom="6px"
                ),
                rx.box(
                    rx.foreach(msg.segments, render_segment),
                    line_height="1.7",
                    font_size="15px",
                    color="#ececf1"
                ),
                align_items="start",
                spacing="1",
                width="100%"
            ),
            align_items="start",
            spacing="3",
            width="100%"
        ),
        padding="20px",
        width="100%",
        border_bottom="1px solid rgba(255,255,255,0.06)"
    )

def sidebar():
    """Left sidebar with controls"""
    return rx.box(
        rx.vstack(
            # Header
            rx.heading(
                "Hallucination Trap",
                size="6",
                color="white",
                margin_bottom="8px"
            ),
            rx.text(
                "Research Preview",
                font_size="12px",
                color="#666",
                margin_bottom="30px"
            ),
            
            # Controls
            rx.vstack(
                rx.text(
                    "Experimental Controls",
                    font_size="13px",
                    color="#888",
                    font_weight="600",
                    margin_bottom="12px"
                ),
                rx.box(
                    rx.hstack(
                        rx.vstack(
                            rx.text("Visual Friction", color="white", font_size="14px", font_weight="500"),
                            rx.text("Highlight uncertain text", color="#666", font_size="12px"),
                            align_items="start",
                            spacing="1"
                        ),
                        rx.switch(
                            checked=State.experiment_mode, 
                            on_change=State.toggle_mode,
                            size="2"
                        ),
                        justify="between",
                        align_items="center",
                        width="100%"
                    ),
                    padding="16px",
                    background="rgba(255,255,255,0.03)",
                    border="1px solid rgba(255,255,255,0.06)",
                    border_radius="10px",
                    _hover={"background": "rgba(255,255,255,0.05)"},
                    transition="all 0.2s"
                ),
                width="100%",
                spacing="2"
            ),
            
            rx.spacer(),
            
            # Footer
            rx.text(
                "v2.3 Type-Safe Build",
                font_size="11px",
                color="#444"
            ),
            
            height="100vh",
            spacing="4",
            padding="24px",
            width="280px"
        ),
        height="100vh",
        background="#1a1a1a",
        border_right="1px solid #2a2a2a",
        position="sticky",
        top="0"
    )

def chat_area():
    """Main chat area"""
    return rx.box(
        rx.vstack(
            # Messages area
            rx.box(
                rx.cond(
                    State.chat_history.length() == 0,
                    # Empty state
                    rx.center(
                        rx.vstack(
                            rx.box(
                                "🧠",
                                font_size="64px",
                                margin_bottom="16px"
                            ),
                            rx.heading(
                                "Test AI Confidence",
                                size="8",
                                color="white",
                                margin_bottom="8px"
                            ),
                            rx.text(
                                "Enable Visual Friction mode to see hallucination detection in action.",
                                color="#666",
                                font_size="15px",
                                text_align="center",
                                max_width="400px"
                            ),
                            spacing="2",
                            align_items="center"
                        ),
                        height="100%",
                        width="100%"
                    ),
                    # Messages list
                    rx.vstack(
                        rx.foreach(State.chat_history, message_bubble),
                        width="100%",
                        spacing="0"
                    )
                ),
                flex="1",
                overflow_y="auto",
                width="100%",
                padding_bottom="100px"
            ),
            
            # Input area (fixed at bottom)
            rx.box(
                rx.vstack(
                    # Processing indicator
                    rx.cond(
                        State.is_processing,
                        rx.hstack(
                            rx.spinner(size="1", color="#00897b"),
                            rx.text(
                                "Analyzing response confidence...",
                                font_size="13px",
                                color="#00897b"
                            ),
                            spacing="2",
                            margin_bottom="12px"
                        ),
                        rx.box(height="0px")
                    ),
                    
                    # Input form
                    rx.form(
                        rx.hstack(
                            rx.input(
                                placeholder="Message Hallucination Trap...",
                                value=State.current_prompt,
                                on_change=State.set_current_prompt,
                                background="#2a2a2a",
                                border="1px solid #3a3a3a",
                                color="white",
                                padding="14px 16px",
                                border_radius="12px",
                                font_size="15px",
                                flex="1",
                                _focus={
                                    "outline": "none",
                                    "border_color": "#00897b",
                                    "box_shadow": "0 0 0 2px rgba(0, 137, 123, 0.1)"
                                }
                            ),
                            rx.button(
                                "→",
                                type="submit",
                                background="#00897b",
                                color="white",
                                padding="14px 20px",
                                border_radius="12px",
                                font_size="20px",
                                font_weight="bold",
                                cursor="pointer",
                                border="none",
                                _hover={"background": "#00695c"},
                                transition="all 0.2s"
                            ),
                            spacing="3",
                            width="100%"
                        ),
                        on_submit=State.handle_submit,
                        width="100%"
                    ),
                    
                    # Footer text
                    rx.text(
                        "Research Preview. Hallucinations are simulated via adversarial generation.",
                        font_size="12px",
                        color="#555",
                        text_align="center",
                        margin_top="12px"
                    ),
                    
                    width="100%",
                    max_width="800px",
                    spacing="0"
                ),
                position="fixed",
                bottom="0",
                left="280px",
                right="0",
                padding="20px 40px 24px 40px",
                background="linear-gradient(to top, #212121 70%, transparent)",
                backdrop_filter="blur(10px)"
            ),
            
            height="100vh",
            width="100%",
            spacing="0",
            position="relative"
        ),
        flex="1",
        height="100vh",
        background="#212121",
        overflow="hidden"
    )

def index():
    """Main layout"""
    return rx.hstack(
        sidebar(),
        chat_area(),
        spacing="0",
        width="100vw",
        height="100vh",
        overflow="hidden"
    )

# --- APP ---
app = rx.App()
app.add_page(index)