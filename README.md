# ✈️ TripBoard — Travel Itinerary Planner

A clean, modern web app for planning trips end-to-end — day-by-day schedules, accommodation, transport, and a packing checklist — built with Python Flask and SQLite.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌍 **Trip Management** | Create, edit, delete trips with name, destination, dates, and status |
| 🗓 **Day-by-Day Itinerary** | Add activities per day with time, location, and notes |
| 🏨 **Accommodation** | Log hotels with check-in/out dates and booking references |
| 🚀 **Transport** | Track flights, trains, buses with departure/arrival details |
| 🎒 **Packing Checklist** | Add items by category, tick them off with one click (AJAX, no reload) |
| 🔍 **Search & Filter** | Search trips by name or destination; filter by Planning / Upcoming / Completed |
| 📊 **Dashboard** | Live summary: total trips, upcoming, completed, activities, unpacked items |
| 📱 **Responsive UI** | Works on desktop and mobile |

---

## 🗂️ Project Structure

```
tripboard/
├── app.py                     # All Flask routes, DB setup, helpers
├── tripboard.db               # SQLite database (auto-created on first run)
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── base.html              # Sidebar layout (Plus Jakarta Sans font, coral accent)
│   ├── dashboard.html         # Stat cards + recent trips
│   ├── trips.html             # Trip grid with search & filter tabs
│   ├── trip_form.html         # Create / Edit trip form
│   ├── trip_detail.html       # Tabbed detail: Itinerary / Accom / Transport / Packing
│   ├── activity_form.html     # Edit activity
│   ├── accommodation_form.html
│   └── transport_form.html
│
└── static/
    ├── css/style.css          # Full custom dark stylesheet
    └── js/app.js              # Sidebar, tabs, form toggles, counter animation
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- pip

### Installation

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/tripboard.git
cd tripboard

# 2. (Optional) Virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python app.py
```

Open **http://127.0.0.1:5000** — the database is created automatically.

---

## 🧪 Testing Every Feature

### Trips
| Action | Steps |
|---|---|
| Create a trip | Sidebar → New Trip → fill form → Create Trip |
| Edit a trip | My Trips → Open → Edit Trip button |
| Delete a trip | My Trips → Delete button → confirm dialog |
| Search | My Trips → type in search box → Search |
| Filter by status | Click Planning / Upcoming / Completed tab |

### Itinerary
- Open any trip → **Itinerary** tab → **+ Add Activity**
- Fill date, title, optional time & location → Save
- Activities group automatically by date in timeline order
- Click **Edit** on any activity to change details

### Accommodation
- Trip detail → **Accommodation** tab → **+ Add Hotel**
- Fill name, dates, optional booking reference → Save
- Booking reference shows in a monospace chip

### Transport
- Trip detail → **Transport** tab → **+ Add Transport**
- Choose type (Flight / Train / Bus / Car / Other) → fill route & times
- Each leg shows the correct emoji icon

### Packing Checklist
- Trip detail → **Packing** tab → **+ Add Item**
- Choose a category (Documents / Clothing / Toiletries / Electronics / Medicine / Snacks / General)
- Click the **checkbox** to toggle packed/unpacked — **no page reload** (AJAX)
- Progress bar updates after reload; counter updates instantly

### Dashboard
- Returns to home — all counts auto-animate on load

---

## 🛠️ Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | Flask not installed | `pip install -r requirements.txt` |
| `OperationalError: no such table` | DB not initialised | Run `python app.py` (not `flask run`) |
| Port 5000 in use | Another process on 5000 | Change to `app.run(port=5001)` in `app.py` |
| Packing toggle not working | JS error in browser | Open browser DevTools → Console tab → check for errors |
| Tab not switching | Hash mismatch | Click tab buttons directly; URL hash like `#packing` also works |
| Styles not updating | Browser cache | Ctrl+Shift+R (Win) / Cmd+Shift+R (Mac) |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Database | SQLite (`sqlite3`, built into Python) |
| Frontend | HTML5, CSS3 (custom), Vanilla JS |
| Fonts | Plus Jakarta Sans · Inter · JetBrains Mono |

---

## 🔮 Possible Improvements

- [ ] User authentication for multi-user support
- [ ] Map integration (Leaflet / Google Maps) for activity locations
- [ ] Export itinerary as PDF
- [ ] Drag-and-drop activity reordering
- [ ] Weather forecast widget per destination
- [ ] Deploy to Render / Railway / Fly.io

---

## 📄 License

MIT — free to use, modify, and distribute.

---

> Built as a portfolio project. Feedback and contributions welcome!
