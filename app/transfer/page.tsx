'use client'

import { useState } from 'react'
import { useAccount, useBalance, useSendTransaction, useWaitForTransactionReceipt } from 'wagmi'
import { parseEther, formatEther, isAddress } from 'viem'
import { Navigation } from '@/components/Navigation'
import { ArrowLeftRight, Loader2, CheckCircle, XCircle, AlertCircle } from 'lucide-react'

export default function TransferPage() {
  const { address, isConnected } = useAccount()
  const { data: balance } = useBalance({ address })
  
  const [recipient, setRecipient] = useState('')
  const [amount, setAmount] = useState('')
  const [transferType, setTransferType] = useState<'eth' | 'token'>('eth')
  const [validationError, setValidationError] = useState('')

  const { data: hash, sendTransaction, isPending, error } = useSendTransaction()
  
  const { isLoading: isConfirming, isSuccess: isConfirmed } = 
    useWaitForTransactionReceipt({ hash })

  const validateTransfer = (): boolean => {
    setValidationError('')

    if (!recipient.trim()) {
      setValidationError('Please enter a recipient address')
      return false
    }

    if (!isAddress(recipient)) {
      setValidationError('Invalid Ethereum address format')
      return false
    }

    if (!amount || parseFloat(amount) <= 0) {
      setValidationError('Please enter an amount greater than 0')
      return false
    }

    if (balance) {
      const balanceInEth = parseFloat(formatEther(balance.value))
      const sendAmount = parseFloat(amount)
      
      if (sendAmount > balanceInEth) {
        setValidationError(`Insufficient balance. You have ${balanceInEth.toFixed(4)} ETH`)
        return false
      }

      if (sendAmount > balanceInEth * 0.999) {
        setValidationError('Amount too close to balance. Leave some ETH for gas fees')
        return false
      }
    }

    return true
  }

  const handleSendETH = async () => {
    if (!validateTransfer()) return
    
    try {
      sendTransaction({
        to: recipient as `0x${string}`,
        value: parseEther(amount),
      })
    } catch (err) {
      console.error('Transfer error:', err)
      setValidationError('Transaction failed. Please try again.')
    }
  }

  if (!isConnected) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
        <Navigation />
        <div className="container mx-auto px-4 py-20 text-center">
          <h1 className="text-3xl font-bold mb-4">Connect Your Wallet</h1>
          <p className="text-gray-400">Please connect your wallet to use the transfer feature</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-dark-bg via-gray-900 to-dark-bg">
      <Navigation />
      
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-2xl mx-auto">
          <div className="mb-8">
            <h1 className="text-4xl font-bold mb-2 flex items-center gap-3">
              <ArrowLeftRight className="w-10 h-10 text-blue-400" />
              Transfer Assets
            </h1>
            <p className="text-gray-400">Send ETH or tokens to any address</p>
          </div>

          <div className="bg-dark-card border border-dark-border rounded-2xl p-8">
            <div className="flex gap-4 mb-8">
              <button
                onClick={() => setTransferType('eth')}
                className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-colors ${
                  transferType === 'eth'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                ETH Transfer
              </button>
              <button
                onClick={() => setTransferType('token')}
                className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-colors ${
                  transferType === 'token'
                    ? 'bg-purple-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                Token Transfer
              </button>
            </div>

            {transferType === 'eth' && (
              <div className="space-y-6">
                <div className="bg-blue-600/10 border border-blue-500/30 rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Your Balance</div>
                  <div className="text-2xl font-bold">
                    {balance ? parseFloat(formatEther(balance.value)).toFixed(4) : '0.0000'} ETH
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Recipient Address</label>
                  <input
                    type="text"
                    placeholder="0x..."
                    value={recipient}
                    onChange={(e) => setRecipient(e.target.value)}
                    className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Amount (ETH)</label>
                  <input
                    type="number"
                    step="0.0001"
                    placeholder="0.0"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <button
                  onClick={handleSendETH}
                  disabled={isPending || isConfirming || !recipient || !amount}
                  className="w-full py-4 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-700 rounded-lg font-semibold transition-all flex items-center justify-center gap-2"
                >
                  {isPending || isConfirming ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      {isPending ? 'Confirming...' : 'Processing...'}
                    </>
                  ) : (
                    'Send ETH'
                  )}
                </button>

                {hash && (
                  <div className="mt-6 p-4 bg-gray-800/50 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      {isConfirmed ? (
                        <>
                          <CheckCircle className="w-5 h-5 text-green-400" />
                          <span className="font-semibold text-green-400">Transaction Confirmed!</span>
                        </>
                      ) : (
                        <>
                          <Loader2 className="w-5 h-5 animate-spin text-blue-400" />
                          <span className="font-semibold text-blue-400">Transaction Pending...</span>
                        </>
                      )}
                    </div>
                    <div className="text-sm text-gray-400 break-all">
                      Hash: {hash}
                    </div>
                  </div>
                )}

                {validationError && (
                  <div className="p-4 bg-yellow-900/20 border border-yellow-500/30 rounded-lg">
                    <div className="flex items-center gap-2">
                      <AlertCircle className="w-5 h-5 text-yellow-400" />
                      <span className="text-sm text-yellow-400">{validationError}</span>
                    </div>
                  </div>
                )}

                {error && (
                  <div className="p-4 bg-red-900/20 border border-red-500/30 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <XCircle className="w-5 h-5 text-red-400" />
                      <span className="font-semibold text-red-400">Transaction Failed</span>
                    </div>
                    <div className="text-sm text-gray-400">
                      {error.message}
                    </div>
                  </div>
                )}
              </div>
            )}

            {transferType === 'token' && (
              <div className="text-center py-12 text-gray-400">
                <p className="text-lg mb-2">🚧 ERC-20 Token Transfer</p>
                <p className="text-sm">Coming soon...</p>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}
