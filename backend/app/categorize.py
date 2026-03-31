"""
BOA-Tracker Categorization
Claude API integration for merchant categorization
"""

import json
import re

from anthropic import Anthropic

CATEGORIES = [
    "Takeout/Delivery",
    "Groceries",
    "Transport",
    "Subscriptions",
    "Health",
    "Utilities",
    "Rent",
    "Income",
    "ATM",
    "Shopping",
    "Other",
]


class Categorizer:
    """Merchant categorizer using Claude Messages API."""

    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)

    def clean_merchant_name(self, raw: str) -> str:
        """Strip noise from raw Plaid merchant name."""
        s = re.sub(r'#\d+', '', raw)
        s = re.sub(
            r'\s+(BOSTON|NYC|CHICAGO|LA|SF|SEATTLE|DENVER|ATLANTA|MIAMI'
            r'|DALLAS|HOUSTON|PHOENIX|SAN\s+DIEGO)\s*$',
            '', s, flags=re.IGNORECASE,
        )
        s = re.sub(r'\s*\*\s*', ' - ', s)
        s = re.sub(r'[^\w\s\-]', '', s)
        return s.strip()

    def batch_categorize(self, merchants: list) -> dict:
        """Categorize up to 25 merchants in one API call.

        Synchronous. Returns {merchant_name: category_string}.
        Only merchant names are sent — no amounts or account data.
        """
        if not merchants:
            return {}

        prompt = (
            f"Categorize these merchants into exactly one of: {', '.join(CATEGORIES)}\n\n"
            + "\n".join(f"- {m}" for m in merchants)
            + "\n\nReturn only a valid JSON object mapping merchant names to categories. "
            "No markdown, no explanation, just the JSON object."
        )

        try:
            response = self.client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text.strip()
            # Extract JSON object even if Claude wraps it in markdown code fences
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if not match:
                raise ValueError(f"No JSON object found in response: {text[:200]}")
            return json.loads(match.group())
        except Exception as e:
            print(f"Categorization error: {e}")
            return {m: "Other" for m in merchants}
