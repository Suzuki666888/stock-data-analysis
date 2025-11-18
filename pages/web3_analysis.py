"""
Web3 分析页面 - Alchemy集成
提供钱包分析、NFT追踪、链上数据等完整功能
"""
import streamlit as st
import plotly.graph_objects as go
from utils.env import ensure_env_loaded
from utils.alchemy_client import AlchemyClient, AlchemyNetwork
from utils.web3_wallet_analyzer import Web3WalletAnalyzer, NFTPortfolioAnalyzer

# 确保环境变量已加载
ensure_env_loaded()


def render_web3_analysis_page():
    """渲染 Web3 分析主页面"""
    
    st.title("🔗 Web3 区块链数据分析平台")
    st.caption("基于 Alchemy API 的专业区块链数据查询、分析和可视化工具")
    
    # 检查 API Key
    import os
    api_key = os.getenv('ALCHEMY_API_KEY')
    
    if not api_key:
        st.warning("⚠️ 未配置 Alchemy API Key")
        
        with st.expander("📖 如何配置 API Key", expanded=True):
            st.markdown("""
            **获取免费 Alchemy API Key:**
            
            1. 访问 [Alchemy Dashboard](https://dashboard.alchemy.com/) 并注册
            2. 创建一个新应用（选择您需要的网络）
            3. 复制 API Key
            4. 添加到 `.env` 文件中：`ALCHEMY_API_KEY=your-api-key`
            5. 重启应用
            
            **Alchemy 免费套餐包含:**
            - 每月数百万次 API 请求
            - 多链支持（Ethereum, Polygon, Arbitrum, Optimism, Base）
            - NFT API、增强 API、WebSocket 支持
            - 实时监控和分析工具
            """)
        
        st.info("💡 本平台专注于区块链数据分析，不涉及钱包连接和交易功能")
        return
    
    # 侧边栏 - 网络选择
    with st.sidebar:
        st.subheader("⚙️ 网络配置")
        
        network_options = {
            "Ethereum Mainnet": AlchemyNetwork.ETH_MAINNET,
            "Polygon Mainnet": AlchemyNetwork.POLYGON_MAINNET,
            "Arbitrum Mainnet": AlchemyNetwork.ARBITRUM_MAINNET,
            "Optimism Mainnet": AlchemyNetwork.OPTIMISM_MAINNET,
            "Base Mainnet": AlchemyNetwork.BASE_MAINNET,
            "Ethereum Sepolia (测试网)": AlchemyNetwork.ETH_SEPOLIA,
        }
        
        selected_network_name = st.selectbox(
            "选择区块链网络",
            options=list(network_options.keys()),
            index=0
        )
        
        selected_network = network_options[selected_network_name]
        
        # 初始化 Alchemy 客户端
        try:
            alchemy_client = AlchemyClient(network=selected_network)
            network_info = alchemy_client.get_network_info()
            
            st.success(f"✅ 已连接: {network_info.name}")
            st.caption(f"Chain ID: {network_info.chain_id}")
            st.caption(f"原生代币: {network_info.currency}")
            
        except Exception as e:
            st.error(f"❌ 连接失败: {str(e)}")
            return
    
    # 主功能选项卡
    tab1, tab2, tab3, tab4 = st.tabs([
        "💼 钱包分析",
        "🎨 NFT 组合",
        "📊 交易历史",
        "🔍 高级分析"
    ])
    
    # Tab 1: 钱包分析
    with tab1:
        render_wallet_analysis_tab(alchemy_client)
    
    # Tab 2: NFT 组合
    with tab2:
        render_nft_portfolio_tab(alchemy_client)
    
    # Tab 3: 交易历史
    with tab3:
        render_transaction_history_tab(alchemy_client)
    
    # Tab 4: 高级分析
    with tab4:
        render_advanced_analysis_tab(alchemy_client)


def render_wallet_analysis_tab(alchemy_client: AlchemyClient):
    """钱包分析选项卡"""
    
    st.subheader("💼 钱包资产分析")
    
    # 输入钱包地址
    col1, col2 = st.columns([3, 1])
    
    with col1:
        wallet_address = st.text_input(
            "钱包地址或 ENS 域名",
            placeholder="0x... 或 vitalik.eth",
            help="输入以太坊钱包地址或ENS域名"
        )
    
    with col2:
        analyze_btn = st.button("🔍 分析", type="primary", use_container_width=True)
    
    # 示例地址
    st.caption("**示例地址**: vitalik.eth | 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045")
    
    if analyze_btn and wallet_address:
        with st.spinner("正在分析钱包..."):
            analyzer = Web3WalletAnalyzer(alchemy_client)
            
            # 获取钱包概览
            overview = analyzer.get_wallet_overview(wallet_address)
            
            if 'error' in overview:
                st.error(f"❌ 分析失败: {overview['error']}")
                return
            
            # 显示钱包概览
            st.success(f"✅ 钱包地址: `{wallet_address}`")
            
            # 关键指标
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "原生代币余额",
                    overview['native_balance'].get('formatted', '0'),
                    delta=None
                )
            
            with col2:
                st.metric(
                    "ERC-20 代币数量",
                    overview.get('token_count', 0)
                )
            
            with col3:
                st.metric(
                    "NFT 数量",
                    overview.get('nft_count', 0)
                )
            
            with col4:
                st.metric(
                    "当前网络",
                    overview.get('network', 'Unknown')
                )
            
            # 代币投资组合
            st.subheader("📈 ERC-20 代币组合")
            
            token_df, token_stats = analyzer.get_token_portfolio(wallet_address)
            
            # 检查错误
            if 'error' in token_stats:
                st.warning(f"⚠️ 无法获取代币数据: {token_stats['error']}")
            elif not token_df.empty:
                # 确保必需列存在
                required_cols = ['代币名称', '代币符号', '余额', '合约地址']
                available_cols = [col for col in required_cols if col in token_df.columns]
                
                if available_cols:
                    st.dataframe(
                        token_df[available_cols],
                        use_container_width=True,
                        hide_index=True
                    )
                    st.caption(f"共持有 {token_stats.get('total_tokens', 0)} 种代币")
                else:
                    st.warning("代币数据格式异常")
            else:
                st.info("该钱包暂无 ERC-20 代币")
            
            # 活跃度分析
            st.subheader("📊 钱包活跃度")
            
            activity = analyzer.analyze_wallet_activity(wallet_address)
            
            # 检查错误
            if 'error' in activity:
                st.warning(f"⚠️ 无法获取活跃度数据: {activity['error']}")
            elif activity.get('is_active', True):
                col1, col2 = st.columns(2)
                
                with col1:
                    # 活跃度分数
                    activity_score = activity.get('activity_score', 0)
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=activity_score,
                        title={'text': "活跃度分数"},
                        gauge={
                            'axis': {'range': [None, 100]},
                            'bar': {'color': "#00D9FF"},
                            'steps': [
                                {'range': [0, 30], 'color': "#2A2D3A"},
                                {'range': [30, 70], 'color': "#1E293B"},
                                {'range': [70, 100], 'color': "#0F172A"}
                            ],
                        }
                    ))
                    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=20))
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.metric("总交易数", activity.get('total_transactions', 0))
                    
                    most_active = activity.get('most_active_type')
                    if most_active:
                        st.info(f"最常用功能: **{most_active.upper()}**")
                    
                    # 交易类型分布
                    cat_dist = activity.get('category_distribution', {})
                    if cat_dist:
                        st.caption("**交易类型分布:**")
                        for cat, count in cat_dist.items():
                            st.caption(f"- {cat.upper()}: {count}次")


def render_nft_portfolio_tab(alchemy_client: AlchemyClient):
    """NFT组合选项卡"""
    
    st.subheader("🎨 NFT 投资组合")
    
    # 输入钱包地址
    col1, col2 = st.columns([3, 1])
    
    with col1:
        wallet_address = st.text_input(
            "钱包地址或 ENS",
            placeholder="0x... 或 vitalik.eth",
            key="nft_wallet"
        )
    
    with col2:
        analyze_nft_btn = st.button("🔍 查询 NFT", type="primary", use_container_width=True)
    
    # 选项
    exclude_spam = st.checkbox("排除垃圾 NFT", value=True)
    
    if analyze_nft_btn and wallet_address:
        with st.spinner("正在加载 NFT 数据..."):
            nft_analyzer = NFTPortfolioAnalyzer(alchemy_client)
            
            # 获取NFT组合
            nft_df, nft_stats = nft_analyzer.get_nft_portfolio(
                wallet_address,
                exclude_spam=exclude_spam
            )
            
            if 'error' in nft_stats:
                st.error(f"❌ 查询失败: {nft_stats['error']}")
                return
            
            # NFT统计
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("总 NFT 数量", nft_stats.get('total_nfts', 0))
            
            with col2:
                st.metric("独立集合数", nft_stats.get('unique_collections', 0))
            
            with col3:
                top_collection = nft_stats.get('top_collection', 'N/A')
                st.metric("最多持有集合", top_collection if len(str(top_collection)) < 20 else str(top_collection)[:17] + "...")
            
            # NFT列表
            if not nft_df.empty:
                st.subheader("📋 NFT 列表")
                
                # 确保必需列存在
                required_cols = ['集合', '名称', 'Token ID', '类型']
                available_cols = [col for col in required_cols if col in nft_df.columns]
                
                if available_cols:
                    st.dataframe(
                        nft_df[available_cols],
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning("NFT 数据格式异常")
                
                # 集合分布
                collections_dist = nft_stats.get('collections_distribution', {})
                if collections_dist and len(collections_dist) > 0:
                    st.subheader("📊 集合分布")
                    
                    try:
                        # 创建饼图
                        fig = go.Figure(data=[go.Pie(
                            labels=list(collections_dist.keys())[:10],  # 前10个集合
                            values=list(collections_dist.values())[:10],
                            hole=0.3
                        )])
                        fig.update_layout(
                            height=400,
                            showlegend=True,
                            margin=dict(l=20, r=20, t=30, b=20)
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.warning(f"无法生成集合分布图表: {str(e)}")
            else:
                st.info("该钱包暂无 NFT")


def render_transaction_history_tab(alchemy_client: AlchemyClient):
    """交易历史选项卡"""
    
    st.subheader("📊 链上交易历史")
    
    # 输入钱包地址
    col1, col2 = st.columns([3, 1])
    
    with col1:
        wallet_address = st.text_input(
            "钱包地址",
            placeholder="0x...",
            key="tx_wallet"
        )
    
    with col2:
        max_count = st.selectbox("显示数量", [10, 25, 50, 100], index=2)
    
    # 交易类型筛选
    st.caption("**交易类型筛选:**")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        show_external = st.checkbox("外部转账", value=True)
    with col2:
        show_internal = st.checkbox("内部转账", value=True)
    with col3:
        show_erc20 = st.checkbox("ERC-20", value=True)
    with col4:
        show_erc721 = st.checkbox("ERC-721", value=True)
    with col5:
        show_erc1155 = st.checkbox("ERC-1155", value=True)
    
    # 构建类别列表
    categories = []
    if show_external:
        categories.append("external")
    if show_internal:
        categories.append("internal")
    if show_erc20:
        categories.append("erc20")
    if show_erc721:
        categories.append("erc721")
    if show_erc1155:
        categories.append("erc1155")
    
    analyze_tx_btn = st.button("📜 查询交易", type="primary", use_container_width=True)
    
    if analyze_tx_btn and wallet_address:
        with st.spinner("正在加载交易记录..."):
            analyzer = Web3WalletAnalyzer(alchemy_client)
            
            # 获取交易历史
            tx_df, tx_stats = analyzer.get_transaction_history(
                wallet_address,
                max_count=max_count,
                category=categories if categories else None
            )
            
            if 'error' in tx_stats:
                st.error(f"❌ 查询失败: {tx_stats['error']}")
                return
            
            # 交易统计
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("总交易数", tx_stats.get('total_transactions', 0))
            
            with col2:
                st.metric("发送次数", tx_stats.get('sent_count', 0))
            
            with col3:
                st.metric("接收次数", tx_stats.get('received_count', 0))
            
            # 交易列表
            if not tx_df.empty:
                st.subheader("📋 交易记录")
                
                st.dataframe(
                    tx_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("暂无交易记录")


def render_advanced_analysis_tab(alchemy_client: AlchemyClient):
    """高级分析选项卡"""
    
    st.subheader("🔍 高级区块链分析")
    
    analysis_type = st.selectbox(
        "选择分析类型",
        [
            "NFT 地板价查询",
            "代币元数据查询",
            "NFT 持有者查询",
            "合约信息查询"
        ]
    )
    
    if analysis_type == "NFT 地板价查询":
        st.caption("查询 NFT 集合的地板价（来自 OpenSea 等市场）")
        
        contract_address = st.text_input(
            "NFT 合约地址",
            placeholder="0x...",
            help="例如: BAYC, CryptoPunks 等"
        )
        
        if st.button("查询地板价", type="primary"):
            if contract_address:
                with st.spinner("查询中..."):
                    try:
                        floor_data = alchemy_client.get_floor_price(contract_address)
                        
                        if floor_data:
                            st.success("✅ 查询成功")
                            st.json(floor_data)
                        else:
                            st.warning("未找到地板价数据")
                    except Exception as e:
                        st.error(f"查询失败: {str(e)}")
    
    elif analysis_type == "代币元数据查询":
        st.caption("查询 ERC-20 代币的详细信息")
        
        contract_address = st.text_input(
            "代币合约地址",
            placeholder="0x...",
            key="token_meta"
        )
        
        if st.button("查询元数据", type="primary"):
            if contract_address:
                with st.spinner("查询中..."):
                    try:
                        metadata = alchemy_client.get_token_metadata(contract_address)
                        
                        if metadata:
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.metric("代币名称", metadata.get('name', 'Unknown'))
                            with col2:
                                st.metric("代币符号", metadata.get('symbol', 'Unknown'))
                            with col3:
                                st.metric("精度", metadata.get('decimals', 18))
                            
                            st.json(metadata)
                    except Exception as e:
                        st.error(f"查询失败: {str(e)}")
    
    elif analysis_type == "NFT 持有者查询":
        st.caption("查询特定 NFT 的所有持有者")
        
        col1, col2 = st.columns(2)
        
        with col1:
            contract_address = st.text_input("NFT 合约地址", key="owner_contract")
        
        with col2:
            token_id = st.text_input("Token ID", key="owner_token")
        
        if st.button("查询持有者", type="primary"):
            if contract_address and token_id:
                with st.spinner("查询中..."):
                    try:
                        owners = alchemy_client.get_owners_for_nft(contract_address, token_id)
                        
                        if owners:
                            st.success("✅ 查询成功")
                            st.json(owners)
                    except Exception as e:
                        st.error(f"查询失败: {str(e)}")
    
    elif analysis_type == "合约信息查询":
        st.caption("查询 NFT 合约的详细信息")
        
        contract_address = st.text_input(
            "NFT 合约地址",
            placeholder="0x...",
            key="contract_info"
        )
        
        if st.button("查询合约信息", type="primary"):
            if contract_address:
                with st.spinner("查询中..."):
                    try:
                        contract_meta = alchemy_client.get_contract_metadata(contract_address)
                        
                        if contract_meta:
                            st.success("✅ 查询成功")
                            
                            # 显示基本信息
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.metric("集合名称", contract_meta.get('name', 'Unknown'))
                                st.metric("符号", contract_meta.get('symbol', 'Unknown'))
                            
                            with col2:
                                st.metric("类型", contract_meta.get('tokenType', 'Unknown'))
                                total_supply = contract_meta.get('totalSupply', 'Unknown')
                                st.metric("总供应量", total_supply)
                            
                            # 完整数据
                            with st.expander("查看完整数据"):
                                st.json(contract_meta)
                    except Exception as e:
                        st.error(f"查询失败: {str(e)}")


if __name__ == "__main__":
    render_web3_analysis_page()
