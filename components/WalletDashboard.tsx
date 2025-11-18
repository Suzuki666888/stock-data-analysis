'use client'

import { useEffect, useState } from 'react'
import { useBalance, useEnsName } from 'wagmi'
import { formatEther } from 'viem'
import { Wallet, TrendingUp, Activity, Copy } from 'lucide-react'

interface WalletDashboardProps {
  address: `0x${string}`
}

export function WalletDashboard({ address }: WalletDashboardProps) {
  const [copied, setCopied] = useState(false)
  const { data: balance } = useBalance({ address })
  const { data: ensName } = useEnsName({ address })

  const copyAddress = () => {
    navigator.clipboard.writeText(address)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const formatAddress = (addr: string) => {
    return `${addr.slice(0, 6)}...${addr.slice(-4)}`
  }

  return (
    <div className="space-y-6">
      <div className="bg-gradient-to-r from-blue-600/20 to-purple-600/20 border border-blue-500/30 rounded-2xl p-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold mb-2">
              {ensName || 'Your Wallet'}
            </h2>
            <button
              onClick={copyAddress}
              className="flex items-center space-x-2 text-gray-400 hover:text-white transition-colors"
            >
              <span className="font-mono text-sm">{formatAddress(address)}</span>
              <Copy className="w-4 h-4" />
            </button>
            {copied && (
              <span className="text-xs text-green-400 ml-2">Copied!</span>
            )}
          </div>
          
          <div className="flex items-center space-x-2 px-4 py-2 bg-blue-500/20 rounded-full">
            <Wallet className="w-5 h-5 text-blue-400" />
            <span className="font-semibold">Connected</span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-dark-card/80 backdrop-blur-sm rounded-xl p-6 border border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <span className="text-gray-400">Balance</span>
              <TrendingUp className="w-5 h-5 text-green-400" />
            </div>
            <div className="text-3xl font-bold">
              {balance ? parseFloat(formatEther(balance.value)).toFixed(4) : '0.0000'}
            </div>
            <div className="text-sm text-gray-400 mt-1">
              {balance?.symbol || 'ETH'}
            </div>
          </div>

          <div className="bg-dark-card/80 backdrop-blur-sm rounded-xl p-6 border border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <span className="text-gray-400">Network</span>
              <Activity className="w-5 h-5 text-blue-400" />
            </div>
            <div className="text-2xl font-bold">
              {balance?.symbol === 'ETH' ? 'Ethereum' : 'Mainnet'}
            </div>
            <div className="text-sm text-gray-400 mt-1">
              Active Chain
            </div>
          </div>

          <div className="bg-dark-card/80 backdrop-blur-sm rounded-xl p-6 border border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <span className="text-gray-400">USD Value</span>
              <span className="text-lg">💰</span>
            </div>
            <div className="text-2xl font-bold">
              ${balance ? (parseFloat(formatEther(balance.value)) * 2000).toFixed(2) : '0.00'}
            </div>
            <div className="text-sm text-gray-400 mt-1">
              Estimated
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-dark-card border border-dark-border rounded-xl p-6">
          <h3 className="text-xl font-semibold mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full py-3 px-4 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold transition-colors">
              Send ETH
            </button>
            <button className="w-full py-3 px-4 bg-purple-600 hover:bg-purple-700 rounded-lg font-semibold transition-colors">
              Send Tokens
            </button>
            <button className="w-full py-3 px-4 bg-gradient-to-r from-pink-600 to-purple-600 hover:from-pink-700 hover:to-purple-700 rounded-lg font-semibold transition-colors">
              View NFTs
            </button>
          </div>
        </div>

        <div className="bg-dark-card border border-dark-border rounded-xl p-6">
          <h3 className="text-xl font-semibold mb-4">Recent Activity</h3>
          <div className="text-center py-8 text-gray-400">
            <Activity className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p>No recent transactions</p>
            <p className="text-sm">Your activity will appear here</p>
          </div>
        </div>
      </div>
    </div>
  )
}
