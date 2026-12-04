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

## GPU rentals and desktop earning apps

| Option | Where it runs | What determines earnings |
| --- | --- | --- |
| Salad | Windows 10/11. Container work depends on an eligible GPU, virtualization/WSL, at least 16 GB RAM, and 70 GB free on C:. | PayPal and other redemption options. The published rates are for time actually working. Use the [GPU rate table](https://support.salad.com/faq/compatibility/compatible-gpus-and-earning-rates/) and [job requirements](https://support.salad.com/faq/jobs/how-do-i-get-container-jobs/). |
| Vast.ai | Dedicated Ubuntu host with compatible hardware, SSD, public IPv4 and forwarded ports. | Rental utilization and the price you set; the official setup lists 500 Mbps up and down among its host requirements. [Provider setup](https://cloud.vast.ai/host/setup/) |
| Clore.ai | Linux hosting software and supported NVIDIA GPUs. | Paid compute depends on rentals and host terms. Confirm the model, drivers and withdrawal options before installing. [Host setup](https://docs.clore.ai/for-hosts/installing-clore-hosting/installing-clore-hosting-software) |
| Golem | Linux x86-64 with virtualization available to the provider. | GLM for rented compute time. Useful for checking CPU workload demand separately from mining. [Provider setup](https://docs.golem.network/docs/golem/overview/provider) |
| Gridcoin | BOINC and the Gridcoin client on a supported desktop or Linux host. | GRC for eligible research credits. Run a project on the approved list and check the current reward and staking paths. [Gridcoin setup](https://gridcoin.us/guides/pool.htm) |

Salad's table dated 24 November 2026 lists **$0.056–$0.124 per job hour**
for an RTX 5060 Ti 16 GB and **$0.128–$0.352 per job hour** for an RTX 4090.
A GTX 980 Ti 6 GB has no verified container rate in that table. Compare
uptime, job hours and electricity before using the rates to price an upgrade.
See [how Salad calculates earnings](https://support.salad.com/faq/jobs/how-much-can-i-earn-with-salad/).

## CPU and GPU mining

| Coin or service | Hardware and platform | Setup |
| --- | --- | --- |
| Monero (XMR) | CPU RandomX on Windows or Linux; CashPilot also has an XMRig Docker service. | [Monero mining](https://web.getmonero.org/get-started/mining/) · [XMRig](https://xmrig.com/docs/miner) · [CashPilot setup](guides/xmrig.md) |
| Verus (VRSC) | CPU mining, including supported ARM devices. Verify that the pool and miner support the current protocol before running a Pi benchmark. | [Mining guide](https://verus.io/mining) · [Mandatory 1.3 network update](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0) |
| Raptoreum (RTM) | GhostRider CPU mining. Compare accepted shares and wall power with RandomX on the same machine. | [Official downloads](https://raptoreum.com/downloads/) |
| Tari (XTM) | Check CPU RandomX and GPU pool options separately. Tari Universe is a desktop option, and the CashPilot catalog includes pool entries. | [Official downloads](https://tari.com/downloads) · [Kryptex pool listings](https://pool.kryptex.com/en) |
| Ravencoin (RVN) | GPU KAWPOW on Windows or Linux with a compatible miner. Check free VRAM for the current DAG before testing an older GPU. | [Project pool list](https://ravencoin.org/pools/) · [CashPilot guide](guides/kryptex-ravencoin.md) |
| Ergo (ERG) | GPU Autolykos. Compare accepted shares and wall power with KAWPOW on the same GPU. | [Ergo project](https://ergoplatform.org/en/get-erg/) · [Windows and Linux pool steps](https://pool.kryptex.com/en/erg) |
| Kryptex Pool | Use a compatible miner under Windows or Linux, or an existing CashPilot pool recipe. | Compare each coin's payout threshold and wallet/account options. [Pool listings](https://pool.kryptex.com/en) |
| NiceHash | Windows miner, Linux-based NiceHash OS, or a supported miner pointed at its marketplace. | Pays BTC for sold hashrate. Check regional availability and identity verification before mining. [CPU/GPU options](https://www.nicehash.com/cpu-gpu-mining) · [KYC rules](https://www.nicehash.com/support/general-help/kyc/what-is-kyc) |

Use the **extra power drawn at the wall** if the machine would already be
on, or the full measured draw if mining is what keeps it on. For example,
100 W extra at £0.25/kWh costs **£0.60/day**, and 200 W costs **£1.20/day**.
These are example costs. Multiply your measured kW by run hours and your
own tariff, then subtract it from withdrawable earnings after fees.
For the Pi, use native ARM64 builds where supplied and compare CPU mining
against the same device's storage or bandwidth earnings.

## Masternodes, compute and sensors

| Option | Requirements | Operator reference |
| --- | --- | --- |
| Blurt Witness | A synced witness node and an account with a registered signing key. Rewards depend on being scheduled to produce blocks. | [Docker and browser editor](#blurt-witness-in-dockge) · [Live chain](https://blurtscan.com/) |
| Dash masternode | 1,000 DASH collateral for a standard masternode. | [Setup](https://docs.dash.org/en/stable/docs/user/masternodes/setup.html) · [Core releases](https://github.com/dashpay/dash/releases) |
| Firo masternode | 1,000 FIRO collateral. Use the current Core release. | [Masternode FAQ](https://firo.org/about/faq/index.html) · [Core releases](https://github.com/firoorg/firo/releases) |
| PIVX masternode | 10,000 PIV collateral and a Linux node controlled from a separate wallet. | [Setup](https://docs.pivx.org/masternodes/masternodes) · [Chain explorer](https://explorer.duddino.com/) |
| Syscoin Sentry Node | 100,000 SYS collateral. Check current Syscoin Core and Sentry Node requirements. | [Project network](https://syscoin.org/) · [Official operator installer](https://github.com/syscoin/Masternode-Install-Script) |
| Flux Cumulus | 1,000 FLUX collateral, four CPU threads, 8 GB RAM and 220 GB SSD/NVMe at the base tier. | [Flux node tiers](https://web.app.runonflux.io/nodes) |
| Pocket Network supplier | Official docs list a 59,500 POKT minimum supplier stake. Payment depends on serving and proving valid relays. | [Tokenomics](https://docs.pocket.network/token/tokenomics/) · [Supplier rewards](https://docs.pocket.network/node-operators/rewards-economics/) |
| Livepeer orchestrator | Linux and a supported NVIDIA GPU. Transcoding requires enough stake to enter the active set. AI has additional CUDA and container requirements. | [Operator requirements](https://livepeer.org/compute) · [Live activity](https://explorer.livepeer.org/orchestrators) |
| Akash provider | Kubernetes operations, a domain, and capacity to lease. Revenue depends on leases. | [Provider setup](https://akash.network/docs/providers/intro/) |
| WeatherXM | Compatible weather station and eligible data. Rewards are WXM on Arbitrum One. | [Reward rules](https://docs.weatherxm.com/rewards/reward-mechanism) |
| onocoy | Compatible GNSS receiver and antenna. ONO rewards depend on station quality and location. | [CashPilot guide](guides/onocoy.md) · [Hardware requirements](https://docs.onocoy.com/documentation/3.-become-a-miner/1.-get-a-station) |

### Blurt Witness in Dockge

The [Blurt explorer](https://blurtscan.com/) showed recent signed blocks on
4 December 2026. The [upstream witness image](https://gitlab.com/blurt/blurt)
publishes native Linux AMD64 and ARM64 builds. The following stack pins the
checked image index and preserves the external `blurtd` chain data volume.

```yaml
services:
  witness:
    image: registry.gitlab.com/blurt/blurt/witness:latest@sha256:e2bb0d44bca0fbf2477cea922151d1a3149a9debdd4f8b0501efea66132df556
    container_name: blurtd
    network_mode: host
    logging:
      driver: local
    restart: unless-stopped
    volumes:
      - type: bind
        source: ./config.ini
        target: /config.ini
        bind:
          create_host_path: false
      - blurtd:/blurtd
volumes:
  blurtd:
    external: true
    name: blurtd
```

1. Place your working witness `config.ini` in the stack directory before
   deploying. Use your existing external `blurtd` volume. For a new witness
   only, create it with `docker volume create blurtd`.
2. Deploy through the [NekoSune Dockge fork](https://github.com/NekoSuneProjectsForks/dockge).
   Open the witness service's **Files** page, browse to `/`, select
   `config.ini`, edit the text and click **Save**. The writable bind mount
   saves the edit to the host file. Only trusted witness operators should
   have access to this stack. The file can contain the witness signing key.
3. Restart the witness to apply settings and check its logs and sync status.
   If the witness is stopped or crash-looping and **Files** cannot open it,
   restore the previous config from the stack directory and start it again.
   If a host-side editor replaces the file atomically, recreate only the
   witness with `docker compose up -d --force-recreate witness` so Docker
   binds the new file. The external volume remains attached.

This uses Dockge's existing authenticated browser editor and deploys as an
external Compose stack. Host networking uses the Linux host's network
directly. Check the configured bind addresses and firewall before starting.

#### Presync a fresh witness volume

Use the **Witness** snapshot for the Docker host's architecture. Both
replacement URLs responded to a range request on 4 December 2026.

| Witness architecture | Blurt 0.9.1 snapshot | Compressed size |
| --- | --- | --- |
| ARM64 (64-bit Raspberry Pi, Apple Silicon) | [ARM64 Witness](https://blurt-chain.blurt.blog/witness-0.9.1-arm64-latest.tar.lz4) | 12.62 GB |
| AMD64 (Intel and AMD x86-64) | [AMD64 Witness](https://blurt-chain.blurt.blog/witness-0.9.1-amd64-latest.tar.lz4) | 12.79 GB |

The old Scaleway bucket returned HTTP 404. Allow enough disk space for the
extracted chain data, which can exceed the listed compressed sizes.

On the Linux Docker host, create the external volume if this is a new
witness. Keep the witness stopped while extracting. On a standard Docker
install the location is `/var/lib/docker/volumes/blurtd/_data`. The example
asks Docker for the mount point so it also works with a different Docker data
root. Run it in Bash. The example uses ARM64. For AMD64, copy the AMD64
Witness link into `snapshot_url`.

```bash
(
  set -euo pipefail

  volume_name=blurtd
  snapshot_url='https://blurt-chain.blurt.blog/witness-0.9.1-arm64-latest.tar.lz4'
  # For AMD64, use the AMD64 witness archive instead.
  wget --spider -q "$snapshot_url" || {
    echo "Blurt snapshot is unavailable." >&2
    exit 1
  }

  data_dir="$(docker volume inspect --format '{{ .Mountpoint }}' "$volume_name")"
  running="$(docker ps -q --filter "volume=$volume_name")"
  if [ -n "$running" ]; then
    echo "Stop containers using $volume_name before restoring." >&2
    exit 1
  fi

  existing="$(sudo find "$data_dir" -mindepth 1 -maxdepth 1 -print -quit)"
  if [ -n "$existing" ]; then
    echo "Refusing to extract into a non-empty $volume_name volume." >&2
    exit 1
  fi

  wget --show-progress -qO- "$snapshot_url" \
    | lz4 -dc \
    | sudo tar -x --keep-old-files -C "$data_dir"
)
```

If extraction is interrupted, the destination may be partially populated. Use
a separate empty volume for another attempt and preserve any existing witness
data. Keep the stack's own `config.ini` outside the archive. Start the witness
after extraction succeeds, check its logs, and wait for it to reach the chain
head before re-enabling block signing. When upgrading a synced witness in
place, keep its current volume and skip the snapshot import.

### Blurt RPC node in Docker

Use a separate volume when running an RPC node alongside a witness.
The RPC image still mounts it at `/blurtd` inside the container.
Create the RPC volume once, then start the node:

```bash
docker volume create blurtrpc-data
docker run -d --network host --log-driver local --restart unless-stopped \
  --mount type=volume,source=blurtrpc-data,target=/blurtd \
  --name blurtrpc registry.gitlab.com/blurt/blurt/rpc:latest
```

For Dockge, use the following Compose stack. To maintain an editable config,
place your RPC `config.ini` beside the Compose file before deployment. Start
from [Blurt's RPC config example](https://gitlab.com/blurt/blurt/-/blob/dev/contrib/rpc-config.ini).
Use **RPC → Files → /config.ini** in the NekoSune Dockge fork, save the edit
and restart the RPC service. If the witness and RPC node share a Docker host,
configure different listening ports where they would otherwise overlap.

```yaml
services:
  rpc:
    image: registry.gitlab.com/blurt/blurt/rpc:latest
    container_name: blurtrpc
    network_mode: host
    logging:
      driver: local
    restart: unless-stopped
    volumes:
      - type: bind
        source: ./config.ini
        target: /config.ini
        bind:
          create_host_path: false
      - blurtrpc-data:/blurtd
volumes:
  blurtrpc-data:
    external: true
    name: blurtrpc-data
```

#### Presync a fresh RPC volume

The [AMD64 RPC 0.9.1 snapshot](https://blurt-chain.blurt.blog/RPC-0.9.1-amd64-latest.tar.lz4)
responded to a range request on 4 December 2026. It is 29.36 GB compressed.
The old Scaleway URL and the equivalent ARM64 RPC URL returned HTTP 404.
The ARM64 Witness archive is for the Witness service. On ARM64, sync the
RPC node from peers if your RPC image supports the platform.

To presync on AMD64, run `docker volume create blurtrpc-data` and keep the
RPC node stopped. Use the [streaming extraction example](#presync-a-fresh-witness-volume)
with these two settings:

```bash
volume_name=blurtrpc-data
snapshot_url='https://blurt-chain.blurt.blog/RPC-0.9.1-amd64-latest.tar.lz4'
```

With Docker's
default data root this writes to `/var/lib/docker/volumes/blurtrpc-data/_data`.
Start RPC after the extraction succeeds. If you already have a dedicated
RPC volume named `blurtd`, you can keep it by using that name consistently
in the mount and presync command. A volume should belong to only one node.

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
