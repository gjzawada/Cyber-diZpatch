# The Cyber Dispatch

An automated daily cybersecurity broadsheet powered by **Gemini 2.5 Flash** with **Google Search Grounding** and **GitHub Actions + GitHub Pages**.

## Repository Structure

```text
.
├── .github/workflows/daily-digest.yml  # Daily cron + manual "Run workflow" trigger
├── digest.py                           # Fetches live news via Gemini API & builds index.html
├── template.html                       # Broadsheet newspaper UI template
├── index.html                          # Generated standalone daily newspaper (served by GitHub Pages)
├── news_data.json                      # Generated structured JSON archive
└── requirements.txt                    # Python dependencies
```

## Setup Instructions

### 1. Upload to GitHub
Create a new repository on GitHub (e.g., `cyber-dispatch`) and push all files in this folder to the `main` branch.

### 2. Add Your Gemini API Key
1. Go to your repository on GitHub: **Settings** &rarr; **Secrets and variables** &rarr; **Actions**.
2. Click **New repository secret**.
3. Name: `GEMINI_API_KEY`
4. Value: Your API key from Google AI Studio.

### 3. Enable GitHub Pages
1. Go to **Settings** &rarr; **Pages**.
2. Under **Build and deployment** &rarr; **Source**, select **Deploy from a branch**.
3. Choose branch `main` and folder `/ (root)`, then click **Save**.
4. Your live newspaper will be hosted at `https://<your-username>.github.io/cyber-dispatch/`.

### 4. Run On-Demand or Daily
- **Daily Schedule:** Runs automatically every morning at `12:00 UTC` (6:00 AM CST / 7:00 AM CDT). Edit the `cron` expression in `.github/workflows/daily-digest.yml` to change the time.
- **On-Demand:** Go to the **Actions** tab in your GitHub repo, select **Build & Publish Daily Cyber Dispatch**, and click **Run workflow**.
