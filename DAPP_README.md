# Stock Data Analysis - Web3 DApp

## 🚀 Project Overview

A complete **hybrid financial analysis platform** combining traditional stock market analysis with **full Web3 DApp functionality**. Built with **Next.js 16**, **RainbowKit**, **wagmi**, and **Alchemy SDK**.

## ✨ Features

### 🔐 Web3 Features
- **Wallet Connection**: MetaMask, WalletConnect, and multiple wallet providers via RainbowKit
- **Multi-Chain Support**: Ethereum, Polygon, Optimism, Arbitrum, Base + Testnets
- **ETH Transfers**: Send ETH with gas estimation and transaction tracking
- **Portfolio Dashboard**: Real-time balance and asset tracking
- **NFT Gallery**: View and manage your NFT collection (Coming Soon)
- **Transaction History**: Complete blockchain activity tracking (Coming Soon)

### 📊 Traditional Finance (Existing Streamlit App)
- Real-time stock data analysis
- 20+ technical indicators
- AI-powered strategy backtesting
- Learning management system
- Subscription tiers (Free, Pro, Premium)

## 🛠️ Tech Stack

### Frontend (DApp)
- **Next.js 16** - React framework with Turbopack
- **React 19** - Latest React version
- **TypeScript** - Type-safe development
- **Tailwind CSS v4** - Modern styling with @tailwindcss/postcss
- **RainbowKit 2.2** - Wallet connection UI
- **wagmi 2.19** - React Hooks for Ethereum
- **viem 2.39** - TypeScript Ethereum library
- **Alchemy SDK 3.6** - Blockchain data API

### Backend (Existing)
- **Python/Streamlit** - Data analysis and AI features
- **PostgreSQL** - User data and learning content
- **DeepSeek API** - AI strategy generation
- **Yahoo Finance API** - Stock market data

## 📦 Installation

### Prerequisites
- Node.js 20+
- Python 3.10+
- PostgreSQL database

### Setup

1. **Install Dependencies**
```bash
npm install
```

2. **Configure Environment Variables**

Create `.env.local` file:
```env
# WalletConnect Project ID (Required for RainbowKit)
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your_project_id

# Enable testnets for development
NEXT_PUBLIC_ENABLE_TESTNETS=true

# Alchemy API Key (from Replit Secrets)
NEXT_PUBLIC_ALCHEMY_API_KEY=your_alchemy_key
```

**Get WalletConnect Project ID**: https://cloud.walletconnect.com/

3. **Run Development Server**
```bash
npm run dev
```

Visit: `http://localhost:5000`

## 🏗️ Project Structure

```
├── app/                    # Next.js App Router
│   ├── page.tsx           # Home page with wallet connection
│   ├── layout.tsx         # Root layout with providers
│   ├── globals.css        # Tailwind CSS imports
│   ├── providers.tsx      # Web3 providers (RainbowKit, wagmi, React Query)
│   ├── transfer/          # ETH transfer page
│   ├── portfolio/         # Portfolio dashboard
│   ├── nfts/             # NFT gallery
│   └── activity/         # Transaction history
├── components/            # React components
│   ├── Navigation.tsx    # Main navigation bar
│   └── WalletDashboard.tsx # Wallet info and stats
├── lib/                  # Utilities and configuration
│   └── wagmi.ts         # wagmi/RainbowKit config
├── utils/               # Python backend utilities (existing)
│   ├── alchemy_client.py # Alchemy SDK integration
│   └── env.py           # Environment variable loader
├── pages/               # Streamlit pages (existing)
└── app.py              # Main Streamlit application
```

## 🌐 Supported Networks

### Mainnets
- Ethereum (ETH)
- Polygon (MATIC)
- Optimism (OP)
- Arbitrum (ARB)
- Base (BASE)

### Testnets (Development)
- Sepolia (ETH Testnet)

## 🎨 Key Components

### Wallet Connection
```typescript
import { ConnectButton } from '@rainbow-me/rainbowkit'

<ConnectButton />
```

### ETH Transfer
- Real-time gas estimation
- Transaction status tracking
- Error handling with user-friendly messages
- Success confirmation with transaction hash

### Portfolio Dashboard
- ENS name resolution
- Real-time balance updates
- Multi-network support
- USD value estimation

## 🔧 Configuration Files

### `postcss.config.mjs`
```javascript
export default {
  plugins: {
    '@tailwindcss/postcss': {},
  },
}
```

### `tailwind.config.ts`
```typescript
import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: { /* Custom colors */ },
        dark: { /* Dark theme colors */ }
      },
    },
  },
}
```

### `lib/wagmi.ts`
```typescript
import { getDefaultConfig } from '@rainbow-me/rainbowkit'
import { mainnet, polygon, /* ... */ } from 'wagmi/chains'

export const config = getDefaultConfig({
  appName: 'Stock Data Analysis DApp',
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID,
  chains: [mainnet, polygon, /* ... */],
  ssr: true,
})
```

## 🚦 Getting Started

1. **Connect Wallet**: Click "Connect Wallet" button in the navigation
2. **Select Provider**: Choose from MetaMask, WalletConnect, or other supported wallets
3. **Approve Connection**: Authorize the DApp in your wallet
4. **Explore Features**:
   - View your portfolio balance
   - Transfer ETH to any address
   - Check transaction history
   - Browse your NFT collection (coming soon)

## 📝 Development Notes

### Tailwind CSS v4 Setup
This project uses **Tailwind CSS v4** with the new PostCSS plugin:
- PostCSS config must use `.mjs` extension
- CSS imports use `@import 'tailwindcss'` instead of `@tailwind` directives
- ES Module syntax required: `export default {}`

### Web3 Hooks
```typescript
import { useAccount, useBalance, useSendTransaction } from 'wagmi'

const { address, isConnected } = useAccount()
const { data: balance } = useBalance({ address })
const { sendTransaction } = useSendTransaction()
```

## 🔐 Security Best Practices

- Never commit `.env.local` or environment files
- Store API keys in Replit Secrets
- Use environment variables for sensitive data
- Validate all user inputs
- Implement proper error handling

## 🛣️ Roadmap

### Phase 1 ✅ (Current)
- [x] Next.js project setup
- [x] RainbowKit wallet connection
- [x] ETH transfer functionality
- [x] Portfolio dashboard
- [x] Navigation and routing

### Phase 2 🚧 (In Progress)
- [ ] ERC-20 token transfers
- [ ] Alchemy NFT API integration
- [ ] Transaction history with Alchemy
- [ ] Multi-token portfolio tracking

### Phase 3 📋 (Planned)
- [ ] Token swap functionality
- [ ] DeFi protocol integration
- [ ] Advanced analytics dashboard
- [ ] Mobile-responsive improvements

## 📚 Resources

- **Next.js Docs**: https://nextjs.org/docs
- **RainbowKit Docs**: https://rainbowkit.com
- **wagmi Docs**: https://wagmi.sh
- **Alchemy Docs**: https://docs.alchemy.com
- **Tailwind CSS v4**: https://tailwindcss.com/docs

## 🤝 Contributing

This is an open-source project. Contributions are welcome!

## 📄 License

ISC License

## 👤 Author

GitHub: @Suzuki666888

---

**Built with ❤️ using Next.js 16, RainbowKit, wagmi, and Alchemy**
