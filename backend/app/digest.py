"""
BOA-Tracker Weekly Digest
Weekly summary generator and email sender
"""

from datetime import datetime, timedelta


class DigestGenerator:
    """Generate weekly digest emails"""

    def __init__(self):
        """Initialize digest generator"""
        pass

    def generate_weekly_digest(
        self,
        week_start: datetime,
        week_end: datetime,
        total_spent: float,
        last_week_spent: float,
        takeout_spent: float,
        takeout_limit: float,
        category_breakdown: dict[str, float],
        biggest_change: dict[str, any],
        projection: float
    ) -> tuple[str, str]:
        """Generate weekly digest email subject and body"""
        
        # Calculate week-over-week change
        change = total_spent - last_week_spent
        change_percent = (change / last_week_spent * 100) if last_week_spent > 0 else 0
        
        # Format dates
        week_str = week_start.strftime("%b %d") + "–" + week_end.strftime("%d %b")
        
        # Generate subject
        subject = f"weekly digest: {week_str}"
        
        # Generate body
        body = f"""week of {week_str}

spent:        ${total_spent:.2f}  (last week: ${last_week_spent:.2f}, {change:+.2f})
takeout:       ${takeout_spent:.2f}  ← close to your ${takeout_limit:.2f} limit
"""
        
        # Add category breakdown
        for category, amount in category_breakdown.items():
            if amount > 0:
                body += f"{category.lower()}:     ${amount:.2f}\n"
        
        # Add biggest change
        if biggest_change:
            body += f"\nbiggest change: {biggest_change['category'].lower()} {biggest_change['change']:+.2f} vs last week\n"
        
        # Add insight
        if takeout_spent >= takeout_limit * 0.8:
            body += f"you ordered out {int(takeout_spent/25)} times. try cooking 2 of those next week.\n"
        
        # Add projection
        body += f"\non track for ${projection:.2f} this month. {self.get_projection_message(projection)}."
        
        return subject, body

    def get_projection_message(self, projection: float, monthly_budget: float = 1200.0) -> str:
        """Get projection message based on spending"""
        if projection > monthly_budget:
            over = projection - monthly_budget
            return f"you'll overspend by ${over:.2f} by month end"
        elif projection > monthly_budget * 0.9:
            return "barely under. watch it."
        else:
            return "looking good!"

    def calculate_category_breakdown(self, transactions: list) -> dict[str, float]:
        """Calculate spending by category"""
        breakdown = {}
        for transaction in transactions:
            category = transaction.get('category', 'Other')
            amount = float(transaction.get('amount', 0))
            if amount > 0:  # Only count expenses
                breakdown[category] = breakdown.get(category, 0) + amount
        return breakdown

    def find_biggest_change(self, current_week: dict, last_week: dict) -> dict[str, any]:
        """Find the category with biggest week-over-week change"""
        biggest_change = {
            'category': 'None',
            'change': 0,
            'percent': 0
        }
        
        for category in set(list(current_week.keys()) + list(last_week.keys())):
            current = current_week.get(category, 0)
            last = last_week.get(category, 0)
            change = current - last
            percent = (change / last * 100) if last > 0 else 0
            
            if abs(change) > abs(biggest_change['change']):
                biggest_change = {
                    'category': category,
                    'change': change,
                    'percent': percent
                }
        
        return biggest_change


# Digest generator will be fully implemented in Phase 5
