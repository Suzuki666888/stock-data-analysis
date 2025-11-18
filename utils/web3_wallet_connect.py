"""
Web3 钱包连接组件
使用 Streamlit Components 集成 MetaMask
"""
import streamlit as st
import streamlit.components.v1 as components

def render_wallet_connect():
    """
    渲染钱包连接组件（MetaMask）
    返回连接的钱包地址
    """
    
    wallet_html = """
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
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .wallet-container {
                max-width: 500px;
                margin: 0 auto;
                background: white;
                border-radius: 16px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            .wallet-title {
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 20px;
                color: #333;
                text-align: center;
            }
            .connect-btn {
                width: 100%;
                padding: 16px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
            }
            .connect-btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
            }
            .connect-btn:disabled {
                background: #ccc;
                cursor: not-allowed;
                transform: none;
            }
            .wallet-info {
                margin-top: 20px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 12px;
                border-left: 4px solid #667eea;
            }
            .wallet-address {
                font-size: 14px;
                font-weight: 600;
                color: #333;
                word-break: break-all;
                margin-bottom: 10px;
            }
            .wallet-balance {
                font-size: 18px;
                font-weight: 700;
                color: #667eea;
            }
            .network-info {
                margin-top: 10px;
                font-size: 12px;
                color: #666;
            }
            .status-message {
                margin-top: 15px;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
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
            .loading {
                text-align: center;
                color: #667eea;
                margin-top: 15px;
            }
        </style>
    </head>
    <body>
        <div class="wallet-container">
            <h2 class="wallet-title">🦊 连接钱包</h2>
            
            <button id="connectBtn" class="connect-btn">
                <span id="btnText">连接 MetaMask</span>
            </button>
            
            <div id="walletInfo" style="display:none;" class="wallet-info">
                <div class="wallet-address">
                    <strong>地址:</strong> <span id="address"></span>
                </div>
                <div class="wallet-balance">
                    <span id="balance"></span> ETH
                </div>
                <div class="network-info">
                    <strong>网络:</strong> <span id="network"></span>
                </div>
            </div>
            
            <div id="status"></div>
        </div>

        <script>
            let provider;
            let signer;
            let userAddress;
            
            const connectBtn = document.getElementById('connectBtn');
            const walletInfo = document.getElementById('walletInfo');
            const addressEl = document.getElementById('address');
            const balanceEl = document.getElementById('balance');
            const networkEl = document.getElementById('network');
            const statusEl = document.getElementById('status');
            const btnText = document.getElementById('btnText');
            
            async function checkMetaMask() {
                if (typeof window.ethereum === 'undefined') {
                    showStatus('请安装 MetaMask 钱包扩展', 'error');
                    connectBtn.disabled = true;
                    btnText.textContent = '未检测到 MetaMask';
                    return false;
                }
                return true;
            }
            
            async function connectWallet() {
                if (!await checkMetaMask()) return;
                
                try {
                    btnText.textContent = '连接中...';
                    connectBtn.disabled = true;
                    
                    provider = new ethers.providers.Web3Provider(window.ethereum);
                    
                    const accounts = await provider.send("eth_requestAccounts", []);
                    userAddress = accounts[0];
                    signer = provider.getSigner();
                    
                    await updateWalletInfo();
                    
                    showStatus('钱包连接成功!', 'success');
                    btnText.textContent = '已连接';
                    
                    // 发送数据给 Streamlit
                    window.parent.postMessage({
                        type: 'wallet_connected',
                        address: userAddress,
                    }, '*');
                    
                } catch (error) {
                    console.error('连接失败:', error);
                    showStatus('连接失败: ' + error.message, 'error');
                    btnText.textContent = '连接 MetaMask';
                    connectBtn.disabled = false;
                }
            }
            
            async function updateWalletInfo() {
                try {
                    const balance = await provider.getBalance(userAddress);
                    const balanceInEth = ethers.utils.formatEther(balance);
                    
                    const network = await provider.getNetwork();
                    
                    addressEl.textContent = userAddress.substring(0, 6) + '...' + userAddress.substring(38);
                    balanceEl.textContent = parseFloat(balanceInEth).toFixed(4);
                    networkEl.textContent = network.name || `Chain ID: ${network.chainId}`;
                    
                    walletInfo.style.display = 'block';
                    
                } catch (error) {
                    console.error('获取钱包信息失败:', error);
                    showStatus('获取信息失败: ' + error.message, 'error');
                }
            }
            
            function showStatus(message, type) {
                statusEl.className = 'status-message status-' + type;
                statusEl.textContent = message;
                statusEl.style.display = 'block';
            }
            
            // 监听账户切换
            if (window.ethereum) {
                window.ethereum.on('accountsChanged', async (accounts) => {
                    if (accounts.length === 0) {
                        walletInfo.style.display = 'none';
                        btnText.textContent = '连接 MetaMask';
                        connectBtn.disabled = false;
                        showStatus('钱包已断开连接', 'error');
                    } else {
                        userAddress = accounts[0];
                        await updateWalletInfo();
                        window.parent.postMessage({
                            type: 'wallet_connected',
                            address: userAddress,
                        }, '*');
                    }
                });
                
                window.ethereum.on('chainChanged', () => {
                    window.location.reload();
                });
            }
            
            connectBtn.addEventListener('click', connectWallet);
            
            // 页面加载时检查是否已连接
            window.addEventListener('load', async () => {
                if (await checkMetaMask()) {
                    const accounts = await window.ethereum.request({ method: 'eth_accounts' });
                    if (accounts.length > 0) {
                        userAddress = accounts[0];
                        provider = new ethers.providers.Web3Provider(window.ethereum);
                        signer = provider.getSigner();
                        await updateWalletInfo();
                        btnText.textContent = '已连接';
                        connectBtn.disabled = true;
                        
                        window.parent.postMessage({
                            type: 'wallet_connected',
                            address: userAddress,
                        }, '*');
                    }
                }
            });
        </script>
    </body>
    </html>
    """
    
    # 使用 iframe 嵌入
    components.html(wallet_html, height=350, scrolling=False)
