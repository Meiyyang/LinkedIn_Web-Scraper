# LinkedIn Post Scraper, Summarizer, and Emailer

This tool logs into LinkedIn, fetches recent posts from a specified profile, summarizes them with OpenAI, generates keywords, and emails the results.

## Setup

1. Create and fill a `.env` file (see `.env.example`). Prefer using `LINKEDIN_LI_AT_COOKIE` to avoid automated login. Get `li_at` from your browser's cookies for `www.linkedin.com`.
2. Install dependencies:

```bash
pip install -r requirements.txt
python -m playwright install --with-deps
```

## Usage

```bash
python -m app.cli
```

Environment variables control behavior. Required:
- `TARGET_PROFILE_URL`
- `OPENAI_API_KEY`
- Email settings: `SMTP_HOST`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM`, `EMAIL_TO`
- One of: `LINKEDIN_LI_AT_COOKIE` or (`LINKEDIN_EMAIL` + `LINKEDIN_PASSWORD`)

## Notes

- Scraping LinkedIn may violate LinkedIn's Terms of Service; proceed at your own risk and ensure you comply with local laws and platform terms.
- Use session cookie `li_at` from your authenticated browser to minimize friction.
- This tool stores a small `state.json` to avoid duplicate emails for the same post.
