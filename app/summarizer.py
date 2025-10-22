from __future__ import annotations

from dataclasses import dataclass
from typing import List
import os
from openai import OpenAI


@dataclass
class SummarizedPost:
    id: str
    url: str
    author: str
    summary: str
    keywords: List[str]


class PostSummarizer:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    def summarize(self, id: str, url: str, author: str, content: str) -> SummarizedPost:
        prompt = (
            "You are an expert assistant. Summarize the LinkedIn post clearly in Traditional Chinese (zh-TW) in 3-4 bullet points. "
            "Then provide 6-10 concise keywords in Chinese suitable as labels. "
            "Original post content follows:\n\n" + content
        )

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You produce concise, faithful summaries and relevant keywords."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        text = response.choices[0].message.content.strip()

        # naive split
        if "keywords:" in text.lower():
            parts = text.splitlines()
            bullets = []
            keys = []
            in_keywords = False
            for line in parts:
                if "keywords" in line.lower():
                    in_keywords = True
                    continue
                if in_keywords:
                    cleaned = line.strip("- • ").strip()
                    if cleaned:
                        keys.extend([k.strip() for k in cleaned.split(",") if k.strip()])
                else:
                    if line.strip():
                        bullets.append(line)
            summary = "\n".join(bullets).strip()
            keywords = [k for k in keys if k]
        else:
            # fallback: last line keywords comma separated
            lines = text.splitlines()
            summary = "\n".join(lines[:-1]).strip() if len(lines) > 1 else text
            keywords = [k.strip() for k in lines[-1].split(",") if k.strip()] if len(lines) > 1 else []

        return SummarizedPost(id=id, url=url, author=author, summary=summary, keywords=keywords)
