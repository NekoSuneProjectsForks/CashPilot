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
Silicon) needs AMD64 emulation. CashPilot detects the Docker daemon's architecture
and selects `linux/amd64` on ARM64 for the image pull and container creation. Compose
exports also set the platform for ARM64 or when no target is specified.

On ARM64 Linux, enable AMD64 emulation on the Docker host before deploying. If you
use Dockge's emulation installer, it must target the same Docker daemon. Otherwise,
you can register QEMU there with `docker run --privileged --rm tonistiigi/binfmt --install amd64`.
See [ARM](../arm.md). If Docker reports an exec format error or cannot execute
`/usr/bin/tini`, check the host's AMD64 emulation first.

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

### 4. Your node wallet: back it up and open it

The node makes its own wallet on first start, and its TFUEL lands there. CashPilot
never reads, stores or shows the private key: the dashboard only knows the public
address. Getting at the wallet is done on the machine itself:

1. **Address** (public, safe to share):

   ```bash
   curl -s -X POST -H 'Content-Type: application/json' \
     --data '{"jsonrpc":"2.0","method":"edgecore.GetStatus","params":[],"id":1}' \
     http://localhost:17888/rpc
   ```

2. **Find the encrypted key file.** The keystore is in `edgecore/key/encrypted` under the
   node's data, named after the address. In the CashPilot container:

   ```bash
   docker exec cashpilot-theta-edge ls /edgelauncher/data/mainnet/edgecore/key/encrypted
   ```

   (With Theta's own compose file, which mounts `~/.edgelauncher`, it is
   `~/.edgelauncher/edgecore/key/encrypted` on the host.)

3. **Copy it off the box** and keep it with the node password, offline:

   ```bash
   docker cp cashpilot-theta-edge:/edgelauncher/data/mainnet/edgecore/key/encrypted/<file> ./theta-edge-wallet.json
   chmod 600 ./theta-edge-wallet.json
   ```

4. **Open it in Theta Wallet** ([wallet.thetatoken.org](https://wallet.thetatoken.org)): unlock with the
   keystore file and the node password, then send the TFUEL wherever you like. If the
   wallet refuses the file, keep the backup anyway: the node can still be restored from
   the data volume and the password.

5. **Staking to it as an Elite Edge Node:** `edgecore.GetEdgeNodeSummary` (same RPC)
   returns the node summary that Theta Wallet asks for when you stake TFUEL to an Edge Node.

Anyone with the key file and the password owns the TFUEL. Never paste either into
CashPilot, a chat, or a website other than Theta Wallet.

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
