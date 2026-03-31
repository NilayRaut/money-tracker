"""
BOA-Tracker Alerts
Alert engine for budget checks and email notifications
"""

import resend
from datetime import datetime


class AlertEngine:
    """Alert engine for budget monitoring and email notifications."""

    def __init__(self, api_key: str, from_email: str, alert_email: str):
        resend.api_key = api_key  # module-level assignment — correct for resend 0.8.0
        self.from_email = from_email
        self.alert_email = alert_email
        self.sent_alerts: set = set()

    def check_monthly_budget(
        self, total_spent: float, monthly_budget: float, warn_threshold: float
    ) -> bool:
        if total_spent >= monthly_budget * warn_threshold:
            key = f"monthly_budget_{datetime.now().strftime('%Y-%m')}"
            if key not in self.sent_alerts:
                self.send_monthly_alert(total_spent, monthly_budget, warn_threshold)
                self.sent_alerts.add(key)
                return True
        return False

    def check_weekly_takeout(
        self, food_spent: float, weekly_limit: float, warn_threshold: float
    ) -> bool:
        if food_spent >= weekly_limit * warn_threshold:
            key = f"weekly_takeout_{datetime.now().strftime('%Y-%W')}"
            if key not in self.sent_alerts:
                self.send_takeout_alert(food_spent, weekly_limit, warn_threshold)
                self.sent_alerts.add(key)
                return True
        return False

    def check_large_transaction(
        self, amount: float, category: str, merchant: str
    ) -> bool:
        if amount > 100 and category in ["Shopping", "Takeout/Delivery"]:
            key = f"large_txn_{datetime.now().strftime('%Y%m%d%H%M%S')}_{merchant}"
            if key not in self.sent_alerts:
                self.send_large_transaction_alert(amount, category, merchant)
                self.sent_alerts.add(key)
                return True
        return False

    def send_monthly_alert(self, spent: float, budget: float, threshold: float):
        self.send_email(
            f"heads up — monthly spend at ${spent:.2f} (${budget:.2f} limit)",
            f"You've spent ${spent:.2f} this month ({spent / budget * 100:.0f}% of ${budget:.2f}).\n\nWatch spending this week.",
        )

    def send_takeout_alert(self, spent: float, limit: float, threshold: float):
        self.send_email(
            f"heads up — takeout at ${spent:.2f} (${limit:.2f} limit)",
            f"You've spent ${spent:.2f} on takeout this week ({spent / limit * 100:.0f}% of ${limit:.2f}).\n\nTry cooking more meals this week.",
        )

    def send_large_transaction_alert(self, amount: float, category: str, merchant: str):
        self.send_email(
            f"heads up — ${amount:.2f} at {merchant}",
            f"Large {category} charge of ${amount:.2f} at {merchant}.\n\nMake sure this was intentional.",
        )

    def send_email(self, subject: str, body: str):
        """Send email via resend.Emails.send() — synchronous in resend 0.8.0."""
        try:
            resend.Emails.send({
                "from": self.from_email,
                "to": [self.alert_email],
                "subject": subject,
                "text": body,
            })
            print(f"Email sent: {subject}")
        except Exception as e:
            print(f"Email error: {e}")
