"""
BOA-Tracker Plaid Client
Plaid API integration for transaction sync and Link flow
"""

import plaid
from plaid.api import plaid_api
from plaid.model.transactions_sync_request import TransactionsSyncRequest
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.country_code import CountryCode
from plaid.model.products import Products


class PlaidClient:
    """Plaid client for syncing transactions and managing Link flow."""

    def __init__(self, client_id: str, secret: str, environment: str = "sandbox"):
        """Initialize Plaid client.

        Note: access_token is NOT stored here — it is passed per-call so it
        can be set after the Link flow completes without restarting.
        """
        host = (
            plaid.Environment.Sandbox
            if environment == "sandbox"
            else plaid.Environment.Development
        )
        configuration = plaid.Configuration(
            host=host,
            api_key={"clientId": client_id, "secret": secret},
        )
        api_client = plaid.ApiClient(configuration)
        self.client = plaid_api.PlaidApi(api_client)

    def create_link_token(self, user_id: str = "local-user") -> str:
        """Create a Plaid Link token to initialize the Link JS widget.

        Returns the link_token string.
        """
        request = LinkTokenCreateRequest(
            client_name="BOA-Tracker",
            language="en",
            country_codes=[CountryCode("US")],
            user=LinkTokenCreateRequestUser(client_user_id=user_id),
            products=[Products("transactions")],
        )
        response = self.client.link_token_create(request)
        return response["link_token"]

    def exchange_public_token(self, public_token: str) -> str:
        """Exchange a public_token (from Link callback) for a permanent access_token.

        Returns the access_token string. Caller must save this to .env.
        """
        request = ItemPublicTokenExchangeRequest(public_token=public_token)
        response = self.client.item_public_token_exchange(request)
        return response["access_token"]

    def sync_transactions(self, access_token: str, cursor: str = None) -> dict:
        """Pull one page of transaction deltas from Plaid using cursor-based sync.

        Returns dict with keys: added, modified, removed, next_cursor, has_more.
        """
        kwargs = {"access_token": access_token}
        if cursor:
            kwargs["cursor"] = cursor

        request = TransactionsSyncRequest(**kwargs)
        response = self.client.transactions_sync(request)

        return {
            "added": response["added"],
            "modified": response["modified"],
            "removed": response["removed"],
            "next_cursor": response["next_cursor"],
            "has_more": response["has_more"],
        }

    def get_all_transactions(self, access_token: str) -> list:
        """Drain all pages until has_more is False.

        Used for full sync. Returns flat list of all added transactions.
        """
        all_added = []
        cursor = None
        while True:
            page = self.sync_transactions(access_token, cursor=cursor)
            all_added.extend(page["added"])
            cursor = page["next_cursor"]
            if not page["has_more"]:
                break
        return all_added
