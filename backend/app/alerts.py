"""
BOA-Tracker Alerts
Alert engine for budget checks and email notifications
"""

import resend
from datetime import datetime, timedelta


class AlertEngine:
    """Alert engine for budget monitoring"""

    def __init__(self, api_key: str, from_email: str, alert_email: str):
        """Initialize Resend client"""
        self.resend = resend.Resend(api_key=api_key)
        self.from_email = from_email
        self.alert_email = alert_email
        self.sent_alerts = set()  # Track sent alerts to prevent spamming

    async def check_monthly_budget(self, total_spent: float, monthly_budget: float, warn_threshold: float) -> bool:
        """Check if monthly budget threshold crossed"""
        threshold = monthly_budget * warn_threshold
        if total_spent >= threshold:
            alert_key = f"monthly_budget_{datetime.now().strftime('%Y-%m')}"
            if alert_key not in self.sent_alerts:
                await self.send_monthly_alert(total_spent, monthly_budget, threshold)
                self.sent_alerts.add(alert_key)
                return True
        return False

    async def check_weekly_takeout(self, food_spent: float, weekly_limit: float, warn_threshold: float) -> bool:
        """Check if weekly takeout threshold crossed"""
        threshold = weekly_limit * warn_threshold
        if food_spent >= threshold:
            alert_key = f"weekly_takeout_{datetime.now().strftime('%Y-%W')}"
            if alert_key not in self.sent_alerts:
                await self.send_takeout_alert(food_spent, weekly_limit, threshold)
                self.sent_alerts.add(alert_key)
                return True
        return False

    async def check_large_transaction(self, amount: float, category: str, merchant: str) -> bool:
        """Check if large transaction alert needed (> $100 in Shopping/Takeout)"""
        if amount > 100 and category in ["Shopping", "Takeout/Delivery"]:
            alert_key = f"large_transaction_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            if alert_key not in self.sent_alerts:
                await self.send_large_transaction_alert(amount, category, merchant)
                self.sent_alerts.add(alert_key)
                return True
        return False

    async def send_monthly_alert(self, spent: float, budget: float, threshold: float):
        """Send monthly budget alert"""
        subject = "⚠️ heads up — monthly budget at ${:.2f} (${:.2f} limit)".format(spent, budget)
        body = f"""You've spent ${spent:.2f} this month, which is {spent/budget*100:.0f}% of your ${budget:.2f} budget.

You're getting close to your limit. Watch your spending this week.
"""
        await self.send_email(subject, body)

    async def send_takeout_alert(self, spent: float, limit: float, threshold: float):
        """Send weekly takeout alert"""
        subject = "⚠️ heads up — takeout at ${:.2f} (${:.2f} limit)".format(spent, limit)
        body = f"""You've spent ${spent:.2f} on takeout this week, which is {spent/limit*100:.0f}% of your ${limit:.2f} limit.

You're getting close to your weekly takeout limit. Try cooking at home a few more times this week.
"""
        await self.send_email(subject, body)

    async def send_large_transaction_alert(self, amount: float, category: str, merchant: str):
        """Send large transaction alert"""
        subject = "⚠️ heads up — large ${:.2f} transaction at {}".format(amount, merchant)
        body = f"""You just spent ${amount:.2f} at {merchant} in the {category} category.

This is a larger than usual expense. Make sure it was intentional.
"""
        await self.send_email(subject, body)

    async def send_email(self, subject: str, body: str):
        """Send email via Resend"""
        try:
            params = {
                "from": self.from_email,
                "to": [self.alert_email],
                "subject": subject,
                "text": body,
            }
            self.resend.Emails.send(params)
            print(f"Email sent: {subject}")
        except Exception as e:
            print(f"Error sending email: {e}")


# Alert engine will be fully implemented in Phase 5
