# ✉️ AI Cover Letter Generator

> **Premium-quality, ATS-optimized cover letters — crafted in seconds.**  
> Built by **Mayank Jain** · Powered by Claude AI & GPT-4o

[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Deploy on Streamlit](https://img.shields.io/badge/Deploy-Streamlit%20Cloud-FF4B4B?logo=streamlit)](https://share.streamlit.io)

---

## 🌟 Overview

**AI Cover Letter Generator** is a production-grade Streamlit application that leverages state-of-the-art large language models to produce recruiter-ready, ATS-optimized cover letters in seconds.

Upload your resume, optionally add a job description, fill in a few details, and get a personalized executive-quality cover letter — with PDF and DOCX export, ATS keyword analysis, and tone customization.

---

## ✨ Key Features

| Feature | Details |
|---|---|
| 📄 **Resume Parsing** | PDF & DOCX extraction — name, email, skills, experience, achievements |
| 📋 **JD Parsing** | PDF, DOCX, TXT & pasted text — keywords, responsibilities, requirements |
| ✍️ **AI Generation** | Claude (Anthropic) or GPT-4o — executive-quality writing |
| 🎯 **ATS Optimization** | Keyword matching, gap analysis, ATS score estimation |
| 🎨 **6 Writing Tones** | Professional · Executive · PM Style · Technical · Consulting · Startup |
| 📏 **3 Length Options** | Short (250w) · Medium (350w) · Detailed (450w) |
| 🔄 **Tone Transformer** | Rewrite any letter in a different tone instantly |
| 💡 **AI Suggestions** | Get actionable improvement suggestions from the AI |
| ⬇️ **PDF Export** | Beautifully formatted, recruiter-ready PDF |
| ⬇️ **DOCX Export** | Styled Word document with professional typography |
| 📊 **ATS Dashboard** | Match score, keyword pills, gap analysis table |
| 🕐 **Session History** | All generated letters saved in-session with download |

---

## 🖥️ Screenshots

> _Add screenshots after deployment:_

```
screenshots/
├── 01_generate_tab.png
├── 02_ats_insights.png
├── 03_history_tab.png
└── 04_output_sample.png
```

---

## 📁 Project Structure

```
ai-cover-letter-generator/
│
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .env.example                    # Environment variable template
├── .gitignore                      # Git ignore rules
│
├── modules/
│   ├── resume_parser.py            # PDF/DOCX resume text extraction & parsing
│   ├── jd_parser.py                # Job description parsing & keyword extraction
│   ├── cover_letter_generator.py   # AI generation engine (Claude / GPT-4o)
│   ├── ats_scoring.py              # ATS match score & keyword gap analysis
│   ├── pdf_generator.py            # ReportLab PDF generation
│   ├── word_generator.py           # python-docx DOCX generation
│   └── text_cleaner.py             # Text normalization utilities
│
├── utils/
│   └── helpers.py                  # Shared helper functions
│
├── assets/                         # Static assets (icons, fonts)
└── outputs/                        # Generated files (git-ignored)
```

---

## ⚡ Quick Start (Local)

### 1. Clone the repository

```bash
git clone https://github.com/mayankjain/ai-cover-letter-generator.git
cd ai-cover-letter-generator
```

### 2. Create a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API key

```bash
cp .env.example .env
```

Open `.env` and add your API key:

```env
# Use Anthropic Claude (recommended)
ANTHROPIC_API_KEY=sk-ant-your-key-here

# OR use OpenAI GPT-4o
OPENAI_API_KEY=sk-your-key-here
```

> **Get API keys:**  
> - Anthropic: https://console.anthropic.com  
> - OpenAI: https://platform.openai.com

### 5. Run the application

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🚀 Deploy on Streamlit Cloud

### Step 1: Push to GitHub

```bash
git add .
git commit -m "Initial commit"
git push origin main
```

### Step 2: Deploy on Streamlit Cloud

1. Go to **https://share.streamlit.io**
2. Click **New app**
3. Select your repository: `mayankjain/ai-cover-letter-generator`
4. Set **Main file path**: `app.py`
5. Click **Deploy**

### Step 3: Add secrets

In the Streamlit Cloud dashboard:

1. Click **⋮** → **Settings** → **Secrets**
2. Add your secrets in TOML format:

```toml
ANTHROPIC_API_KEY = "sk-ant-your-key-here"

# Optional: if using OpenAI instead
# OPENAI_API_KEY = "sk-your-key-here"
# AI_PROVIDER = "openai"
```

3. Click **Save** — the app will restart with secrets loaded.

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | One of these | Anthropic Claude API key |
| `OPENAI_API_KEY` | One of these | OpenAI API key |
| `AI_PROVIDER` | Optional | `anthropic` or `openai` (auto-detected) |

### Switching AI Provider

The app auto-detects which provider to use based on which key is present.  
If both keys are set, Anthropic is used by default.  
You can override via `AI_PROVIDER=openai` in `.env`.

---

## 🎯 How It Works

```
1. Upload Resume (PDF/DOCX)
        ↓
2. Parsed → name, email, skills, experience, achievements
        ↓
3. Upload Job Description (optional)
        ↓
4. JD Keywords extracted → ATS matching computed
        ↓
5. Fill form → Company, Role, Tone, Length, Preferences
        ↓
6. AI generates personalized cover letter
        ↓
7. Edit inline → Download PDF / DOCX
        ↓
8. ATS score + keyword gap analysis shown
```

---

## 🤖 AI Model Details

- **Anthropic:** `claude-opus-4-5` — best quality writing
- **OpenAI:** `gpt-4o` — fast and capable alternative

The system prompt is engineered to produce:
- Human-sounding, executive-quality prose
- Embedded ATS keywords without stuffing
- Storytelling with quantified impact
- Strong opening, body, and CTA structure
- Company-specific personalization

---

## 📊 ATS Scoring Methodology

The ATS match score is computed by:

1. Tokenizing both resume and JD text
2. Extracting high-frequency JD terms (appearing 2+ times)
3. Computing overlap using unigram + bigram matching
4. Filtering common stop words
5. Scoring as `matched / (matched + missing) × 100`

This is a heuristic approximation of real ATS systems.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI Framework | Streamlit 1.32+ |
| AI (primary) | Anthropic Claude (claude-opus-4-5) |
| AI (fallback) | OpenAI GPT-4o |
| PDF parsing | pdfplumber |
| DOCX parsing | python-docx |
| PDF generation | ReportLab |
| DOCX generation | python-docx |
| Text analysis | regex, scikit-learn |
| Environment | python-dotenv |

---

## 🧪 Development Notes

- All modules are independently importable and testable
- Session state is fully managed — no external database needed
- Error handling wraps all file I/O and AI calls
- The app is stateless across sessions (appropriate for Streamlit Cloud free tier)
- Output files are generated in-memory (no disk writes needed for Streamlit Cloud)

---

## 🤝 Contributing

Pull requests are welcome!

```bash
# Fork the repo, then:
git checkout -b feature/your-feature
git commit -m "Add: your feature"
git push origin feature/your-feature
# Open a Pull Request
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Mayank Jain**  
AI Product Builder · Full-Stack Engineer

- GitHub: [@mayankjain](https://github.com/mayankjain)
- LinkedIn: [linkedin.com/in/mayankjain](https://linkedin.com/in/mayankjain)

---

> ⭐ If this project helped you land an interview, give it a star!
