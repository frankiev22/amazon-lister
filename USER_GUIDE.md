# Amazon Inventory Lister — User Guide & Technical Overview

## What This Tool Does

The Amazon Inventory Lister automates the most time-consuming part of Amazon reselling: **turning a distributor's product list into profitable Amazon listings.**

Instead of manually searching every UPC on Amazon, checking prices, calculating fees, and adding products one by one, this tool does it all in minutes.

### The Problem It Solves

When you buy inventory from a distributor, you get a spreadsheet with hundreds or thousands of products. For each one, you currently need to:

1. Look up the UPC on Amazon to find the ASIN
2. Check the current Buy Box price
3. Look at who else is selling it (FBA vs. FBM)
4. Calculate Amazon fees (referral + FBA)
5. Figure out if there's enough profit margin
6. Check if you already sell this product
7. Add the listing if it's worth it

**This tool does all 7 steps automatically.** Upload the distributor file, and in minutes you have a full analysis with recommended prices, profit margins, and one-click listing.

---

## How It Works (Step by Step)

### Step 1: Upload Your Distributor Inventory

- Drag and drop a **CSV or Excel file** from your distributor
- The tool automatically detects column names — it handles different distributor formats (UPC, EAN, barcode, etc.)
- You'll see all parsed items with their UPCs, names, and wholesale costs

### Step 2: Review & Select Items

- Review the parsed inventory
- Select which items you want to analyze (defaults to all)
- Click "Look Up ASINs" to start the analysis

### Step 3: Smart Analysis

For each product, the tool:

1. **Matches the UPC to an Amazon ASIN** using the Amazon SP-API
2. **Pulls current pricing** — Buy Box price, lowest offers
3. **Gets historical data from Keepa** — 90-day average prices, sales rank trends, estimated monthly sales
4. **Gets offer breakdown from SellerAmp** — who has the Buy Box (FBA or FBM?), lowest FBA seller and price, hazmat/IP alerts
5. **Applies smart pricing rules** (see below)
6. **Calculates profit** — recommended price minus wholesale cost minus Amazon fees

### Step 4: Results & Actions

The results table shows everything at a glance:

| Column | What It Means |
|--------|--------------|
| **Rec. Price** | The price the tool recommends you list at |
| **Buy Box** | Current Buy Box price (with FBA/FBM tag) |
| **Low FBA** | Lowest FBA offer — this is your real competition |
| **Fees** | Estimated Amazon fees (15% referral + 12% FBA) |
| **Profit** | Your estimated profit per unit |
| **Margin** | Profit as a percentage of selling price |
| **Sales/mo** | Estimated monthly sales (from Keepa rank drops) |
| **Strategy** | How the price was determined (see pricing rules) |
| **Flags** | Warnings and alerts |

**Click any row** to expand it and see the full detail — Buy Box history, offer breakdown, sales rank trends, and exactly how the recommended price was calculated.

**Filters:**
- **All** — every product
- **New Only** — products not already in your inventory
- **Profitable** — products with >15% margin
- **Flagged** — products that need manual review

**Actions:**
- **Add to Inventory** — directly add selected items via Amazon's API
- **Download Flat File** — generate a TSV file for bulk upload in Seller Central

---

## Smart Pricing Rules

The tool uses three rules to determine the optimal price:

### Rule 1: Buy Box is FBA
**If the current Buy Box winner is an FBA seller** → Price at the Buy Box price.

This is the standard scenario. You're competing with other FBA sellers, and matching the Buy Box gives you the best chance of winning it through rotation.

### Rule 2: Buy Box is FBM (Merchant Fulfilled)
**If the Buy Box winner is NOT using FBA** → Price $0.01 below the lowest FBA offer.

Why? Amazon heavily favors FBA sellers for the Buy Box. If the current winner is FBM, you can undercut the lowest FBA seller and likely win the Buy Box because Amazon prefers FBA fulfillment.

### Rule 3: No Active Buy Box
**If there's no active Buy Box** → Use the 90-day average Buy Box price from Keepa.

This happens when all sellers are priced too high, the listing is suppressed, or there's low competition. The historical average gives you a data-backed price point. These items are **flagged** so you can review them manually.

---

## Alerts & Flags

| Flag | Meaning |
|------|---------|
| **No Buy Box** | No active Buy Box — price is based on historical data |
| **BB is FBM** | Buy Box winner is merchant-fulfilled, not FBA |
| **90d Avg Price** | Price is based on 90-day average (no current Buy Box) |
| **No FBA Offers** | No FBA sellers at all — you'd be the only one |
| **HAZMAT** | Product flagged as hazardous material — may require approval |
| **IP Risk** | Intellectual property complaints reported on this listing |
| **Restricted** | Category or brand may require approval to sell |

---

## API Connections

The tool connects to three external services. Click the **gear icon** in the top-right to manage API keys.

### Amazon SP-API (Required for live data)
- Looks up ASINs from UPCs
- Pulls current pricing and competitive offers
- Reads your existing inventory
- Adds new listings to your store

**How to get it:**
1. Go to Amazon Seller Central → Apps & Services → Develop Apps
2. Create a new SP API app
3. Set up an AWS IAM user with SellingPartnerAPIRole
4. Request Product Listing, Pricing, and Inventory roles
5. Wait for approval (1-3 days)
6. Authorize the app to get your Refresh Token
7. Enter the Refresh Token, Client ID, and Client Secret in the Settings panel

### Keepa (Required for historical data)
- 90-day price history and averages
- Sales rank trends
- Estimated monthly sales
- Buy Box winner history

**How to get it:**
1. Go to keepa.com and sign up
2. Subscribe to the API plan (~$20/month)
3. Go to Settings → API to get your key
4. Enter it in the Settings panel under the Keepa tab

### SellerAmp SAS (Required for offer analysis)
- FBA vs. FBM offer breakdown
- Lowest FBA/FBM seller identification
- Hazmat, IP, and restriction alerts

**How to get it:**
1. Go to sas.selleramp.com and sign up
2. Go to Settings → API for your key
3. Enter it in the Settings panel under the SellerAmp tab

### Demo Mode
**All three APIs work in demo mode without any keys.** The tool uses realistic mock data (LEGO sets with real-world pricing scenarios) so you can explore every feature before connecting live APIs.

---

## Technical Architecture

### Stack
- **Frontend:** React + Vite (JavaScript) — the user interface
- **Backend:** Python Flask — API server that talks to Amazon, Keepa, and SellerAmp
- **No database** — stateless, nothing stored on a server

### Project Structure
```
amazon-lister/
├── backend/
│   ├── app.py              — Main API server
│   ├── pricing_engine.py   — Smart pricing rules (the brain)
│   ├── inventory_parser.py — CSV/Excel file parsing
│   ├── amazon_api.py       — Amazon SP-API client (live)
│   ├── keepa_api.py        — Keepa API client (live)
│   ├── selleramp_api.py    — SellerAmp SAS client (live)
│   ├── mock_api.py         — Mock data for demo mode
│   ├── flat_file.py        — Seller Central flat file generator
│   └── .venv/              — Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx         — Main app layout and flow
│   │   ├── App.css         — All styles
│   │   └── components/
│   │       ├── FileUpload.jsx    — Step 1: file upload
│   │       ├── InventoryTable.jsx — Step 2: review items
│   │       ├── ResultsTable.jsx  — Step 3: results + actions
│   │       ├── Summary.jsx       — Step 4: confirmation
│   │       └── Settings.jsx      — API key management
│   └── node_modules/       — JavaScript dependencies
└── CLAUDE.md               — Project context for Claude Code
```

### Key Design Decisions

1. **API keys stored in browser localStorage** — never saved on the server, never transmitted anywhere except to the APIs themselves via your own backend.

2. **Demo mode with realistic data** — every feature works without API keys using mock data. This makes it easy to test and demo.

3. **Smart column detection** — the inventory parser recognizes 40+ column name variations (UPC, EAN, barcode, GTIN, wholesale price, dealer cost, etc.) so it works with any distributor's format.

4. **Pricing rules are in one file** — `pricing_engine.py` contains all the pricing logic. Easy to read, easy to modify.

---

## Can This Be Changed?

**Absolutely. The code is designed to be modified.**

Here are common customizations and where to make them:

| Want to change... | Edit this file |
|-------------------|---------------|
| Pricing rules (margins, undercut amount, etc.) | `backend/pricing_engine.py` |
| Fee percentages (referral %, FBA %) | `backend/pricing_engine.py` |
| Which columns are recognized from distributor files | `backend/inventory_parser.py` |
| Add a new data source | Create a new `*_api.py` file |
| Change the UI layout or colors | `frontend/src/App.css` |
| Add new columns to the results table | `frontend/src/components/ResultsTable.jsx` |
| Change the flat file format | `backend/flat_file.py` |
| Add new pricing strategies | `backend/pricing_engine.py` |

### Using Claude Code to Make Changes

This project was built with **Claude Code** (Anthropic's AI coding tool). You can use it to make changes yourself:

1. Install Claude Code: `npm install -g @anthropic-ai/claude-code`
2. Get an Anthropic API key from console.anthropic.com
3. Navigate to the project folder: `cd C:\path\to\amazon-lister`
4. Run: `claude`
5. Tell it what you want to change in plain English

The project includes a `CLAUDE.md` file that gives Claude full context about the codebase. When you start a session, say:

> "I'm resuming work on the Amazon Lister. Read CLAUDE.md."

Claude will understand the full architecture and can make changes, add features, fix bugs, or extend the tool.

**Example prompts:**
- "Change the FBA undercut from $0.01 to $0.05"
- "Add a minimum profit threshold of $3 — don't recommend listing items below that"
- "Add a column showing the number of FBA sellers"
- "Make the tool send me an email when it finds items with >30% margin"
- "Add support for uploading multiple distributor files at once"

---

## Running the Tool

### Prerequisites
- **Python 3.10+** installed
- **Node.js 18+** installed

### First Time Setup
```bash
# Backend
cd amazon-lister/backend
python -m venv .venv
.venv/Scripts/pip install flask flask-cors openpyxl python-dotenv requests

# Frontend
cd amazon-lister/frontend
npm install
```

### Starting the Tool
```bash
# Terminal 1 — Backend
cd amazon-lister/backend
.venv/Scripts/python app.py
# → Running on http://localhost:5000

# Terminal 2 — Frontend
cd amazon-lister/frontend
npm run dev
# → Running on http://localhost:5173
```

Open **http://localhost:5173** in your browser.

---

## Roadmap (Potential Features)

These are features that could be added:

- **Auto-repricer** — Automatically adjust your prices when competitors change theirs
- **Profit alerts** — Get notified when new distributor inventory has high-margin items
- **Multi-distributor comparison** — Compare prices across distributors for the same products
- **ROI calculator** — Factor in shipping costs, storage fees, and time to sell
- **Batch scheduling** — Run analysis on a schedule and email results
- **Price history charts** — Visual Keepa-style charts in the detail view
- **Export to Google Sheets** — Push results to a shared spreadsheet
- **Mobile-friendly UI** — Already responsive, but could be optimized further

---

## Questions?

This tool was built by Frank using Claude Code. The entire codebase is open and modifiable. If you want to customize it, extend it, or have questions about how it works, you can:

1. Open the project in Claude Code and ask questions about any file
2. Ask Claude to explain how any part of the code works
3. Describe what you want to change and Claude will implement it

The code is clean, well-organized, and fully commented where it matters. No vendor lock-in, no subscriptions — you own the code.
