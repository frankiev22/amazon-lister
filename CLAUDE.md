# Amazon Inventory Lister

Tool for Amazon resellers. Upload a distributor inventory (CSV/Excel), match UPCs to ASINs, pull Buy Box pricing, calculate margins, filter existing inventory, and bulk-add new listings.

## Quick Start

**Backend:**
```bash
cd backend
.venv/Scripts/python app.py
```
→ http://localhost:5000

**Frontend:**
```bash
cd frontend
npm run dev
```
→ http://localhost:5173 (proxies /api to backend)

## Modes
- **Demo mode** (default): Mock data with realistic LEGO sets. No API keys needed.
- **Live mode**: Set `USE_LIVE_API=true` in `backend/.env` with SP-API credentials.

## SP-API Setup (for live mode)
1. Register as developer in Amazon Seller Central
2. Create an app and get credentials
3. Copy `backend/.env.example` to `backend/.env` and fill in credentials
4. Set `USE_LIVE_API=true`

## Architecture
- Frontend: React + Vite
- Backend: Python Flask
- `inventory_parser.py` — parses CSV/Excel with flexible column name matching
- `mock_api.py` — demo mode with realistic LEGO data
- `amazon_api.py` — real SP-API integration (needs credentials)
- `flat_file.py` — generates Seller Central bulk upload TSV

## Sample Data
`backend/sample_inventory.csv` — 12 LEGO sets for testing
