"""
Web3 钱包分析模块
提供钱包资产、交易、持仓等完整分析功能
"""
import streamlit as st
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from .alchemy_client import AlchemyClient, AlchemyNetwork
import pandas as pd


class Web3WalletAnalyzer:
    """Web3 钱包分析器"""
    
    def __init__(self, alchemy_client: AlchemyClient):
        """
        初始化钱包分析器
        
        Args:
            alchemy_client: Alchemy客户端实例
        """
        self.client = alchemy_client
    
    def _format_transfer_value(self, raw_value: Any) -> str:
        """
        安全地格式化转账金额（处理所有可能的数据类型）
        
        Alchemy API 通常返回已格式化的decimal值，但也可能返回：
        - 数字（int/float）
        - 数字字符串
        - 十六进制字符串
        - 字典结构（包含元数据）
        
        Args:
            raw_value: 原始值
            
        Returns:
            格式化后的字符串
        """
        try:
            # 空值处理
            if raw_value is None or raw_value == "":
                return "0.000000"
            
            # 数字类型（最常见）
            if isinstance(raw_value, (int, float)):
                return f"{float(raw_value):.6f}"
            
            # 字符串类型
            if isinstance(raw_value, str):
                # 普通数字字符串
                try:
                    return f"{float(raw_value):.6f}"
                except ValueError:
                    # 可能是十六进制或其他格式，保留原样
                    return raw_value
            
            # 字典类型（可能包含元数据）
            if isinstance(raw_value, dict):
                # 尝试提取有用信息
                if 'hex' in raw_value and 'decimals' in raw_value:
                    # 包含 hex 和 decimals 元数据
                    try:
                        hex_val = raw_value['hex']
                        decimals = raw_value['decimals']
                        decimal_value = int(hex_val, 16)
                        token_value = decimal_value / (10 ** decimals)
                        return f"{token_value:.6f}"
                    except:
                        pass
                
                # ERC-1155 或其他结构
                if 'value' in raw_value:
                    # 递归解析嵌套的 value
                    return self._format_transfer_value(raw_value['value'])
                
                if 'tokenId' in raw_value:
                    # NFT tokenId
                    return f"TokenID: {raw_value['tokenId']}"
                
                # 无法解析，返回 N/A
                return "N/A"
            
            # 其他类型，尝试转换为字符串
            return str(raw_value) if raw_value else "N/A"
            
        except Exception:
            # 任何异常都安全返回 N/A
            return "N/A"
    
    def get_wallet_overview(self, address: str) -> Dict[str, Any]:
        """
        获取钱包概览
        
        Args:
            address: 钱包地址
            
        Returns:
            钱包概览数据
        """
        try:
            # 获取原生代币余额
            balance = self.client.get_balance(address)
            
            # 获取ERC-20代币余额
            token_balances = self.client.get_token_balances(address)
            
            # 获取NFT数量
            nft_data = self.client.get_nfts_for_owner(address, with_metadata=False)
            
            return {
                "address": address,
                "native_balance": balance,
                "token_count": len(token_balances.get('tokenBalances', [])),
                "nft_count": nft_data.get('totalCount', 0),
                "network": self.client.network_info.name,
                "currency": self.client.network_info.currency
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_token_portfolio(self, address: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        获取代币投资组合
        
        Args:
            address: 钱包地址
            
        Returns:
            (代币列表DataFrame, 统计信息)
        """
        try:
            # 获取代币余额
            token_data = self.client.get_token_balances(address)
            token_balances = token_data.get('tokenBalances', [])
            
            if not token_balances:
                return pd.DataFrame(), {"total_tokens": 0}
            
            # 处理代币数据
            tokens = []
            for token in token_balances:
                contract_address = token.get('contractAddress')
                token_balance = token.get('tokenBalance')
                
                # 跳过零余额
                if not token_balance or token_balance == '0x0':
                    continue
                
                # 获取代币元数据
                try:
                    metadata = self.client.get_token_metadata(contract_address)
                    
                    # 转换余额
                    decimals = metadata.get('decimals', 18)
                    balance_int = int(token_balance, 16)
                    balance_float = balance_int / (10 ** decimals)
                    
                    tokens.append({
                        "代币名称": metadata.get('name', 'Unknown'),
                        "代币符号": metadata.get('symbol', 'Unknown'),
                        "余额": f"{balance_float:.6f}",
                        "合约地址": self.client.format_address(contract_address),
                        "完整地址": contract_address
                    })
                except:
                    continue
            
            df = pd.DataFrame(tokens) if tokens else pd.DataFrame()
            stats = {
                "total_tokens": len(tokens),
                "unique_contracts": len(set(t['完整地址'] for t in tokens))
            }
            
            return df, stats
            
        except Exception as e:
            return pd.DataFrame(), {"error": str(e)}
    
    def get_transaction_history(
        self,
        address: str,
        max_count: int = 50,
        category: Optional[List[str]] = None
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        获取交易历史（包含发送和接收）
        
        Args:
            address: 钱包地址
            max_count: 最大返回数量
            category: 交易类型筛选
            
        Returns:
            (交易列表DataFrame, 统计信息)
        """
        try:
            # 同时获取发送和接收的交易
            half_count = max_count // 2
            
            # 获取发送的交易
            sent_data = self.client.get_asset_transfers(
                from_address=address,
                max_count=half_count,
                category=category
            )
            
            # 获取接收的交易
            received_data = self.client.get_asset_transfers(
                to_address=address,
                max_count=half_count,
                category=category
            )
            
            sent_transfers = sent_data.get('transfers', [])
            received_transfers = received_data.get('transfers', [])
            
            # 合并交易
            all_transfers = sent_transfers + received_transfers
            
            if not all_transfers:
                return pd.DataFrame(), {"total_transactions": 0, "sent_count": 0, "received_count": 0}
            
            # 处理交易数据
            transactions = []
            for tx in all_transfers:
                # 解析时间
                block_timestamp = tx.get('metadata', {}).get('blockTimestamp', '')
                if block_timestamp:
                    try:
                        dt = datetime.fromisoformat(block_timestamp.replace('Z', '+00:00'))
                        time_str = dt.strftime('%Y-%m-%d %H:%M')
                    except:
                        time_str = block_timestamp
                else:
                    time_str = "Unknown"
                
                # 判断方向
                from_addr = tx.get('from', '').lower()
                to_addr = tx.get('to', '').lower()
                is_outgoing = from_addr == address.lower()
                
                # 安全地格式化金额（尽最大努力解析，无法解析时保留原始信息）
                raw_value = tx.get('value')
                formatted_value = self._format_transfer_value(raw_value)
                
                transactions.append({
                    "时间": time_str,
                    "类型": "发送" if is_outgoing else "接收",
                    "分类": tx.get('category', 'Unknown').upper(),
                    "金额": formatted_value,
                    "资产": tx.get('asset', 'ETH'),
                    "对方": self.client.format_address(to_addr if is_outgoing else from_addr),
                    "区块": tx.get('blockNum', 'Unknown'),
                    "哈希": (tx.get('hash', '')[:16] + "...") if tx.get('hash') else "N/A"
                })
            
            df = pd.DataFrame(transactions)
            
            # 统计信息
            stats = {
                "total_transactions": len(transactions),
                "sent_count": len(sent_transfers),
                "received_count": len(received_transfers)
            }
            
            return df, stats
            
        except Exception as e:
            return pd.DataFrame(), {"error": str(e), "total_transactions": 0, "sent_count": 0, "received_count": 0}
    
    def analyze_wallet_activity(self, address: str) -> Dict[str, Any]:
        """
        分析钱包活跃度
        
        Args:
            address: 钱包地址
            
        Returns:
            活跃度分析数据
        """
        try:
            # 获取最近交易
            transfers_data = self.client.get_asset_transfers(
                from_address=address,
                max_count=100
            )
            
            transfers = transfers_data.get('transfers', [])
            
            if not transfers:
                return {
                    "is_active": False,
                    "total_transactions": 0,
                    "message": "钱包暂无活动记录"
                }
            
            # 分析交易类型分布
            category_counts = {}
            for tx in transfers:
                cat = tx.get('category', 'unknown')
                category_counts[cat] = category_counts.get(cat, 0) + 1
            
            # 计算活跃度分数 (0-100)
            activity_score = min(100, len(transfers) * 2)
            
            return {
                "is_active": True,
                "total_transactions": len(transfers),
                "activity_score": activity_score,
                "category_distribution": category_counts,
                "most_active_type": max(category_counts, key=category_counts.get) if category_counts else None
            }
            
        except Exception as e:
            return {"error": str(e)}


class NFTPortfolioAnalyzer:
    """NFT组合分析器"""
    
    def __init__(self, alchemy_client: AlchemyClient):
        """
        初始化NFT分析器
        
        Args:
            alchemy_client: Alchemy客户端实例
        """
        self.client = alchemy_client
    
    def get_nft_portfolio(
        self,
        address: str,
        exclude_spam: bool = True
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        获取NFT投资组合
        
        Args:
            address: 钱包地址
            exclude_spam: 是否排除垃圾NFT
            
        Returns:
            (NFT列表DataFrame, 统计信息)
        """
        try:
            # 获取NFT列表
            exclude_filters = ["SPAM"] if exclude_spam else None
            nft_data = self.client.get_nfts_for_owner(
                address,
                with_metadata=True,
                exclude_filters=exclude_filters,
                page_size=100
            )
            
            nfts = nft_data.get('ownedNfts', [])
            total_count = nft_data.get('totalCount', 0)
            
            if not nfts:
                return pd.DataFrame(), {"total_nfts": 0}
            
            # 处理NFT数据
            nft_list = []
            collections = {}
            
            for nft in nfts:
                contract = nft.get('contract', {})
                contract_address = contract.get('address', '')
                collection_name = contract.get('name', 'Unknown Collection')
                
                # 统计集合
                collections[collection_name] = collections.get(collection_name, 0) + 1
                
                nft_list.append({
                    "集合": collection_name,
                    "名称": nft.get('name') or nft.get('title') or f"#{nft.get('tokenId', 'Unknown')}",
                    "Token ID": nft.get('tokenId', 'Unknown'),
                    "类型": contract.get('tokenType', 'Unknown'),
                    "合约": self.client.format_address(contract_address),
                    "完整合约": contract_address
                })
            
            df = pd.DataFrame(nft_list)
            
            # 统计信息
            stats = {
                "total_nfts": total_count,
                "displayed_nfts": len(nfts),
                "unique_collections": len(collections),
                "top_collection": max(collections, key=collections.get) if collections else None,
                "collections_distribution": collections
            }
            
            return df, stats
            
        except Exception as e:
            return pd.DataFrame(), {"error": str(e)}
    
    def get_collection_floor_prices(self, contract_addresses: List[str]) -> Dict[str, Any]:
        """
        获取NFT集合地板价
        
        Args:
            contract_addresses: NFT合约地址列表
            
        Returns:
            地板价数据
        """
        floor_prices = {}
        
        for address in contract_addresses[:10]:  # 限制查询数量
            try:
                floor_data = self.client.get_floor_price(address)
                if floor_data:
                    floor_prices[address] = floor_data
            except:
                continue
        
        return floor_prices
    
    def analyze_nft_value(self, address: str) -> Dict[str, Any]:
        """
        分析NFT价值（基于地板价）
        
        Args:
            address: 钱包地址
            
        Returns:
            价值分析数据
        """
        try:
            # 获取NFT
            nft_data = self.client.get_nfts_for_owner(
                address,
                with_metadata=False,
                exclude_filters=["SPAM"]
            )
            
            nfts = nft_data.get('ownedNfts', [])
            
            # 按集合分组
            collections = {}
            for nft in nfts:
                contract_addr = nft.get('contract', {}).get('address')
                if contract_addr:
                    collections[contract_addr] = collections.get(contract_addr, 0) + 1
            
            # 获取地板价（限制前5个集合）
            top_collections = sorted(collections.items(), key=lambda x: x[1], reverse=True)[:5]
            floor_prices = self.get_collection_floor_prices([c[0] for c in top_collections])
            
            return {
                "total_nfts": len(nfts),
                "unique_collections": len(collections),
                "top_collections": dict(top_collections),
                "floor_prices": floor_prices
            }
            
        except Exception as e:
            return {"error": str(e)}
