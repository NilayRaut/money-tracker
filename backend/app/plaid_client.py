"""
BOA-Tracker Plaid Client
Plaid API integration for transaction sync
"""

import plaid
from plaid.api import plaid_api
from plaid.model.transactions import TransactionsGetRequest


class PlaidClient:
    """Plaid client for syncing transactions"""

    def __init__(self, client_id: str, secret: str, access_token: str, environment: str = "sandbox"):
        """Initialize Plaid client"""
        configuration = plaid.Configuration(
            host=plaid.Environment.Sandbox if environment == "sandbox" else plaid.Environment.Development,
            api_key={
                "clientId": client_id,
                "secret": secret,
            }
        )
        self.api_client = plaid_api.PlaidApi(configuration)
        self.access_token = access_token

    async def sync_transactions(self, cursor: str = None, count: int = 100):
        """Sync transactions from Plaid"""
        request = TransactionsGetRequest(
            access_token=self.access_token,
            cursor=cursor,
            count=count,
        )
        response = self.api_client.transactions_get(request)
        return response

    def get_transactions(self):
        """Get all transactions (for initial sync)"""
        transactions = []
        cursor = None
        while True:
            response = self.sync_transactions(cursor=cursor, count=500)
            transactions.extend(response['transactions'])
            cursor = response.get('next_cursor')
            if not cursor:
                break
        return transactions


# Plaid client will be fully implemented in Phase 2
