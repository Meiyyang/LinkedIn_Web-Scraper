from __future__ import annotations

from .config import get_settings
from .scraper import LinkedInScraper
from .summarizer import PostSummarizer
from .mailer import send_email
from .state import load_sent_ids, save_sent_ids

from html import escape


def build_email_html(items):
    parts = [
        "<h2>LinkedIn 貼文摘要</h2>",
        "<ol>",
    ]
    for s in items:
        keywords = ", ".join(s.keywords) if s.keywords else ""
        parts.append(
            f"<li><p><b>作者:</b> {escape(s.author)}<br><b>連結:</b> <a href='{escape(s.url)}'>{escape(s.url)}</a></p>"
            f"<pre style='white-space:pre-wrap;font-family:inherit;'>{escape(s.summary)}</pre>"
            f"<p><b>Keywords:</b> {escape(keywords)}</p></li>"
        )
    parts.append("</ol>")
    return "\n".join(parts)


def main():
    settings = get_settings()

    scraper = LinkedInScraper(li_at_cookie=settings.linkedin_li_at_cookie, headless=settings.headless)
    posts = scraper.fetch_posts(settings.target_profile_url, limit=settings.post_limit)

    sent_ids = load_sent_ids()
    new_posts = [p for p in posts if p.id not in sent_ids]

    if not new_posts:
        print("No new posts.")
        return

    summarizer = PostSummarizer(api_key=settings.openai_api_key)
    summarized = [
        summarizer.summarize(p.id, p.url, p.author, p.content_text)
        for p in new_posts
    ]

    html = build_email_html(summarized)
    subject = f"LinkedIn 摘要 ({len(summarized)} 篇)"

    send_email(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_username=settings.smtp_username,
        smtp_password=settings.smtp_password,
        email_from=settings.email_from,
        email_to=settings.email_to,
        subject=subject,
        html_body=html,
    )

    # Update state
    for p in new_posts:
        sent_ids.add(p.id)
    save_sent_ids(sent_ids)


if __name__ == "__main__":
    main()
