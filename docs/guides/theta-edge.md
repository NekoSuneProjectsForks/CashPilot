# Theta Edge Node

> **Category:** DePIN | **Status:** Active
>
> **Website:** [https://thetatoken.org](https://thetatoken.org)

## Description

Theta Network is an established decentralized video delivery and AI compute network (since 2018). Users run Edge Nodes sharing bandwidth, storage, and compute power. Major content partnerships. Earns TFUEL tokens.

## Earning Estimates

| Metric | Value |
|--------|-------|
| Monthly range | $0 - $10 (estimate) |
| Per | node |
| Minimum payout |  |
| Payout frequency | Continuous |
| Payment methods | Crypto |

> Desktop app only. Earnings depend on resources and location. Major partnerships, listed on all exchanges.

## Requirements

| Requirement | Value |
|-------------|-------|
| Residential IP | No |
| Minimum bandwidth | None |
| GPU required | No |
| Minimum storage | None |
| Supported platforms | Windows, Macos, Linux |

## Setup Instructions

### 1. Create an account

Sign up at [Theta Edge Node](https://thetatoken.org).

### 2. Deploy it

Pick **Theta Edge Node** in the catalog and set a **Node password**. CashPilot runs
Theta Labs' own `thetalabsorg/edgelauncher_mainnet` image with a terminal attached (as
Theta's compose file does), the data volume `theta-edge-data`, and ports 15888, 17888
and 17935.

The image is built for **amd64 only**. An ARM64 machine (Raspberry Pi 4/5, Apple
Silicon) runs it under emulation, slower but it works: install QEMU's binfmt handlers
once with `docker run --privileged --rm tonistiigi/binfmt --install amd64`. See
[ARM](../arm.md). The deploy dialog warns about the missing ARM build; deploy anyway.

**Back up the data volume and the password.** The node's wallet key lives in the volume,
locked by the password, and that wallet is where its TFUEL lands.

### 3. Track earnings

Rewards are TFUEL for tasks the node completes (video transcoding, compute), paid into
the node's own wallet in batches. Get the wallet address from the node's RPC:

```bash
curl -s -X POST -H 'Content-Type: application/json' \
  --data '{"jsonrpc":"2.0","method":"edgecore.GetStatus","params":[],"id":1}' \
  http://localhost:17888/rpc
```

Copy `result.address` (0x...) into **Settings → Earnings collection → Theta Edge Node**.
CashPilot reads that address's TFUEL balance on Theta mainnet through Theta Labs' public
Ethereum RPC (`eth_getBalance`, chain 361), so the balance history and the TFUEL→USD
value appear on the dashboard. Other RPC methods (`edgecore.GetVersion`,
`edgecore.GetPeers`, `edgecore.GetEdgeNodeSummary`) are useful for checking the node.

## Docker Configuration

- **Image:** `thetalabsorg/edgelauncher_mainnet`
- **Platforms:** linux/amd64 (ARM64 under emulation)

### Environment Variables

| Variable | Label | Required | Secret | Description |
|----------|-------|:--------:|:------:|-------------|
| `EDGELAUNCHER_CONFIG_PATH` | Config path | Yes | No | Where the node keeps its keys and settings inside the container (default: `/edgelauncher/data/mainnet`) |
| `PASSWORD` | Node password | Yes | Yes | The password that encrypts this Edge Node's key |

### Ports

- `15888:15888`, `17888:17888` (RPC), `17935:17935`

### Volumes

- `theta-edge-data:/edgelauncher/data/mainnet` (the node's wallet key: back it up)
