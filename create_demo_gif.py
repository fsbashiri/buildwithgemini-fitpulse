import os
from PIL import Image, ImageDraw, ImageFont

os.makedirs("assets", exist_ok=True)

width, height = 720, 360
frames = []

slides = [
    ("FitPulse — Personal Workout & Health Coach", "AI-Powered Conversational Fitness Assistant", "#1e1e2e", "#cba6f7"),
    ("User Input", "'Design a 4-day hypertrophy plan considering my shoulder injury'", "#181825", "#89b4fa"),
    ("Memory & RAG Retrieval", "Reading Firestore user profile & Vertex AI RAG knowledge...", "#1e1e2e", "#a6e3a1"),
    ("Sandbox Math Execution", "AgentEngineSandboxCodeExecutor calculating 1RM, TDEE, & Macros...", "#181825", "#f9e2af"),
    ("A2UI Card & Visual Generation", "Rendering interactive A2UI workout cards & form illustrations...", "#1e1e2e", "#f38ba8"),
    ("FitPulse Plan Ready", "Personalized, safe, and adaptive workout delivered!", "#181825", "#a6e3a1"),
]

for title, subtitle, bg_color, text_color in slides:
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    # Draw header bar
    draw.rectangle([0, 0, width, 50], fill="#313244")
    draw.text((20, 15), "FitPulse AI Demo", fill="#cdd6f4")
    
    # Draw main text
    draw.text((40, 120), title, fill=text_color)
    draw.text((40, 180), subtitle, fill="#cdd6f4")
    
    # Draw footer badge
    draw.rectangle([40, 270, width - 40, 310], outline=text_color, width=2)
    draw.text((60, 282), "Google Cloud Agent Runtime + Vertex AI + Firestore", fill="#bac2de")
    
    frames.append(img)

# Save as optimized looping GIF
frames[0].save(
    "assets/demo.gif",
    save_all=True,
    append_images=frames[1:],
    duration=1800,  # 1.8 seconds per frame
    loop=0,
    optimize=True
)
print("Created assets/demo.gif successfully!")
