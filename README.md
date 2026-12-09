# AI Text Summarizer

A beginner-friendly text summarizer built with Python, Streamlit and the Gemini API.

## 1. Requirements
- Python 3.10+
- A Gemini API key
- Internet connection

## 2. Install dependencies

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Then:
```bash
pip install -r requirements.txt
```

## 3. Configure your API key

Copy `.env.example` to `.env` and replace the placeholder with your Gemini API key.

Never share your `.env` file or upload it to GitHub.

## 4. Run the app

```bash
streamlit run app.py
```

Streamlit will open the application in your browser.

## 5. Test it
1. Paste a paragraph or article.
2. Choose Short, Medium or Detailed.
3. Click Summarize.
4. Review and download the generated summary.

## Troubleshooting
- Missing API key: check that `.env` is in the same folder as `app.py`.
- Model/API error: check that the model name is available to your API account and that the key has access.
- Quota error: check your Gemini API usage and billing/quota settings.
