'use client'

import { useAccount } from 'wagmi'
import { Navigation } from '@/components/Navigation'
import { ImageIcon } from 'lucide-react'

export default function NFTsPage() {
  const { address, isConnected } = useAccount()

  if (!isConnected) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
        <Navigation />
        <div className="container mx-auto px-4 py-20 text-center">
          <ImageIcon className="w-20 h-20 mx-auto mb-6 text-gray-600" />
          <h1 className="text-3xl font-bold mb-4">Connect Your Wallet</h1>
          <p className="text-gray-400">Please connect your wallet to view your NFT collection</p>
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
            <ImageIcon className="w-10 h-10 text-pink-400" />
            NFT Gallery
          </h1>
          <p className="text-gray-400">Explore your NFT collection</p>
        </div>

        <div className="bg-dark-card border border-dark-border rounded-2xl p-12 text-center">
          <ImageIcon className="w-16 h-16 mx-auto mb-4 text-gray-600" />
          <h2 className="text-2xl font-semibold mb-2">NFT Gallery Coming Soon</h2>
          <p className="text-gray-400 mb-6">
            We're integrating Alchemy NFT API to display your complete NFT collection
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-3xl mx-auto">
            <div className="bg-gray-800/50 p-6 rounded-lg">
              <div className="text-3xl mb-2">🖼️</div>
              <div className="font-semibold mb-1">View Collection</div>
              <div className="text-sm text-gray-400">Browse all your NFTs</div>
            </div>
            <div className="bg-gray-800/50 p-6 rounded-lg">
              <div className="text-3xl mb-2">📊</div>
              <div className="font-semibold mb-1">Floor Prices</div>
              <div className="text-sm text-gray-400">Real-time valuations</div>
            </div>
            <div className="bg-gray-800/50 p-6 rounded-lg">
              <div className="text-3xl mb-2">🔍</div>
              <div className="font-semibold mb-1">NFT Details</div>
              <div className="text-sm text-gray-400">Metadata & attributes</div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
