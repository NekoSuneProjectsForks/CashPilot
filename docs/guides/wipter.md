# Wipter

> **Category:** DePIN | **Status:** Active
>
> **Website:** [wipter.com](https://wipter.com/register?via=FB1373FBDA)
>
> <small>Referral link: the CashPilot maintainer may earn a commission from it.</small>

## Description

Wipter is a bandwidth sharing platform available on Windows, Mac, Linux, and Android. It claims to pay up to $1/GB of shared bandwidth with a minimum payout threshold of $20. The platform operates similarly to traditional bandwidth sharing apps, routing legitimate traffic through residential connections.

## Earning Estimates

| Metric | Value |
|--------|-------|
| Monthly range | $0 - $10 (estimate) |
| Per | device |
| Minimum payout | $20 |
| Payout frequency | On request |
| Payment methods | Crypto (USDT on BEP20) |

> Claims up to $1/GB but real-world earnings are lower. Minimum payout $20. Earnings vary heavily by location and demand.

## Requirements

| Requirement | Value |
|-------------|-------|
| Residential IP | Yes |
| Minimum bandwidth | None |
| GPU required | No |
| Minimum storage | None |
| Supported platforms | Windows, Macos, Linux, Android |

## Setup Instructions

### 1. Create an account

Sign up at [Wipter](https://wipter.com/register?via=FB1373FBDA).

<small>Referral link: the CashPilot maintainer may earn a commission from it.</small>

### 2. Deploy it, or install the app

Create the account with the link in step 1 first. Then either:

- **Docker:** pick Wipter in the catalog and enter your Wipter email and password. CashPilot runs a community image of the desktop app (amd64 and arm64).
- **App:** download Wipter for Windows, macOS, Linux or Android from [wipter.com](https://wipter.com) and sign in. The [host agent](../host-agent.md) can then show it on the dashboard.

### 3. Earnings

CashPilot has no earnings collector for Wipter; check your balance in the Wipter app.

## Docker Configuration

- **Image:** `techroy23/docker-wipter` (community image, not made by Wipter)
- **Platforms:** linux/amd64, linux/arm64

It runs the Wipter desktop app on a virtual display and signs in with your account.
It gets 2 GB of shared memory, which the Electron app needs.

### Environment Variables

| Variable | Label | Required | Secret | Description |
|----------|-------|:--------:|:------:|-------------|
| `WIPTER_EMAIL` | Wipter email | Yes | No | The email of your Wipter account |
| `WIPTER_PASSWORD` | Wipter password | Yes | Yes | Typed into the app's login window by the image |

## Cashing out

Wipter has no web dashboard. Open the Wipter app, sign in, and request the payout there once your balance reaches $20. Wipter pays only in USDT on BNB Smart Chain (BEP20), to the wallet you set in the app's Payments section; there is no PayPal option.
