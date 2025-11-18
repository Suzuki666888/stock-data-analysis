'use client'

import { useAccount } from 'wagmi'
import { Navigation } from '@/components/Navigation'
import { WalletDashboard } from '@/components/WalletDashboard'
import { Wallet } from 'lucide-react'

export default function PortfolioPage() {
  const { address, isConnected } = useAccount()

  if (!isConnected) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
        <Navigation />
        <div className="container mx-auto px-4 py-20 text-center">
          <Wallet className="w-20 h-20 mx-auto mb-6 text-gray-600" />
          <h1 className="text-3xl font-bold mb-4">Connect Your Wallet</h1>
          <p className="text-gray-400">Please connect your wallet to view your portfolio</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
      <Navigation />
      
      <main className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2 flex items-center gap-3">
            <Wallet className="w-10 h-10 text-purple-400" />
            Portfolio Overview
          </h1>
          <p className="text-gray-400">Track your crypto assets across multiple chains</p>
        </div>

        <WalletDashboard address={address!} />
      </main>
    </div>
  )
}
