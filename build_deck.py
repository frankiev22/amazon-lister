"""Build the Amazon Inventory Lister presentation deck."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Colors
BG = RGBColor(0x0F, 0x11, 0x17)
SURFACE = RGBColor(0x1A, 0x1D, 0x27)
ACCENT = RGBColor(0x3B, 0x82, 0xF6)
GREEN = RGBColor(0x22, 0xC5, 0x5E)
RED = RGBColor(0xEF, 0x44, 0x44)
YELLOW = RGBColor(0xF5, 0x9E, 0x0B)
WHITE = RGBColor(0xE4, 0xE7, 0xF0)
DIM = RGBColor(0x6B, 0x72, 0x80)
LIGHT = RGBColor(0xB4, 0xB9, 0xC9)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def add_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG


def add_text(slide, left, top, width, height, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.alignment = align
    return tf


def add_bullet_list(slide, left, top, width, height, items, size=16, color=LIGHT):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_after = Pt(8)
        p.space_before = Pt(4)

        # Support colored prefix
        if isinstance(item, tuple):
            run1 = p.add_run()
            run1.text = item[0]
            run1.font.size = Pt(size)
            run1.font.color.rgb = item[1]
            run1.font.bold = True
            run2 = p.add_run()
            run2.text = item[2]
            run2.font.size = Pt(size)
            run2.font.color.rgb = color
        else:
            run = p.add_run()
            run.text = f"  {item}"
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return tf


def add_card(slide, left, top, width, height, title, body_lines, title_color=ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = SURFACE
    shape.line.fill.background()
    shape.shadow.inherit = False

    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.3)
    tf.margin_right = Inches(0.3)
    tf.margin_top = Inches(0.25)

    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(16)
    p.font.color.rgb = title_color
    p.font.bold = True
    p.space_after = Pt(12)

    for line in body_lines:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        if isinstance(line, tuple):
            run = p.add_run()
            run.text = line[0]
            run.font.size = Pt(13)
            run.font.color.rgb = line[1]
            run.font.bold = line[2] if len(line) > 2 else False
        else:
            run = p.add_run()
            run.text = line
            run.font.size = Pt(13)
            run.font.color.rgb = LIGHT


# ============================================================
# SLIDE 1: Title
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 1, 1.8, 11.3, 1.2, "Amazon Inventory Lister", size=44, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1, 3.0, 11.3, 0.8, "Automate your distributor inventory \u2192 Amazon listings pipeline", size=22, color=DIM, align=PP_ALIGN.CENTER)
add_text(slide, 1, 4.2, 11.3, 0.6, "Upload  \u2192  Match ASINs  \u2192  Smart Pricing  \u2192  List", size=20, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)

# ============================================================
# SLIDE 2: The Problem
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "The Problem", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Every distributor order requires hours of manual work", size=18, color=DIM)

add_bullet_list(slide, 0.8, 2.0, 5.5, 4.5, [
    "Look up every UPC on Amazon to find the ASIN",
    "Check the current Buy Box price",
    "Figure out if the Buy Box is FBA or FBM",
    "Calculate Amazon fees (referral + FBA)",
    "Determine if there's enough profit margin",
    "Check if you already sell this product",
    "Manually add the listing if it's worth it",
], size=16)

add_card(slide, 7.0, 2.0, 5.5, 3.8, "Time Cost", [
    ("100 products = 3-4 hours of manual work", YELLOW, True),
    "",
    "Per product: ~2 min to search, check pricing,",
    "calculate fees, and decide whether to list.",
    "",
    "That's time not spent on sourcing, negotiating,",
    "or growing the business.",
], title_color=RED)

# ============================================================
# SLIDE 3: The Solution
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "The Solution", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Upload your distributor file \u2192 Get a complete analysis in minutes", size=18, color=DIM)

cards = [
    ("1. Upload", ["Drop a CSV or Excel file from", "any distributor. Smart column", "detection handles any format."], ACCENT),
    ("2. Match", ["Every UPC is matched to an", "Amazon ASIN automatically", "via the SP-API."], ACCENT),
    ("3. Analyze", ["Pulls Buy Box, FBA/FBM offers,", "historical pricing, sales rank,", "and alerts from 3 data sources."], ACCENT),
    ("4. Price", ["Smart pricing engine applies", "rules based on Buy Box status,", "FBA competition, and history."], GREEN),
    ("5. List", ["One-click add to inventory or", "download a flat file for", "Seller Central bulk upload."], GREEN),
]

for i, (title, lines, color) in enumerate(cards):
    x = 0.5 + i * 2.5
    add_card(slide, x, 2.2, 2.3, 3.5, title, [(l, LIGHT, False) for l in lines], title_color=color)

add_card(slide, 3.5, 6.0, 6.3, 1.0, "", [
    ("1,000 products analyzed in under 60 seconds", GREEN, True),
], title_color=GREEN)

# ============================================================
# SLIDE 4: Smart Pricing Rules
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Smart Pricing Engine", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Automatically determines the optimal listing price based on market conditions", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 3.8, 4.0, "Rule 1: FBA Buy Box", [
    ("Condition:", ACCENT, True),
    "Buy Box winner is an FBA seller",
    "",
    ("Action:", GREEN, True),
    "Match the Buy Box price",
    "",
    ("Why:", DIM, False),
    "Competing at Buy Box price gives",
    "you the best rotation chance.",
], title_color=GREEN)

add_card(slide, 4.7, 2.0, 3.8, 4.0, "Rule 2: FBM Buy Box", [
    ("Condition:", ACCENT, True),
    "Buy Box winner is NOT FBA",
    "",
    ("Action:", GREEN, True),
    "Price $0.01 below lowest FBA offer",
    "",
    ("Why:", DIM, False),
    "Amazon favors FBA for Buy Box.",
    "Undercut FBA = likely win the Box.",
], title_color=YELLOW)

add_card(slide, 8.9, 2.0, 3.8, 4.0, "Rule 3: No Buy Box", [
    ("Condition:", ACCENT, True),
    "No active Buy Box on the listing",
    "",
    ("Action:", GREEN, True),
    "Use 90-day avg price from Keepa",
    "",
    ("Why:", DIM, False),
    "Historical data gives a proven price",
    "point. Flagged for manual review.",
], title_color=RED)

add_text(slide, 0.8, 6.3, 11.7, 0.5, "All pricing rules are in one file (pricing_engine.py) \u2014 easy to adjust thresholds, add rules, or change logic", size=14, color=DIM, align=PP_ALIGN.CENTER)

# ============================================================
# SLIDE 5: Data Sources
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Three Data Sources, One View", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Each API provides different intelligence \u2014 combined, you see the full picture", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 3.8, 4.5, "Amazon SP-API", [
    ("What it provides:", ACCENT, True),
    "\u2022 UPC \u2192 ASIN matching",
    "\u2022 Current Buy Box price",
    "\u2022 Your existing inventory",
    "\u2022 Add/manage listings",
    "",
    ("Cost: Free", GREEN, True),
    "(with Seller Central account)",
], title_color=ACCENT)

add_card(slide, 4.7, 2.0, 3.8, 4.5, "Keepa", [
    ("What it provides:", ACCENT, True),
    "\u2022 90-day price history & averages",
    "\u2022 Sales rank trends over time",
    "\u2022 Estimated monthly sales",
    "\u2022 Buy Box winner history",
    "",
    ("Cost: ~$20/month", YELLOW, True),
    "(API subscription)",
], title_color=GREEN)

add_card(slide, 8.9, 2.0, 3.8, 4.5, "SellerAmp SAS", [
    ("What it provides:", ACCENT, True),
    "\u2022 FBA vs FBM offer breakdown",
    "\u2022 Lowest FBA seller + price",
    "\u2022 Lowest FBM seller + price",
    "\u2022 Hazmat / IP / restriction alerts",
    "",
    ("Cost: Included with SAS sub", YELLOW, True),
], title_color=YELLOW)

# ============================================================
# SLIDE 6: Results Deep Dive
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "What You See in Results", size=32, color=WHITE, bold=True)

# Left side - main columns
add_card(slide, 0.5, 1.5, 6.0, 5.5, "Results Table Columns", [
    ("Rec. Price", GREEN, True), "  \u2192 Smart-calculated listing price",
    ("Buy Box", ACCENT, True), "  \u2192 Current price + FBA/FBM badge",
    ("Low FBA", ACCENT, True), "  \u2192 Your real competition's price",
    ("Fees", DIM, False), "  \u2192 Referral (15%) + FBA (12%)",
    ("Profit", GREEN, True), "  \u2192 Revenue minus cost minus fees",
    ("Margin", GREEN, True), "  \u2192 Profit as % of selling price",
    ("Sales/mo", ACCENT, True), "  \u2192 Estimated monthly units sold",
    ("Strategy", YELLOW, True), "  \u2192 Which pricing rule was applied",
    ("Flags", RED, True), "  \u2192 Warnings that need attention",
])

# Right side - expandable detail
add_card(slide, 6.8, 1.5, 5.8, 5.5, "Click Any Row to Expand", [
    ("Buy Box Detail", ACCENT, True),
    "  Current price, winner name, FBA/FBM, 90d avg",
    "",
    ("Offer Breakdown", ACCENT, True),
    "  Lowest FBA + seller, lowest FBM + seller,",
    "  FBA/FBM seller counts, 90d FBA average",
    "",
    ("Sales & Rank", ACCENT, True),
    "  Current rank, 90d avg rank, rank drops,",
    "  estimated monthly sales",
    "",
    ("Pricing Decision", GREEN, True),
    "  Exactly which rule fired and why,",
    "  recommended price, fee breakdown, flags",
])

# ============================================================
# SLIDE 7: Alerts & Safety
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Built-In Alerts & Safety", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "The tool flags products that need manual attention before listing", size=18, color=DIM)

alerts = [
    ("No Buy Box", "No active Buy Box on the listing. Price based on 90-day historical average.", YELLOW),
    ("BB is FBM", "Buy Box winner is merchant-fulfilled. Tool undercuts the lowest FBA offer.", ACCENT),
    ("HAZMAT", "Product flagged as hazardous material. May require special approval to sell.", RED),
    ("IP Risk", "Intellectual property complaints reported. Risk of listing removal.", RED),
    ("Restricted", "Category or brand may require approval. Check before listing.", RED),
    ("No FBA Offers", "No FBA sellers currently. You'd be the only FBA option \u2014 potential advantage.", YELLOW),
]

for i, (title, desc, color) in enumerate(alerts):
    row = i // 2
    col = i % 2
    x = 0.5 + col * 6.3
    y = 2.0 + row * 1.6
    add_card(slide, x, y, 6.0, 1.4, title, [(desc, LIGHT, False)], title_color=color)

# ============================================================
# SLIDE 8: Fully Customizable
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Fully Customizable", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "You own the code. Every part can be modified \u2014 no vendor lock-in, no subscriptions for the tool itself.", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 5.8, 4.8, "Change Anything", [
    ("\u2022 Pricing rules", ACCENT, True), "  (undercut amount, min profit, etc.)",
    ("\u2022 Fee calculations", ACCENT, True), "  (adjust referral %, FBA %, add shipping)",
    ("\u2022 Column names", ACCENT, True), "  (support new distributor formats)",
    ("\u2022 UI and layout", ACCENT, True), "  (add columns, change colors, reorder)",
    ("\u2022 New data sources", ACCENT, True), "  (add any API that has product data)",
    ("\u2022 Export formats", ACCENT, True), "  (flat file, Google Sheets, email, etc.)",
])

add_card(slide, 6.8, 2.0, 5.8, 4.8, "How to Make Changes", [
    ("Use Claude Code (AI coding tool):", ACCENT, True),
    "",
    "1. Open the project folder in terminal",
    '2. Run: claude',
    '3. Say: "Read CLAUDE.md"',
    "4. Describe what you want in plain English",
    "",
    ("Example prompts:", GREEN, True),
    '"Change the FBA undercut to $0.05"',
    '"Add a minimum $3 profit filter"',
    '"Email me when margin > 30%"',
])

# ============================================================
# SLIDE 9: Roadmap
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "What's Next", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Features that can be added as the business grows", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 3.8, 2.2, "Auto-Repricer", [
    "Automatically adjust your prices",
    "when competitors change theirs.",
    "Stay competitive 24/7.",
], title_color=GREEN)

add_card(slide, 4.7, 2.0, 3.8, 2.2, "Profit Alerts", [
    "Get notified instantly when a new",
    "distributor list has high-margin",
    "items worth listing.",
], title_color=GREEN)

add_card(slide, 8.9, 2.0, 3.8, 2.2, "Multi-Distributor", [
    "Compare the same product across",
    "multiple distributors to find the",
    "best wholesale price.",
], title_color=ACCENT)

add_card(slide, 0.5, 4.5, 3.8, 2.2, "ROI Calculator", [
    "Factor in shipping, storage fees,",
    "and estimated time to sell for",
    "true ROI per product.",
], title_color=ACCENT)

add_card(slide, 4.7, 4.5, 3.8, 2.2, "Price History Charts", [
    "Visual Keepa-style charts right",
    "in the detail view. See trends",
    "before you commit.",
], title_color=ACCENT)

add_card(slide, 8.9, 4.5, 3.8, 2.2, "Google Sheets Export", [
    "Push results to a shared Google",
    "Sheet for team review and",
    "collaborative decisions.",
], title_color=YELLOW)

# ============================================================
# SLIDE 10: Getting Started Overview
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Getting Started \u2014 Overview", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Everything you need to go from zero to running the tool with live data", size=18, color=DIM)

steps = [
    ("Step 1", "Install Prerequisites", "Install Python, Node.js, and Git on your computer. These are free developer tools the app needs to run.", ACCENT),
    ("Step 2", "Clone the Project", "Run one command to download the project code from GitHub to your computer.", ACCENT),
    ("Step 3", "Install Dependencies", "Run two commands to install the libraries the frontend and backend need.", ACCENT),
    ("Step 4", "Set Up Claude Code", "Create an Anthropic account and install Claude Code so you can modify the tool with AI.", GREEN),
    ("Step 5", "Get Amazon SP-API Keys", "Register as a developer in Seller Central to get the API credentials the tool needs.", GREEN),
    ("Step 6", "Get Keepa & SellerAmp Keys", "Subscribe to Keepa API and SellerAmp SAS for historical data and offer analysis.", GREEN),
    ("Step 7", "Enter API Keys in the App", "Open the app, click the gear icon, and paste in your API keys. Done!", GREEN),
]

for i, (step, title, desc, color) in enumerate(steps):
    row = i // 2
    col = i % 2
    x = 0.5 + col * 6.3
    y = 2.0 + row * 1.3
    add_card(slide, x, y, 6.0, 1.15, f"{step}: {title}", [(desc, LIGHT, False)], title_color=color)

# ============================================================
# SLIDE 11: Install Prerequisites
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 1: Install Prerequisites", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Three free tools your computer needs. Download and install each one.", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 3.8, 4.5, "Python 3.10+", [
    ("Download from:", ACCENT, True),
    "python.org/downloads",
    "",
    ("During install \u2014 IMPORTANT:", YELLOW, True),
    '\u2713 Check "Add Python to PATH"',
    "\u2713 Then click Install Now",
    "",
    ("Verify it works:", ACCENT, True),
    "Open Command Prompt",
    "(search for 'cmd') and type:",
    ("python --version", YELLOW, False),
], title_color=ACCENT)

add_card(slide, 4.7, 2.0, 3.8, 4.5, "Node.js 18+", [
    ("Download from:", ACCENT, True),
    "nodejs.org",
    "",
    ("Choose:", YELLOW, True),
    "The LTS (Long Term Support) version",
    "Run the installer, click Next",
    "through all steps",
    "",
    ("Verify it works:", ACCENT, True),
    "Open Command Prompt and type:",
    ("node --version", YELLOW, False),
], title_color=GREEN)

add_card(slide, 8.9, 2.0, 3.8, 4.5, "Git", [
    ("Download from:", ACCENT, True),
    "git-scm.com/downloads",
    "",
    ("During install:", YELLOW, True),
    "Use all the default options",
    "Click Next through every screen",
    "",
    ("Verify it works:", ACCENT, True),
    "Open Command Prompt and type:",
    ("git --version", YELLOW, False),
], title_color=YELLOW)

# ============================================================
# SLIDE 12: Get the Code & Install Deps
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Steps 2 & 3: Clone the Code & Install", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Open Command Prompt (search for 'cmd') and run these commands", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 12.3, 1.5, "Clone the Project from GitHub", [
    ("Open Command Prompt and run this command:", ACCENT, True),
    ("git clone https://github.com/frankiev22/amazon-lister.git", YELLOW, False),
    ("This downloads the entire project to a folder called amazon-lister in your current directory.", LIGHT, False),
], title_color=ACCENT)

add_card(slide, 0.5, 3.8, 5.8, 2.8, "Install Backend (Python)", [
    ("In the same Command Prompt, run:", ACCENT, True),
    "",
    ("cd amazon-lister\\backend", YELLOW, False),
    ("python -m venv .venv", YELLOW, False),
    (".venv\\Scripts\\pip install flask flask-cors", YELLOW, False),
    ("  openpyxl python-dotenv requests", YELLOW, False),
    "",
    "This creates a virtual environment and installs",
    "all the Python libraries the backend needs.",
], title_color=GREEN)

add_card(slide, 6.8, 3.8, 5.8, 2.8, "Install Frontend (JavaScript)", [
    ("Open a second Command Prompt, then run:", ACCENT, True),
    "",
    ("cd amazon-lister\\frontend", YELLOW, False),
    ("npm install", YELLOW, False),
    "",
    "This installs all the JavaScript libraries",
    "the frontend needs. Takes about 30 seconds.",
    "",
    ("That's it! The app is ready to run.", GREEN, True),
], title_color=GREEN)

# ============================================================
# SLIDE 13: Running the App
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Running the App", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "You need two Command Prompt windows open \u2014 one for the backend, one for the frontend", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 5.8, 3.0, "Terminal 1 \u2014 Start the Backend", [
    ("Open Command Prompt and run:", ACCENT, True),
    "",
    ("cd amazon-lister\\backend", YELLOW, False),
    (".venv\\Scripts\\python app.py", YELLOW, False),
    "",
    ("You should see:", GREEN, True),
    '"Amazon Lister API running in DEMO mode"',
    '"http://localhost:5000"',
    "",
    "Leave this window open.",
], title_color=ACCENT)

add_card(slide, 6.8, 2.0, 5.8, 3.0, "Terminal 2 \u2014 Start the Frontend", [
    ("Open a second Command Prompt and run:", ACCENT, True),
    "",
    ("cd amazon-lister\\frontend", YELLOW, False),
    ("npm run dev", YELLOW, False),
    "",
    ("You should see:", GREEN, True),
    '"Local: http://localhost:5173"',
    "",
    "Leave this window open.",
    ("Open http://localhost:5173 in your browser.", GREEN, True),
], title_color=GREEN)

add_card(slide, 0.5, 5.3, 12.3, 1.5, "That's it \u2014 the app is running!", [
    ("It starts in DEMO MODE with mock LEGO data. You can explore every feature without any API keys.", GREEN, True),
    ("To use live data, continue to the next slides to set up your API credentials.", LIGHT, False),
], title_color=GREEN)

# ============================================================
# SLIDE 14: Set Up Claude Code
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 4: Set Up Claude Code (AI Assistant)", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Claude Code lets you modify the tool by describing changes in plain English", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 5.8, 5.0, "Create an Anthropic Account", [
    ("1. Go to:", ACCENT, True),
    ("   console.anthropic.com", YELLOW, False),
    "",
    ("2. Click \"Sign Up\" and create an account", LIGHT, False),
    "   Use your email or Google account",
    "",
    ("3. Add billing (pay-as-you-go):", ACCENT, True),
    "   Go to Settings \u2192 Billing \u2192 Add payment method",
    "   Claude Code costs ~$0.01-0.05 per request",
    "   A typical coding session is $1-5",
    "",
    ("4. Get your API key:", ACCENT, True),
    "   Go to Settings \u2192 API Keys \u2192 Create Key",
    "   Copy it \u2014 you'll need it in the next step",
], title_color=ACCENT)

add_card(slide, 6.8, 2.0, 5.8, 5.0, "Install Claude Code", [
    ("1. Open Command Prompt and run:", ACCENT, True),
    ("   npm install -g @anthropic-ai/claude-code", YELLOW, False),
    "",
    ("2. Navigate to the project:", ACCENT, True),
    ("   cd amazon-lister", YELLOW, False),
    "",
    ("3. Start Claude Code:", ACCENT, True),
    ("   claude", YELLOW, False),
    "",
    ("4. It will ask for your API key on first run.", LIGHT, False),
    "   Paste the key from the previous step.",
    "",
    ("5. Once running, type:", GREEN, True),
    ('   "Read CLAUDE.md"', YELLOW, False),
    "   This gives Claude full project context.",
    "",
    ("Now you can ask Claude to make any changes!", GREEN, True),
], title_color=GREEN)

# ============================================================
# SLIDE 15: Amazon SP-API Setup
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 5: Amazon SP-API Setup", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.15, 11.7, 0.5, "This connects the tool to your Seller Central account. Requires an AWS account (free tier).", size=18, color=DIM)

add_card(slide, 0.5, 1.9, 6.0, 5.2, "Part A: Create an AWS IAM User", [
    ("1. Go to aws.amazon.com and create a free account", LIGHT, False),
    "   (or sign in if you have one)",
    "",
    ("2. Open the IAM Console:", ACCENT, True),
    "   Search for \"IAM\" in the AWS search bar",
    "",
    ("3. Click Users \u2192 Create User:", ACCENT, True),
    "   Name: sp-api-user",
    "   \u2713 Check \"Access key - Programmatic access\"",
    "",
    ("4. Attach policy:", ACCENT, True),
    '   Click "Attach policies directly"',
    "   Search for and select:",
    ("   SellingPartnerAPIRole", YELLOW, False),
    "",
    ("5. Save the Access Key ID and Secret", YELLOW, True),
    "   You'll need the ARN from the user summary",
], title_color=ACCENT)

add_card(slide, 6.8, 1.9, 6.0, 5.2, "Part B: Register in Seller Central", [
    ("1. Log in to sellercentral.amazon.com", LIGHT, False),
    "",
    ("2. Go to: Apps & Services \u2192 Develop Apps", ACCENT, True),
    "",
    ("3. Click \"Add new app client\":", ACCENT, True),
    "   App name: Inventory Lister",
    "   API type: SP API",
    "   IAM ARN: paste from Part A",
    "",
    ("4. Request these Roles:", ACCENT, True),
    "   \u2713 Product Listing",
    "   \u2713 Pricing",
    "   \u2713 Inventory and Order Management",
    "",
    ("5. Submit and wait for approval", YELLOW, True),
    ("   Usually takes 1-3 business days", DIM, False),
], title_color=GREEN)

# ============================================================
# SLIDE 16: Amazon SP-API Keys
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 5 (continued): Get Your SP-API Keys", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "Once your app is approved (1-3 days), come back here to get your credentials", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 5.8, 4.8, "Get Your Credentials", [
    ("Once approved, go back to Seller Central:", ACCENT, True),
    "Apps & Services \u2192 Develop Apps \u2192 Your App",
    "",
    ("1. LWA Credentials (on the app page):", ACCENT, True),
    "   \u2022 Client ID \u2192 starts with amzn1.application-oa2-client...",
    "   \u2022 Client Secret \u2192 starts with amzn1.oa2-cs.v1...",
    "",
    ("2. Refresh Token:", ACCENT, True),
    '   Click "Authorize" on your app',
    "   Copy the Refresh Token that's generated",
    "   \u2192 starts with Atzr|...",
    "",
    ("3. Seller ID:", ACCENT, True),
    "   Settings \u2192 Account Info \u2192 Merchant Token",
    "   \u2192 looks like A1B2C3D4E5F6G7",
], title_color=ACCENT)

add_card(slide, 6.8, 2.0, 5.8, 4.8, "Enter in the App", [
    ("1. Open the app in your browser:", ACCENT, True),
    ("   http://localhost:5173", YELLOW, False),
    "",
    ("2. Click the gear icon (top right)", LIGHT, False),
    "",
    ("3. In the Amazon SP-API tab, enter:", ACCENT, True),
    "   \u2022 Refresh Token",
    "   \u2022 LWA Client ID",
    "   \u2022 LWA Client Secret",
    "   \u2022 Seller ID",
    "",
    ('4. Click "Connect"', LIGHT, False),
    "",
    ("If successful, the badge changes to LIVE", GREEN, True),
    "",
    ("Keys are saved in your browser's localStorage", DIM, False),
    ("Never sent anywhere except your own backend", DIM, False),
], title_color=GREEN)

# ============================================================
# SLIDE 17: Keepa & SellerAmp Setup
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 6: Keepa & SellerAmp API Keys", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "These two services provide the historical data and offer analysis the smart pricing needs", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 5.8, 4.5, "Keepa API", [
    ("1. Go to keepa.com", LIGHT, False),
    "   Sign up or log in",
    "",
    ("2. Subscribe to the API plan:", ACCENT, True),
    "   Go to keepa.com \u2192 your account \u2192 API",
    "   The Data Access plan is ~$20/month",
    "   (100,000 tokens/month \u2014 plenty for this tool)",
    "",
    ("3. Copy your API key from the API page", ACCENT, True),
    "",
    ("4. In the app, click gear \u2192 Keepa tab:", GREEN, True),
    "   Paste your API key",
    '   Click "Connect Keepa"',
    "",
    ("Provides: price history, sales rank, Buy Box history", DIM, False),
], title_color=GREEN)

add_card(slide, 6.8, 2.0, 5.8, 4.5, "SellerAmp SAS", [
    ("1. Go to sas.selleramp.com", LIGHT, False),
    "   Sign up for a subscription",
    "",
    ("2. Get your API key:", ACCENT, True),
    "   Go to Settings \u2192 API",
    "   Copy the API key shown there",
    "",
    ("3. In the app, click gear \u2192 SellerAmp tab:", GREEN, True),
    "   Paste your API key",
    '   Click "Connect SellerAmp"',
    "",
    ("Provides: FBA/FBM offers, lowest sellers,", DIM, False),
    ("hazmat alerts, IP risk, restrictions", DIM, False),
    "",
    ("If you already have a SellerAmp SAS", YELLOW, True),
    ("subscription, the API is included!", YELLOW, True),
], title_color=YELLOW)

# ============================================================
# SLIDE 18: Entering API Keys in the App
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, "Step 7: Connecting Everything", size=32, color=WHITE, bold=True)
add_text(slide, 0.8, 1.2, 11.7, 0.5, "All API keys are entered in the app's Settings panel \u2014 click the gear icon in the top right", size=18, color=DIM)

add_card(slide, 0.5, 2.0, 3.8, 4.5, "Settings Panel", [
    ("Three tabs:", ACCENT, True),
    "",
    ("\u2022 Amazon SP-API", ACCENT, True),
    "  Refresh Token",
    "  Client ID",
    "  Client Secret",
    "  Seller ID",
    "",
    ("\u2022 Keepa", GREEN, True),
    "  API Key",
    "",
    ("\u2022 SellerAmp", YELLOW, True),
    "  API Key",
], title_color=ACCENT)

add_card(slide, 4.7, 2.0, 3.8, 4.5, "Status Indicators", [
    ("At the top of Settings, you'll see:", ACCENT, True),
    "",
    ("\u2022 Green dot = Connected (Live)", GREEN, True),
    "  Using real Amazon data",
    "",
    ("\u2022 Yellow dot = Demo Mode", YELLOW, True),
    "  Using mock data",
    "",
    ("Each API connects independently.", LIGHT, False),
    "You can run the Amazon API live",
    "while Keepa is still in demo mode.",
    "",
    ("The header badge shows", LIGHT, False),
    ("LIVE or DEMO MODE.", LIGHT, False),
], title_color=GREEN)

add_card(slide, 8.9, 2.0, 3.8, 4.5, "Security", [
    ("Your keys are safe:", ACCENT, True),
    "",
    ("\u2713 Stored in your browser only", GREEN, False),
    "  (localStorage, like a cookie)",
    "",
    ("\u2713 Never saved on any server", GREEN, False),
    "",
    ("\u2713 Only sent to your own backend", GREEN, False),
    "  (running on your computer)",
    "",
    ("\u2713 Backend sends them directly", GREEN, False),
    "  to Amazon/Keepa/SellerAmp",
    "",
    ("\u2713 Clear all keys anytime", GREEN, False),
    '  with "Clear All Credentials"',
], title_color=YELLOW)

# ============================================================
# SLIDE 19: Summary
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 1, 1.5, 11.3, 1.2, "Turn Hours Into Minutes", size=40, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

add_bullet_list(slide, 2.5, 2.8, 8.3, 3.5, [
    ("\u2713  ", GREEN, "Upload any distributor file \u2014 CSV or Excel, any format"),
    ("\u2713  ", GREEN, "Automatically match every UPC to an Amazon ASIN"),
    ("\u2713  ", GREEN, "Smart pricing based on Buy Box status, FBA competition, and history"),
    ("\u2713  ", GREEN, "See profit, margin, and sales estimates for every product"),
    ("\u2713  ", GREEN, "Built-in alerts for hazmat, IP risk, and restricted products"),
    ("\u2713  ", GREEN, "One-click listing or flat file export"),
    ("\u2713  ", GREEN, "100% your code \u2014 customize anything, no vendor lock-in"),
], size=18)

add_text(slide, 1, 6.2, 11.3, 0.8, "Ready to demo \u2014 works today in demo mode, live with API keys", size=20, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)


# Save
output = "Amazon_Inventory_Lister_Deck.pptx"
prs.save(output)
print(f"Saved: {output}")
