# Tony's Daily Check-In 🐱

A simple, fast, local-only health tracking app for Tony (18-year-old cat with stage 3 CKD). Log daily observations in under 30 seconds and instantly see trends to spot patterns and prepare for vet visits.

**No login, no cloud, no fuss.** Everything stays on your computer in a single JSON file.

## ✨ Features

- **Quick daily log** — One screen to record vomiting, diarrhea/stool, energy (1-5), litter box use, and free-text notes. Change the date to log or correct any past day.
- **Smart pre-fill** — Pick a date that already has data and all fields load the previous values for easy updates.
- **Dashboard & trends** — Interactive line chart for energy, grouped bar charts for vomiting/diarrhea incidents, period stats (7/14/30 days or custom), and at-a-glance recent days strip.
- **History view** — Filterable, searchable table of every entry. Color-coded rows (green = good day, yellow = symptoms, red = multiple issues). Edit any entry via the date picker in Log or delete directly.
- **Export to CSV** — One-click download of all data (or filtered) — perfect for emailing to the vet or importing into a spreadsheet.
- **Fully local** — Data lives in `tony_health_data.json` right next to the app. Copy the whole folder to back up or move machines.
- **Mobile + desktop friendly** — Clean Streamlit UI works great on phone browsers too.
- **Dark / light mode** — Follows your system preference (or customize via `.streamlit/config.toml`).

## 🚀 One-Command Setup & Run

```bash
# 1. Go into the project folder
cd tony-tracker

# 2. Install dependencies (first time only)
pip install -r requirements.txt

# 3. Launch the app
streamlit run app.py
```

The app will open automatically in your default browser (usually http://localhost:8501).

Close the terminal window or press Ctrl+C when done.

## 📁 Project Contents

- `app.py` — The entire application (single file, ~400 lines)
- `requirements.txt` — Python dependencies
- `.streamlit/config.toml` — Nice default theme (teal accents, clean backgrounds)
- `tony_health_data.json` — Created automatically on first run with 30 days of realistic sample data so you can explore immediately
- `README.md` — This file

## 🩺 Daily Use Tips (CKD focused)

- Log at roughly the same time every day (e.g. after morning litter check).
- Use the litter notes field for important details: "very little pee", "straining", "large volume", "no pee today — call vet".
- Energy scale is subjective but consistent: 1 = barely moving, 5 = normal zoomies + appetite.
- The dashboard defaults to the last 30 days — perfect window for most vet discussions.
- Before a vet visit: set the date filter to the relevant period, hit "Export CSV", and attach.
- Color coding in History helps you spot clusters of bad days quickly.

## 🔧 Data & Privacy

- All data is stored only in `tony_health_data.json` in this folder.
- You can open the JSON in any text editor or delete the file to start fresh (the app will reseed sample data).
- To completely reset: delete the JSON file and restart the app.
- There is a "Danger zone" in the sidebar for reseeding sample data if you want to experiment.

## 🛠️ Customization & Tips

- Want darker/lighter colors? Edit `.streamlit/config.toml` and restart Streamlit.
- Add more fields later? Easy to extend the dict structure in `app.py` (look for the entry dict).
- Running on a phone: Just open the same local URL from your phone's browser on the same Wi-Fi (or use Streamlit's built-in sharing if on same network).
- Multiple cats? Duplicate the folder and rename the JSON file (update the constant in app.py).

## ⚠️ Important

This tool is for personal record-keeping and trend spotting only. It is **not a medical device** and does not replace professional veterinary advice. Always consult Tony's vet for changes in symptoms, especially with stage 3 CKD.

---

Made with ❤️ for Tony. Feel free to tweak the code — it's intentionally small and readable.

If you want to add reminders, weight tracking, medication logs, or photos of litter box output later, the structure is ready for it.
