"""
BOA-Tracker Categorization
Claude API integration for merchant categorization
"""

from anthropic import Anthropic

# Categories for categorization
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
    """Claude API client for merchant categorization"""

    def __init__(self, api_key: str):
        """Initialize Claude client"""
        self.client = Anthropic(api_key=api_key)

    def clean_merchant_name(self, raw_name: str) -> str:
        """Clean merchant name by removing noise"""
        # Remove transaction codes (e.g., #4821)
        import re
        cleaned = re.sub(r'#\d+', '', raw_name)
        
        # Remove location suffixes (e.g., BOSTON, NYC)
        cleaned = re.sub(r'\s+(BOSTON|NYC|CHICAGO|LA|SF|SEATTLE|DENVER|ATLANTA|MIAMI|DALLAS|HOUSTON|PHOENIX|SAN\s+DIEGO)\s*$', '', cleaned, flags=re.IGNORECASE)
        
        # Standardize separators
        cleaned = re.sub(r'\s*[*]\s*', ' - ', cleaned)
        cleaned = re.sub(r'\s*[*]\s*', ' - ', cleaned)
        
        # Remove special characters
        cleaned = re.sub(r'[^\w\s\-]', '', cleaned)
        
        return cleaned.strip()

    async def batch_categorize(self, merchants: list[str]) -> dict[str, str]:
        """Categorize a batch of merchants (max 25 per call)"""
        if not merchants:
            return {}
        
        prompt = f"""Categorize these merchants into one of these categories: {', '.join(CATEGORIES)}

Merchants:
{chr(10).join(f"- {merchant}" for merchant in merchants)}

Return a JSON object with merchant names as keys and categories as values.
Only return the JSON object, no other text."""

        try:
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Parse response
            import json
            result = json.loads(response.content[0].text)
            return result
        except Exception as e:
            print(f"Error categorizing merchants: {e}")
            return {merchant: "Other" for merchant in merchants}


# Categorizer will be fully implemented in Phase 3
