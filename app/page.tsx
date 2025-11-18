'use client'

import { ConnectButton } from '@rainbow-me/rainbowkit'
import { useAccount } from 'wagmi'
import { WalletDashboard } from '@/components/WalletDashboard'
import { Navigation } from '@/components/Navigation'

export default function Home() {
  const { address, isConnected } = useAccount()

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
      <Navigation />
      
      <main className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 via-purple-500 to-pink-500 bg-clip-text text-transparent">
            Stock Data Analysis DApp
          </h1>
          <p className="text-xl text-gray-300 mb-8">
            Hybrid Financial Analysis Platform with Complete Web3 Integration
          </p>
          
          <div className="flex justify-center">
            <ConnectButton />
          </div>
        </div>

        {isConnected && address ? (
          <WalletDashboard address={address} />
        ) : (
          <div className="text-center py-20">
            <div className="bg-dark-card border border-dark-border rounded-xl p-12 max-w-2xl mx-auto">
              <h2 className="text-2xl font-semibold mb-4">Connect Your Wallet to Get Started</h2>
              <p className="text-gray-400 mb-6">
                Access your portfolio, manage assets, and execute transactions on multiple blockchain networks.
              </p>
              <div className="grid grid-cols-2 gap-4 text-sm text-gray-500">
                <div className="bg-gray-800/50 p-4 rounded-lg">
                  <div className="text-blue-400 font-semibold mb-2">📊 Portfolio Analytics</div>
                  <div>Track your assets across chains</div>
                </div>
                <div className="bg-gray-800/50 p-4 rounded-lg">
                  <div className="text-green-400 font-semibold mb-2">💸 Token Transfers</div>
                  <div>Send ETH and ERC-20 tokens</div>
                </div>
                <div className="bg-gray-800/50 p-4 rounded-lg">
                  <div className="text-purple-400 font-semibold mb-2">🖼️ NFT Gallery</div>
                  <div>View and manage your NFTs</div>
                </div>
                <div className="bg-gray-800/50 p-4 rounded-lg">
                  <div className="text-yellow-400 font-semibold mb-2">📈 Transaction History</div>
                  <div>Complete blockchain activity</div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
