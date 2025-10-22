from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional
from tenacity import retry, wait_exponential, stop_after_attempt
from playwright.sync_api import sync_playwright, Browser, Page
import time
import json
import re


@dataclass
class LinkedInPost:
    id: str
    url: str
    author: str
    content_text: str
    published_ts: Optional[int]


class LinkedInScraper:
    def __init__(self, li_at_cookie: Optional[str], headless: bool = True):
        self.li_at_cookie = li_at_cookie
        self.headless = headless

    def _inject_cookie_context(self, pw, browser) -> Page:
        context = browser.new_context()
        if self.li_at_cookie:
            context.add_cookies([
                {
                    "name": "li_at",
                    "value": self.li_at_cookie,
                    "domain": ".linkedin.com",
                    "path": "/",
                    "httpOnly": True,
                    "secure": True,
                    "sameSite": "Lax",
                }
            ])
        page = context.new_page()
        return page

    @retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
    def fetch_posts(self, profile_url: str, limit: int = 5) -> List[LinkedInPost]:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=self.headless)
            page = self._inject_cookie_context(pw, browser)

            # Go to profile posts tab
            posts_url = profile_url.rstrip('/') + "/recent-activity/all/"
            page.goto(posts_url, wait_until="networkidle")

            # In case LinkedIn redirects to login, wait for login or cookie to work
            if "/login" in page.url and not self.li_at_cookie:
                raise RuntimeError("Not logged in. Provide LINKEDIN_LI_AT_COOKIE for session auth.")

            # Scroll to load posts
            items: list[LinkedInPost] = []
            seen_ids: set[str] = set()
            for _ in range(20):
                self._collect_posts_from_dom(page, items, seen_ids)
                if len(items) >= limit:
                    break
                page.mouse.wheel(0, 2000)
                time.sleep(1.5)

            browser.close()
            return items[:limit]

    def _collect_posts_from_dom(self, page: Page, items: list[LinkedInPost], seen_ids: set[str]) -> None:
        cards = page.locator("article[data-urn]")
        count = cards.count()
        for i in range(count):
            card = cards.nth(i)
            urn = card.get_attribute("data-urn") or ""
            if not urn:
                continue
            if urn in seen_ids:
                continue
            seen_ids.add(urn)

            # Extract URL
            try:
                link = card.locator("a").first.get_attribute("href") or ""
            except Exception:
                link = ""
            if link and link.startswith("/"):
                link = f"https://www.linkedin.com{link}"

            # Author
            try:
                author = card.locator("span[dir='ltr']").first.inner_text().strip()
            except Exception:
                author = ""

            # Content text
            try:
                content_text = card.locator("div.update-components-text").inner_text().strip()
            except Exception:
                # fallback generic text container
                try:
                    content_text = card.locator("div.break-words").inner_text().strip()
                except Exception:
                    content_text = ""

            # Published timestamp (if present in time element)
            published_ts = None
            try:
                time_attr = card.locator("time").first.get_attribute("datetime")
                if time_attr:
                    # ISO format or epoch; try to parse epoch seconds
                    m = re.search(r"(\\d{10})", time_attr)
                    if m:
                        published_ts = int(m.group(1))
            except Exception:
                pass

            items.append(LinkedInPost(id=urn, url=link, author=author, content_text=content_text, published_ts=published_ts))
