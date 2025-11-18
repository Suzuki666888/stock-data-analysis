'use client'

import Link from 'next/link'
import { ConnectButton } from '@rainbow-me/rainbowkit'
import { Activity, Wallet, ImageIcon, ArrowLeftRight } from 'lucide-react'

export function Navigation() {
  return (
    <nav className="border-b border-dark-border bg-dark-card/50 backdrop-blur-lg">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-8">
            <Link href="/" className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              Stock Data DApp
            </Link>
            
            <div className="hidden md:flex space-x-4">
              <Link 
                href="/portfolio" 
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
              >
                <Wallet className="w-4 h-4" />
                <span>Portfolio</span>
              </Link>
              
              <Link 
                href="/transfer" 
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
              >
                <ArrowLeftRight className="w-4 h-4" />
                <span>Transfer</span>
              </Link>
              
              <Link 
                href="/nfts" 
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
              >
                <ImageIcon className="w-4 h-4" />
                <span>NFTs</span>
              </Link>
              
              <Link 
                href="/activity" 
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
              >
                <Activity className="w-4 h-4" />
                <span>Activity</span>
              </Link>
            </div>
          </div>
          
          <ConnectButton />
        </div>
      </div>
    </nav>
  )
}
