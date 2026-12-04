"""Theta Edge Node collector.

An Edge Node earns TFUEL into its own wallet: the address its RPC reports
(``edgecore.GetStatus`` on port 17888 answers ``result.address``). This reads
that address's TFUEL balance on Theta mainnet through app/onchain.py, keyless
and read-only. Nothing here can move funds.

The balance is the node wallet's whole balance, so a transfer out of it reads
as a payout and a transfer in reads as earnings, the same as any wallet a
service pays into.

An unreachable chain is an error, never a balance of 0 (app/onchain.py).
"""

from __future__ import annotations

import logging

from app import onchain
from app.collectors import base
from app.collectors.base import BaseCollector, EarningsResult

logger = logging.getLogger(__name__)


class ThetaEdgeCollector(BaseCollector):
    """The TFUEL balance of one Theta Edge Node's wallet."""

    platform = "theta-edge"

    def __init__(self, address: str) -> None:
        super().__init__()
        self.address = (address or "").strip()

    def _fail(self, error: str, kind: str | None = None) -> EarningsResult:
        return EarningsResult(platform=self.platform, balance=0.0, currency="TFUEL", error=error, error_kind=kind)

    async def collect(self) -> EarningsResult:
        if not onchain.address_looks_valid("theta", self.address):
            return self._fail(
                "This is not a Theta address (0x and 40 hex characters), so it was not sent to the chain. "
                "Use the address your Edge Node's GetStatus reports.",
                base.KIND_AUTH,
            )
        try:
            result = await onchain.balance("theta", self.address, client=self._get_client())
        except Exception as exc:  # noqa: BLE001 - reported, never a zero
            base.log_failure(logger, "Theta", exc)
            return self._fail(base.describe_exception(exc), base.classify_exception(exc))
        if result.get("state") != onchain.KNOWN or result.get("amount") is None:
            return self._fail(f"Could not read the node's TFUEL balance: {result.get('detail') or 'unknown'}")
        return EarningsResult(
            platform=self.platform,
            balance=float(result["amount"]),
            currency="TFUEL",
            payout_address=self.address,
        )
