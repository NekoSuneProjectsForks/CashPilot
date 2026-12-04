# Passive earning options for 2027 planning

Checked on **4 December 2026** against provider documentation, release pages,
or network activity. Rewards depend on eligibility and demand. Recheck the
provider's terms, network and payout route before buying hardware or collateral.

## Docker options

| Option | Payout and requirements | Setup |
| --- | --- | --- |
| NKN | NKN for eligible network participation. Requires reachable ports, persistent wallet storage and node ID registration. The official image supports native ARM64 and AMD64. | [NKN Compose setup](#nkn-in-docker) |
| Storj | USDC on Ethereum for occupied storage and traffic. Needs a node identity, port forwarding and at least 500 GB of free space. Storj recommends 2 TB. | [CashPilot guide](guides/storj.md) · [Requirements](https://storj.dev/node/get-started/prerequisites) · [Payout rates](https://storj.dev/node/payouts) |
| MystNodes | MYST for routed traffic. The provider recommends verified B2B traffic for operators who want tighter traffic controls. | [CashPilot guide](guides/mysterium.md) · [Provider earnings guide](https://help.mystnodes.com/en/articles/8005135-how-can-i-maximise-my-earning-potential) |
| Sentinel dVPN | P2P for paid VPN traffic. Needs a reachable host and a P2P balance for fees. The provider recommends starting with at least 50 P2P in the node account. | [CashPilot guide](guides/sentinel-dvpn.md) · [Official setup](https://docs.sentinel.co/dvpn-nodes/setup) · [Reward rules](https://docs.sentinel.co/dvpn-nodes/earnings) |
| PacketStream | USD via PayPal for metered traffic. The published rate is $0.10 per GB with a $5 cashout minimum. Verify the image architecture before deploying. | [CashPilot guide](guides/packetstream.md) · [Packeter program](https://packetstream.io/share-bandwidth) |
| Traffmonetizer | Residential bandwidth payouts. A separate provider tag supports ARM64. Check permitted networks and current payout options. | [CashPilot guide](guides/traffmonetizer.md) · [Official image](https://hub.docker.com/r/traffmonetizer/cli_v2) |
| Sia hostd | Siacoin from storage contracts. Needs disks, reachable ports, and Siacoin for fees and contract collateral. | [CashPilot guide](guides/sia-hostd.md) · [Official hosting setup](https://sia.tech/provide-storage) |
| Theta Edge Node | TFUEL for completed jobs. Needs a persistent volume, node password, and AMD64 emulation on ARM64 hosts. | [CashPilot guide](guides/theta-edge.md) |

Storj publishes **$1.35 per occupied TB per month** for storage, plus eligible
traffic. A fully occupied 8 TB would generate $10.80 a month from storage
before costs. New nodes can take time to fill. See the
[published payout rates and thresholds](https://storj.dev/node/payouts).

### NKN in Docker

The [official NKN explorer](https://explorer.nkn.org/) reported live nodes
on 4 December 2026. The [upstream instructions](https://github.com/nknorg/nkn#join-the-mainnet)
document Docker setup and public reachability. The image index below
contains Linux ARM64, AMD64 and ARMv6 builds. Use a dedicated stack directory
for this standalone Docker or Dockge deployment.

```yaml
services:
  nkn:
    image: nknorg/nkn@sha256:9a96013030545d71bdacee29922bb412a01bb71325ce246c36fb13623dfed07a
    restart: unless-stopped
    ports:
      - "30001-30005:30001-30005/tcp"
    volumes:
      - ./data:/nkn/data
```

1. Save the Compose file. From its directory, copy the official mainnet
   config on a fresh install. The command refuses to overwrite an existing config.

    ```sh
    mkdir -p -m 700 data
    (set -C; docker compose run --rm --no-deps -T --entrypoint cat nkn /nkn/config.mainnet.json > data/config.json)
    ```

2. Set `BeneficiaryAddr` in `data/config.json` to the public address of a
   separate wallet you control on **NKN mainnet**. Set `NAT` to `false` when
   forwarding ports manually.
3. Forward TCP ports 30001–30005 to the Docker host using matching port
   numbers. Leave the web GUI port 30000 unpublished.
4. Run `docker compose up -d` and check `docker compose logs -f nkn`. The
   image generates the node wallet and password on first start. Keep one
   wallet per node and back up `data/wallet.json` and `data/wallet.pswd`.
5. Check sync, reachability and node ID registration before expecting
   rewards. NKN's [registration rules](https://github.com/nknorg/nkn/blob/master/config/config.go)
   define a 10 NKN minimum registration fee at current block heights.
   Check registration options and the current fee before funding the node.

## Masternodes, compute and sensors

| Option | Requirements | Operator reference |
| --- | --- | --- |
| Dash masternode | 1,000 DASH collateral for a standard masternode. | [Setup](https://docs.dash.org/en/stable/docs/user/masternodes/setup.html) · [Core releases](https://github.com/dashpay/dash/releases) |
| Firo masternode | 1,000 FIRO collateral. Use the current Core release. | [Masternode FAQ](https://firo.org/about/faq/index.html) · [Core releases](https://github.com/firoorg/firo/releases) |
| PIVX masternode | 10,000 PIV collateral and a Linux node controlled from a separate wallet. | [Setup](https://docs.pivx.org/masternodes/masternodes) · [Chain explorer](https://explorer.duddino.com/) |
| Flux Cumulus | 1,000 FLUX collateral, four CPU threads, 8 GB RAM and 220 GB SSD/NVMe at the base tier. | [Flux node tiers](https://web.app.runonflux.io/nodes) |
| Pocket Network supplier | Official docs list a 59,500 POKT minimum supplier stake. Payment depends on serving and proving valid relays. | [Tokenomics](https://docs.pocket.network/token/tokenomics/) · [Supplier rewards](https://docs.pocket.network/node-operators/rewards-economics/) |
| Livepeer orchestrator | Linux and a supported NVIDIA GPU. Transcoding requires enough stake to enter the active set. AI has additional CUDA and container requirements. | [Operator requirements](https://livepeer.org/compute) · [Live activity](https://explorer.livepeer.org/orchestrators) |
| Akash provider | Kubernetes operations, a domain, and capacity to lease. Revenue depends on leases. | [Provider setup](https://akash.network/docs/providers/intro/) |
| WeatherXM | Compatible weather station and eligible data. Rewards are WXM on Arbitrum One. | [Reward rules](https://docs.weatherxm.com/rewards/reward-mechanism) |
| onocoy | Compatible GNSS receiver and antenna. ONO rewards depend on station quality and location. | [CashPilot guide](guides/onocoy.md) · [Hardware requirements](https://docs.onocoy.com/documentation/3.-become-a-miner/1.-get-a-station) |

ZENZO (ZNZ) remains unverified for deployment. Its
[legacy core repository](https://github.com/ZENZO-Ecosystem/ZENZO-Core-Archive)
and [preview token listing](https://coinmarketcap.com/currencies/zenzo/) do
not establish live masternode rewards or an exit market. November 2026
[market reporting](https://cryptocoin.news/masternodes/zenzo/) described
maintenance and little or no real trading. Check for advancing blocks, recent
masternode payouts and an exchange with working deposits and usable liquidity
before committing collateral.

Measure completed withdrawals against extra electricity, hosting, bandwidth
fees and transaction costs. Track collateral and hardware costs separately.
Bandwidth and VPN operators should check whether the provider carries
third-party traffic through their public IP and whether their host permits it.
