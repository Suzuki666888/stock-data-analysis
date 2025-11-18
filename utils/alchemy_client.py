"""
Alchemy API Client - Web3 区块链数据访问
支持多链、NFT、代币、交易等完整功能
"""
import os
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

class AlchemyNetwork(Enum):
    """支持的区块链网络"""
    ETH_MAINNET = "eth-mainnet"
    ETH_SEPOLIA = "eth-sepolia"
    POLYGON_MAINNET = "polygon-mainnet"
    POLYGON_AMOY = "polygon-amoy"
    ARBITRUM_MAINNET = "arb-mainnet"
    ARBITRUM_SEPOLIA = "arb-sepolia"
    OPTIMISM_MAINNET = "opt-mainnet"
    OPTIMISM_SEPOLIA = "opt-sepolia"
    BASE_MAINNET = "base-mainnet"
    BASE_SEPOLIA = "base-sepolia"

@dataclass
class NetworkInfo:
    """网络信息"""
    name: str
    chain_id: int
    currency: str
    explorer: str
    is_testnet: bool

class AlchemyClient:
    """Alchemy API 客户端 - 统一管理所有 Web3 功能"""
    
    # 网络配置
    NETWORK_INFO = {
        AlchemyNetwork.ETH_MAINNET: NetworkInfo("Ethereum", 1, "ETH", "https://etherscan.io", False),
        AlchemyNetwork.ETH_SEPOLIA: NetworkInfo("Ethereum Sepolia", 11155111, "ETH", "https://sepolia.etherscan.io", True),
        AlchemyNetwork.POLYGON_MAINNET: NetworkInfo("Polygon", 137, "MATIC", "https://polygonscan.com", False),
        AlchemyNetwork.POLYGON_AMOY: NetworkInfo("Polygon Amoy", 80002, "MATIC", "https://amoy.polygonscan.com", True),
        AlchemyNetwork.ARBITRUM_MAINNET: NetworkInfo("Arbitrum", 42161, "ETH", "https://arbiscan.io", False),
        AlchemyNetwork.OPTIMISM_MAINNET: NetworkInfo("Optimism", 10, "ETH", "https://optimistic.etherscan.io", False),
        AlchemyNetwork.BASE_MAINNET: NetworkInfo("Base", 8453, "ETH", "https://basescan.org", False),
    }
    
    def __init__(self, api_key: Optional[str] = None, network: AlchemyNetwork = AlchemyNetwork.ETH_MAINNET):
        """
        初始化 Alchemy 客户端
        
        Args:
            api_key: Alchemy API密钥
            network: 区块链网络
        """
        self.api_key = api_key or os.getenv('ALCHEMY_API_KEY')
        if not self.api_key:
            raise ValueError("Alchemy API Key is required. Set ALCHEMY_API_KEY environment variable.")
        
        self.network = network
        self.network_info = self.NETWORK_INFO.get(network)
        
        # API 端点
        self.base_url = f"https://{network.value}.g.alchemy.com/v2/{self.api_key}"
        self.nft_url = f"https://{network.value}.g.alchemy.com/nft/v3/{self.api_key}"
        
    def get_network_info(self) -> NetworkInfo:
        """获取当前网络信息"""
        return self.network_info
    
    # ==================== Core API - 核心区块链数据 ====================
    
    def get_balance(self, address: str) -> Dict[str, Any]:
        """
        获取地址的原生代币余额
        
        Args:
            address: 钱包地址或ENS域名
            
        Returns:
            余额信息（单位：Wei）
        """
        payload = {
            "jsonrpc": "2.0",
            "method": "eth_getBalance",
            "params": [address, "latest"],
            "id": 1
        }
        
        response = requests.post(self.base_url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        if 'result' in result:
            wei_balance = int(result['result'], 16)
            eth_balance = wei_balance / 10**18
            return {
                "wei": wei_balance,
                "eth": eth_balance,
                "formatted": f"{eth_balance:.6f} {self.network_info.currency}"
            }
        return {"error": result.get('error', 'Unknown error')}
    
    def get_token_balances(self, address: str, token_addresses: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        获取地址的所有ERC-20代币余额
        
        Args:
            address: 钱包地址
            token_addresses: 可选的代币合约地址列表，None表示获取所有
            
        Returns:
            代币余额列表
        """
        url = f"{self.base_url}"
        
        if token_addresses:
            # 指定代币
            payload = {
                "jsonrpc": "2.0",
                "method": "alchemy_getTokenBalances",
                "params": [address, token_addresses],
                "id": 1
            }
        else:
            # 所有代币（默认）
            payload = {
                "jsonrpc": "2.0",
                "method": "alchemy_getTokenBalances",
                "params": [address, "DEFAULT_TOKENS"],
                "id": 1
            }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result.get('result', {})
    
    def get_token_metadata(self, contract_address: str) -> Dict[str, Any]:
        """
        获取代币合约的元数据
        
        Args:
            contract_address: 代币合约地址
            
        Returns:
            代币元数据（名称、符号、精度等）
        """
        payload = {
            "jsonrpc": "2.0",
            "method": "alchemy_getTokenMetadata",
            "params": [contract_address],
            "id": 1
        }
        
        response = requests.post(self.base_url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result.get('result', {})
    
    def get_asset_transfers(
        self,
        from_address: Optional[str] = None,
        to_address: Optional[str] = None,
        from_block: str = "0x0",
        to_block: str = "latest",
        max_count: int = 100,
        category: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        获取资产转账历史
        
        Args:
            from_address: 发送方地址
            to_address: 接收方地址
            from_block: 起始区块
            to_block: 结束区块
            max_count: 最大返回数量
            category: 转账类型 ["external", "internal", "erc20", "erc721", "erc1155"]
            
        Returns:
            转账记录列表
        """
        params = {
            "fromBlock": from_block,
            "toBlock": to_block,
            "maxCount": hex(max_count),
            "withMetadata": True,
            "excludeZeroValue": True
        }
        
        if from_address:
            params["fromAddress"] = from_address
        if to_address:
            params["toAddress"] = to_address
        if category:
            params["category"] = category
        else:
            params["category"] = ["external", "internal", "erc20", "erc721", "erc1155"]
        
        payload = {
            "jsonrpc": "2.0",
            "method": "alchemy_getAssetTransfers",
            "params": [params],
            "id": 1
        }
        
        response = requests.post(self.base_url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        return result.get('result', {})
    
    # ==================== NFT API - NFT 数据 ====================
    
    def get_nfts_for_owner(
        self,
        owner: str,
        with_metadata: bool = True,
        exclude_filters: Optional[List[str]] = None,
        contract_addresses: Optional[List[str]] = None,
        page_size: int = 100
    ) -> Dict[str, Any]:
        """
        获取地址拥有的所有NFT
        
        Args:
            owner: 钱包地址或ENS
            with_metadata: 是否包含元数据
            exclude_filters: 排除过滤器 ["SPAM", "AIRDROPS"]
            contract_addresses: 指定NFT合约地址列表（最多45个）
            page_size: 每页数量
            
        Returns:
            NFT列表和总数
        """
        url = f"{self.nft_url}/getNFTsForOwner"
        
        params = {
            "owner": owner,
            "withMetadata": str(with_metadata).lower(),
            "pageSize": page_size
        }
        
        if exclude_filters:
            params["excludeFilters[]"] = exclude_filters
        
        if contract_addresses:
            params["contractAddresses[]"] = contract_addresses
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def get_nft_metadata(self, contract_address: str, token_id: str) -> Dict[str, Any]:
        """
        获取单个NFT的元数据
        
        Args:
            contract_address: NFT合约地址
            token_id: Token ID
            
        Returns:
            NFT元数据
        """
        url = f"{self.nft_url}/getNFTMetadata"
        
        params = {
            "contractAddress": contract_address,
            "tokenId": token_id,
            "refreshCache": "false"
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def get_contract_metadata(self, contract_address: str) -> Dict[str, Any]:
        """
        获取NFT合约的元数据
        
        Args:
            contract_address: NFT合约地址
            
        Returns:
            合约元数据（集合名称、符号、总供应量等）
        """
        url = f"{self.nft_url}/getContractMetadata"
        
        params = {"contractAddress": contract_address}
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def get_floor_price(self, contract_address: str) -> Dict[str, Any]:
        """
        获取NFT集合的地板价
        
        Args:
            contract_address: NFT合约地址
            
        Returns:
            地板价信息（OpenSea、LooksRare等）
        """
        url = f"{self.nft_url}/getFloorPrice"
        
        params = {"contractAddress": contract_address}
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def get_owners_for_nft(self, contract_address: str, token_id: str) -> Dict[str, Any]:
        """
        获取NFT的所有持有者
        
        Args:
            contract_address: NFT合约地址
            token_id: Token ID
            
        Returns:
            持有者列表
        """
        url = f"{self.nft_url}/getOwnersForNFT"
        
        params = {
            "contractAddress": contract_address,
            "tokenId": token_id
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    def verify_nft_ownership(
        self,
        owner: str,
        contract_addresses: List[str]
    ) -> Dict[str, Any]:
        """
        验证地址是否拥有指定NFT集合中的任何NFT
        
        Args:
            owner: 钱包地址
            contract_addresses: NFT合约地址列表
            
        Returns:
            验证结果
        """
        url = f"{self.nft_url}/isHolderOfContract"
        
        params = {
            "wallet": owner,
            "contractAddress": contract_addresses[0] if contract_addresses else ""
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        return response.json()
    
    # ==================== 辅助方法 ====================
    
    def format_address(self, address: str) -> str:
        """格式化地址显示"""
        if len(address) > 10:
            return f"{address[:6]}...{address[-4:]}"
        return address
    
    def wei_to_eth(self, wei: int) -> float:
        """Wei转换为ETH"""
        return wei / 10**18
    
    def get_explorer_url(self, address_or_tx: str, is_tx: bool = False) -> str:
        """获取区块浏览器URL"""
        if is_tx:
            return f"{self.network_info.explorer}/tx/{address_or_tx}"
        return f"{self.network_info.explorer}/address/{address_or_tx}"


def get_alchemy_client(network: AlchemyNetwork = AlchemyNetwork.ETH_MAINNET) -> AlchemyClient:
    """
    获取 Alchemy 客户端实例
    
    Args:
        network: 区块链网络
        
    Returns:
        AlchemyClient 实例
    """
    return AlchemyClient(network=network)
