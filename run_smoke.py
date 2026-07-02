import time
from typing import Any, Dict, List, Optional

import requests


class ObserverClient:
    def __init__(self, rpc_url: str, code: str = "betsbetspcas", scope: str = "betsbetspcas"):
        self.rpc_url = rpc_url.rstrip("/")
        self.code = code
        self.scope = scope

    def get_table_rows(
        self,
        table: str,
        lower_bound: Optional[int] = None,
        upper_bound: Optional[int] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        payload = {
            "json": True,
            "code": self.code,
            "scope": self.scope,
            "table": table,
            "limit": limit,
        }
        if lower_bound is not None:
            payload["lower_bound"] = str(lower_bound)
        if upper_bound is not None:
            payload["upper_bound"] = str(upper_bound)

        response = requests.post(
            f"{self.rpc_url}/v1/chain/get_table_rows",
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()["rows"]

    def find_market(self, event_id: int, is_live: bool) -> Dict[str, Any]:
        rows = self.get_table_rows("markets", limit=1000)
        for row in rows:
            if row["event_id"] == event_id and bool(row["is_live"]) == bool(is_live):
                return row
        raise AssertionError(f"Market not found for event_id={event_id}, is_live={is_live}")

    def get_market_by_pk(self, market_id: int) -> Dict[str, Any]:
        rows = self.get_table_rows("markets", lower_bound=market_id, upper_bound=market_id, limit=1)
        if not rows:
            raise AssertionError(f"Market with id={market_id} not found")
        return rows[0]

    def snapshot_market(self, market_row: Dict[str, Any]) -> Dict[str, Any]:
        keys = [
            "id",
            "event_id",
            "is_live",
            "outcomes_count",
            "favorite_outcome",
            "outcome1_total",
            "outcome2_total",
            "outcome3_total",
            "total_active_amount",
            "previous_outcome1_ratio_bp",
            "previous_outcome2_ratio_bp",
            "previous_outcome3_ratio_bp",
            "outcome1_ratio_bp",
            "outcome2_ratio_bp",
            "outcome3_ratio_bp",
            "previous_outcome1_coefficient_x100",
            "previous_outcome2_coefficient_x100",
            "previous_outcome3_coefficient_x100",
            "outcome1_base_coefficient_x100",
            "outcome2_base_coefficient_x100",
            "outcome3_base_coefficient_x100",
            "outcome1_coefficient_x100",
            "outcome2_coefficient_x100",
            "outcome3_coefficient_x100",
            "outcome1_max_bet",
            "outcome2_max_bet",
            "outcome3_max_bet",
            "engine_started",
            "updated_at",
        ]
        return {k: market_row.get(k) for k in keys}

    def wait_market_change(
        self,
        market_id: int,
        before_snapshot: Dict[str, Any],
        timeout_sec: int = 20,
        poll_sec: float = 0.5,
    ) -> Dict[str, Any]:
        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            current = self.snapshot_market(self.get_market_by_pk(market_id))
            if current != before_snapshot:
                return current
            time.sleep(poll_sec)
        raise AssertionError(f"Market {market_id} did not change within {timeout_sec} seconds")
