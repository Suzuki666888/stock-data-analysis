'use client'

import { useAccount } from 'wagmi'
import { Navigation } from '@/components/Navigation'
import { Activity } from 'lucide-react'

export default function ActivityPage() {
  const { address, isConnected } = useAccount()

  if (!isConnected) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
        <Navigation />
        <div className="container mx-auto px-4 py-20 text-center">
          <Activity className="w-20 h-20 mx-auto mb-6 text-gray-600" />
          <h1 className="text-3xl font-bold mb-4">Connect Your Wallet</h1>
          <p className="text-gray-400">Please connect your wallet to view your transaction history</p>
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
            <Activity className="w-10 h-10 text-green-400" />
            Transaction Activity
          </h1>
          <p className="text-gray-400">View your complete blockchain transaction history</p>
        </div>

        <div className="bg-dark-card border border-dark-border rounded-2xl p-12 text-center">
          <Activity className="w-16 h-16 mx-auto mb-4 text-gray-600" />
          <h2 className="text-2xl font-semibold mb-2">Transaction History Coming Soon</h2>
          <p className="text-gray-400 mb-6">
            We're integrating Alchemy Transaction API to show your complete activity
          </p>
          <div className="max-w-2xl mx-auto text-left bg-gray-800/30 rounded-lg p-6">
            <div className="space-y-3 text-sm text-gray-400">
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full bg-green-400"></div>
                <div>Sent, received, and swap transactions</div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full bg-blue-400"></div>
                <div>Smart contract interactions</div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full bg-purple-400"></div>
                <div>NFT transfers and mints</div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 rounded-full bg-yellow-400"></div>
                <div>Multi-chain transaction tracking</div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
