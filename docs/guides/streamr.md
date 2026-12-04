# Streamr

> **Category:** depin | **Status:** Active
>
> **Website:** [streamr.network](https://streamr.network)

## Description

Streamr is a peer-to-peer real-time data network. Operators run the streamr/node Docker image, stake DATA on an Operator contract, and earn DATA from Sponsorships. It needs a DATA stake and the node's config wizard, so CashPilot tracks it rather than deploying it.

## Earning Estimates

| Metric | Value |
|--------|-------|
| Monthly range | $0 - $5 (estimate) |
| Payout methods | crypto |
| Minimum payout |  |

## Requirements

| Requirement | Value |
|-------------|-------|
| Residential IP required | No |
| VPS allowed | Not documented |
| Devices per account | Not documented |
| Devices per IP | Not documented |

## Setup

1. Follow Streamr's operator guide: deploy an Operator contract, stake DATA, run the `streamr/node` Docker image with its config wizard, and pair the node with the Operator.
2. Leave it running. CashPilot does not deploy it; it only tracks it.
3. To see it on the dashboard, run the [CashPilot host agent](../host-agent.md) on that computer: it finds the app or extension and reports whether it is running.

<!-- Everything above is derived from services/depin/streamr.yml.
     Add anything a user genuinely needs a human to explain BELOW this line:
     captcha quirks, account gotchas, what the dashboard calls things. -->
