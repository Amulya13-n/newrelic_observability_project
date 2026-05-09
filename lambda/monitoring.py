import logging
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger()

GRAPHQL_URL = "https://api.newrelic.com/graphql"


def _build_http_client(api_key: str) -> requests.Session:
    session = requests.Session()

    retry_config = Retry(
        total=3,
        backoff_factor=0.4,
        status_forcelist=[429, 500, 502, 503, 504],
    )

    adapter = HTTPAdapter(max_retries=retry_config)
    session.mount("https://", adapter)

    session.headers.update(
        {
            "API-Key": api_key,
            "Content-Type": "application/json",
        }
    )

    return session


class MonitoringPolicyGateway:
    def __init__(self, api_key: str) -> None:
        self.client = _build_http_client(api_key)

    def _execute(
        self,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        response = self.client.post(
            GRAPHQL_URL,
            json={"query": query, "variables": variables},
            timeout=10,
        )

        if response.status_code != 200:
            logger.error(
                "newrelic_call_failed status=%s body=%s",
                response.status_code,
                response.text,
            )
            response.raise_for_status()

        return response.json()

    def has_policy(self, account_id: int, policy_name: str) -> bool:
        query = """
        query($accountId: Int!, $name: String!) {
          actor {
            account(id: $accountId) {
              alerts {
                policiesSearch(searchCriteria: {name: $name}) {
                  policies { id }
                }
              }
            }
          }
        }
        """

        data = self._execute(
            query,
            {"accountId": account_id, "name": policy_name},
        )

        policies = (
            data.get("data", {})
            .get("actor", {})
            .get("account", {})
            .get("alerts", {})
            .get("policiesSearch", {})
            .get("policies", [])
        )

        return bool(policies)

    def create_policy(self, account_id: int, policy_name: str) -> None:
        mutation = """
        mutation CreatePolicy($accountId: Int!, $name: String!) {
          alertsPolicyCreate(accountId: $accountId, policy: {name: $name}) {
            id
          }
        }
        """

        self._execute(
            mutation,
            {"accountId": account_id, "name": policy_name},
        )