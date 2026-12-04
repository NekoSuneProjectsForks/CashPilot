# Evolving Edge

> **Category:** bandwidth | **Status:** Active
>
> **Website:** [evolvingedge.ai](https://evolvingedge.ai)

## Description

Evolving Edge is a city-level CDN: an edge node caches and serves content to nearby users from spare storage and bandwidth and earns cash payments. US residents only. The official eecdn/ee-cdn-edge image (amd64 and arm64) runs from Evolving Edge's own compose file, which keeps the node's identity; you approve the device from a pairing code in its logs.

## Earning Estimates

| Metric | Value |
|--------|-------|
| Monthly range | $0 - $10 (estimate) |
| Payout methods | bank |
| Minimum payout |  |

## Requirements

| Requirement | Value |
|-------------|-------|
| Residential IP required | Yes |
| VPS allowed | Not documented |
| Devices per account | Not documented |
| Devices per IP | Not documented |

## Setup

1. Create an operator account at [portal.3dge.app](https://portal.3dge.app) (US residents only).
2. On the machine, download Evolving Edge's compose file under its own name and start it:
   `curl -fsSL https://cp.3dge.app/docker-compose.yml -o evolving-edge-compose.yml && docker compose -f evolving-edge-compose.yml up -d`
3. Run `docker compose -f evolving-edge-compose.yml logs -f edge-node`, open the pairing URL it prints, and approve the device.
4. Keep the compose file as it is: its volume, fixed hostname and machine-ID file are the node's identity.

CashPilot does not deploy it: the deploy cannot mount the machine-ID file yet.

<!-- Everything above is derived from services/bandwidth/evolving-edge.yml.
     Add anything a user genuinely needs a human to explain BELOW this line:
     captcha quirks, account gotchas, what the dashboard calls things. -->
