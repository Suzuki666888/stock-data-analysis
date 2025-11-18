"""
Web3 交易处理模块
包括 ETH 转账、ERC-20 转账、Gas 估算等
"""
import streamlit as st
import streamlit.components.v1 as components
from typing import Optional, Dict, Any

def render_send_transaction():
    """
    渲染发送交易界面（ETH 和 ERC-20）
    """
    
    transaction_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.ethers.io/lib/ethers-5.7.umd.min.js"></script>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                padding: 20px;
                background: #f5f7fa;
            }
            .tx-container {
                max-width: 600px;
                margin: 0 auto;
                background: white;
                border-radius: 16px;
                padding: 30px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            .tx-title {
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 25px;
                color: #1a1a1a;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                font-size: 14px;
                font-weight: 600;
                color: #555;
                margin-bottom: 8px;
            }
            input, select {
                width: 100%;
                padding: 12px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 14px;
                transition: all 0.2s;
            }
            input:focus, select:focus {
                outline: none;
                border-color: #667eea;
            }
            .btn {
                width: 100%;
                padding: 14px;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s;
            }
            .btn-primary {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .btn-primary:hover:not(:disabled) {
                transform: translateY(-2px);
                box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
            }
            .btn-primary:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            .gas-estimate {
                margin: 15px 0;
                padding: 15px;
                background: #f8f9fa;
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }
            .gas-item {
                display: flex;
                justify-content: space-between;
                margin: 8px 0;
                font-size: 14px;
            }
            .gas-label {
                color: #666;
            }
            .gas-value {
                font-weight: 600;
                color: #333;
            }
            .status {
                margin-top: 15px;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                display: none;
            }
            .status-error {
                background: #fee;
                color: #c33;
                border-left: 4px solid #c33;
            }
            .status-success {
                background: #efe;
                color: #3c3;
                border-left: 4px solid #3c3;
            }
            .status-info {
                background: #e3f2fd;
                color: #1976d2;
                border-left: 4px solid #1976d2;
            }
            .token-selector {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
            }
            .token-btn {
                flex: 1;
                padding: 10px;
                border: 2px solid #e0e0e0;
                background: white;
                border-radius: 8px;
                cursor: pointer;
                font-weight: 600;
                transition: all 0.2s;
            }
            .token-btn.active {
                border-color: #667eea;
                background: #f0f4ff;
                color: #667eea;
            }
            .tx-hash {
                word-break: break-all;
                font-family: monospace;
                background: #f5f5f5;
                padding: 8px;
                border-radius: 4px;
                margin-top: 8px;
            }
        </style>
    </head>
    <body>
        <div class="tx-container">
            <h2 class="tx-title">💸 发送交易</h2>
            
            <div class="token-selector">
                <button class="token-btn active" id="ethBtn" onclick="selectToken('ETH')">
                    ETH
                </button>
                <button class="token-btn" id="erc20Btn" onclick="selectToken('ERC20')">
                    ERC-20
                </button>
            </div>
            
            <div id="erc20Fields" style="display:none;">
                <div class="form-group">
                    <label>代币合约地址</label>
                    <input type="text" id="tokenAddress" placeholder="0x...">
                </div>
            </div>
            
            <div class="form-group">
                <label>接收地址</label>
                <input type="text" id="toAddress" placeholder="0x...">
            </div>
            
            <div class="form-group">
                <label>金额</label>
                <input type="number" id="amount" placeholder="0.0" step="0.000001">
            </div>
            
            <div id="gasEstimate" class="gas-estimate" style="display:none;">
                <div class="gas-item">
                    <span class="gas-label">预估 Gas:</span>
                    <span class="gas-value" id="estimatedGas">-</span>
                </div>
                <div class="gas-item">
                    <span class="gas-label">Gas 价格:</span>
                    <span class="gas-value" id="gasPrice">-</span>
                </div>
                <div class="gas-item">
                    <span class="gas-label">预估费用:</span>
                    <span class="gas-value" id="totalFee">-</span>
                </div>
            </div>
            
            <button class="btn btn-primary" id="estimateBtn" onclick="estimateGas()">
                估算 Gas 费用
            </button>
            
            <button class="btn btn-primary" id="sendBtn" onclick="sendTransaction()" style="margin-top:10px;" disabled>
                发送交易
            </button>
            
            <div id="status" class="status"></div>
        </div>

        <script>
            let provider;
            let signer;
            let selectedToken = 'ETH';
            
            async function initializeProvider() {
                if (typeof window.ethereum !== 'undefined') {
                    provider = new ethers.providers.Web3Provider(window.ethereum);
                    signer = provider.getSigner();
                    return true;
                }
                showStatus('请安装 MetaMask', 'error');
                return false;
            }
            
            function selectToken(token) {
                selectedToken = token;
                document.getElementById('ethBtn').classList.toggle('active', token === 'ETH');
                document.getElementById('erc20Btn').classList.toggle('active', token === 'ERC20');
                document.getElementById('erc20Fields').style.display = token === 'ERC20' ? 'block' : 'none';
            }
            
            async function estimateGas() {
                if (!await initializeProvider()) return;
                
                const toAddress = document.getElementById('toAddress').value;
                const amount = document.getElementById('amount').value;
                
                if (!toAddress || !amount) {
                    showStatus('请填写接收地址和金额', 'error');
                    return;
                }
                
                try {
                    showStatus('正在估算 Gas...', 'info');
                    
                    let gasEstimate;
                    const amountWei = ethers.utils.parseEther(amount);
                    
                    if (selectedToken === 'ETH') {
                        gasEstimate = await provider.estimateGas({
                            to: toAddress,
                            value: amountWei
                        });
                    } else {
                        const tokenAddress = document.getElementById('tokenAddress').value;
                        if (!tokenAddress) {
                            showStatus('请填写代币合约地址', 'error');
                            return;
                        }
                        
                        const erc20ABI = [
                            "function transfer(address to, uint256 amount) returns (bool)"
                        ];
                        const tokenContract = new ethers.Contract(tokenAddress, erc20ABI, signer);
                        gasEstimate = await tokenContract.estimateGas.transfer(toAddress, amountWei);
                    }
                    
                    const gasPrice = await provider.getGasPrice();
                    const totalCost = gasEstimate.mul(gasPrice);
                    
                    document.getElementById('estimatedGas').textContent = gasEstimate.toString();
                    document.getElementById('gasPrice').textContent = ethers.utils.formatUnits(gasPrice, 'gwei') + ' Gwei';
                    document.getElementById('totalFee').textContent = ethers.utils.formatEther(totalCost) + ' ETH';
                    
                    document.getElementById('gasEstimate').style.display = 'block';
                    document.getElementById('sendBtn').disabled = false;
                    
                    showStatus('Gas 估算完成', 'success');
                    
                } catch (error) {
                    console.error('Gas estimation failed:', error);
                    showStatus('Gas 估算失败: ' + error.message, 'error');
                }
            }
            
            async function sendTransaction() {
                if (!await initializeProvider()) return;
                
                const toAddress = document.getElementById('toAddress').value;
                const amount = document.getElementById('amount').value;
                
                try {
                    document.getElementById('sendBtn').disabled = true;
                    showStatus('正在发送交易...请在 MetaMask 中确认', 'info');
                    
                    let tx;
                    const amountWei = ethers.utils.parseEther(amount);
                    
                    if (selectedToken === 'ETH') {
                        tx = await signer.sendTransaction({
                            to: toAddress,
                            value: amountWei
                        });
                    } else {
                        const tokenAddress = document.getElementById('tokenAddress').value;
                        const erc20ABI = [
                            "function transfer(address to, uint256 amount) returns (bool)"
                        ];
                        const tokenContract = new ethers.Contract(tokenAddress, erc20ABI, signer);
                        tx = await tokenContract.transfer(toAddress, amountWei);
                    }
                    
                    showStatus('交易已发送，等待确认...<br>交易哈希: <div class="tx-hash">' + tx.hash + '</div>', 'info');
                    
                    const receipt = await tx.wait();
                    showStatus('✅ 交易成功！<br>交易哈希: <div class="tx-hash">' + receipt.transactionHash + '</div>', 'success');
                    
                    window.parent.postMessage({
                        type: 'transaction_success',
                        hash: receipt.transactionHash
                    }, '*');
                    
                } catch (error) {
                    console.error('Transaction failed:', error);
                    showStatus('❌ 交易失败: ' + error.message, 'error');
                } finally {
                    document.getElementById('sendBtn').disabled = false;
                }
            }
            
            function showStatus(message, type) {
                const statusEl = document.getElementById('status');
                statusEl.className = 'status status-' + type;
                statusEl.innerHTML = message;
                statusEl.style.display = 'block';
            }
            
            window.addEventListener('load', initializeProvider);
        </script>
    </body>
    </html>
    """
    
    components.html(transaction_html, height=650, scrolling=False)


# ERC-20 代币 ABI（简化版）
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": False,
        "inputs": [
            {"name": "_to", "type": "address"},
            {"name": "_value", "type": "uint256"}
        ],
        "name": "transfer",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    }
]
