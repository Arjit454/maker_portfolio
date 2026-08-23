# AI-Assisted Resume Portfolio Generator

Turn a plain-text resume into a polished, downloadable portfolio website — automatically,
using the Gemini API.

## Description

AI Portfolio Maker is a Flask web app where a user pastes or uploads their resume text,
picks one of six portfolio designs, and clicks **Generate Portfolio**. The app sends the
resume to Google's Gemini API, which extracts the content into structured JSON (name,
skills, experience, projects, education, etc.). Python then fills the chosen template with
that data to produce a complete, standalone `portfolio.html` file the user can preview and
download. Sections with no data (e.g. no certifications) are hidden automatically, and the
user can switch templates instantly without re-entering their resume.

## Features

- Upload a `resume.txt` file **or** paste resume text directly
- AI-powered extraction into structured JSON using the Gemini API
- 6 unique, fully responsive portfolio templates (Aurora, Minimal Pro, Neon Tech,
  Creative Gradient, Executive, Glass Portfolio)
- Animated multi-step loading indicator while the AI processes the resume
- Live in-app preview inside a browser-style frame
- Instant template switching using cached data (no repeated AI calls)
- One-click download of a **self-contained** `portfolio.html` (works without Flask)
- Automatically hides empty sections (no "No certifications available" placeholders)
- Clear error handling for empty input, bad files, missing API key, and invalid AI output
- Modern SaaS-style dashboard UI with gradients, glassmorphism, and smooth animations
- Fully responsive from 320px mobile up to large desktop screens

## Technology Stack

- **Backend:** Python, Flask
- **AI:** Google Gemini API (`google-generativeai`)
- **Templating:** Jinja2
- **Frontend:** HTML, CSS, Vanilla JavaScript (Fetch API)
- **Data format:** JSON

## Project Structure

```text
ai-portfolio-generator/
├── app.py                  # Flask app & API routes
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── resume.txt               # Sample resume for testing
├── templates/
│   ├── index.html            # Main dashboard UI
│   └── portfolios/           # The 6 portfolio designs
│       ├── template1.html    # Aurora
│       ├── template2.html    # Minimal Pro
│       ├── template3.html    # Neon Tech
│       ├── template4.html    # Creative Gradient
│       ├── template5.html    # Executive
│       └── template6.html    # Glass Portfolio
├── static/
│   ├── css/style.css         # Dashboard styling
│   ├── js/script.js          # Dashboard logic (fetch calls, UI state)
│   └── assets/
├── generated/
│   └── portfolio.html        # Latest generated portfolio (created at runtime)
└── utils/
    ├── gemini.py              # Gemini API call + prompt
    ├── parser.py               # JSON cleaning/validation + defaults
    └── generator.py             # Renders the chosen template with Jinja2
```

## Installation (Windows)

Open a terminal inside the `ai-portfolio-generator` folder, then run:

```bash
python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

Create your `.env` file (copy `.env.example` and fill in your key):

```text
GEMINI_API_KEY=your_api_key_here
FLASK_SECRET_KEY=any_random_string
```

Get a free Gemini API key at https://aistudio.google.com/app/apikey

Run the app:

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Installation (macOS / Linux)

Open a terminal inside the `ai-portfolio-generator` folder, then run:

```bash
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # then add your GEMINI_API_KEY

python app.py
```

## Testing Instructions

1. **Home page loads** — open `http://127.0.0.1:5000`, confirm the dashboard, hero,
   templates, and resume input card all render correctly.
2. **Template selection** — click any of the 6 template cards; the card should highlight
   and the "Selected template" label near the create section should update.
3. **File upload** — drag `resume.txt` (included in this repo) onto the dropzone, or click
   "Browse File" and select it. You should see the filename and character count appear.
4. **Paste text** — switch to the "Paste Text" tab, paste resume content, and watch the
   live character counter update.
5. **Generate Portfolio** — click **Generate Portfolio**. The animated loading steps should
   play, then a live preview should appear inside the browser-style frame.
6. **Switch templates after generating** — go back to the templates section and pick a
   different design; the preview should update immediately **without** asking for the
   resume again (no new Gemini call is made).
7. **Download** — click **Download HTML**, then open the downloaded `portfolio.html`
   directly in a browser (double-click it) — it should render correctly with no Flask
   server running, since all CSS is embedded.
8. **Empty-section handling** — remove a section (e.g. certifications) from your resume
   text and regenerate; confirm that section is hidden entirely rather than shown empty.
9. **Error handling** — try clicking Generate with no input, try uploading a non-`.txt`
   file, and try running without a `GEMINI_API_KEY` in `.env` — each should show a clear
   error message instead of crashing.
10. **Responsiveness** — resize the browser window (or use dev tools device emulation) down
    to 320px width and confirm there is no horizontal scrolling and the layout adapts.

## Notes

- The app keeps the last extracted resume JSON in a small in-memory, session-based cache so
  templates can be switched instantly. Restarting the Flask server clears this cache.
- Keep your real `.env` file private — it contains your personal API key.
