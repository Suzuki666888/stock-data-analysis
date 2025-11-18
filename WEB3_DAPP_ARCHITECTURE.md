# Web3 DApp 架构设计文档

## 方案 A - 完整 DApp 实施计划

### 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React/Next.js)                 │
│  - Web3 钱包连接 (MetaMask, WalletConnect)                  │
│  - 交易界面 (ETH/ERC-20 转账)                                │
│  - NFT 画廊和交互                                            │
│  - 区块链数据可视化                                          │
│  - Alchemy SDK 集成                                          │
└───────────────────────┬─────────────────────────────────────┘
                        │ REST API
┌───────────────────────┴─────────────────────────────────────┐
│              Backend (Python/Flask or FastAPI)              │
│  - 股票数据分析 API                                          │
│  - AI 策略生成 API                                           │
│  - 用户认证和订阅管理                                        │
│  - 学习系统内容服务                                          │
│  - 数据库操作                                                │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈

**前端 (Web3 DApp):**
- **框架**: Next.js 14 (App Router) + TypeScript
- **Web3 库**:
  - `wagmi` - React Hooks for Ethereum
  - `viem` - TypeScript Ethereum library
  - `@rainbow-me/rainbowkit` - 美观的钱包连接 UI
  - `alchemy-sdk` - Alchemy API client
- **UI 框架**:
  - Tailwind CSS - 样式
  - shadcn/ui - 组件库
  - Framer Motion - 动画
- **状态管理**: Zustand
- **图表**: Recharts / Chart.js

**后端 (Data Analysis API):**
- **框架**: FastAPI (替代 Flask，更适合 API)
- **保留功能**:
  - 股票数据分析
  - AI 策略生成（DeepSeek API）
  - 用户认证和订阅
  - 学习管理系统
  - PostgreSQL 数据库操作

**部署:**
- **前端**: Vercel (Next.js 原生支持)
- **后端**: Replit 或云服务器
- **数据库**: PostgreSQL (现有)

---

## 实施步骤

### Phase 1: 项目设置 (30分钟)
1. 创建 Next.js 应用
2. 配置 TypeScript, ESLint, Tailwind
3. 安装 Web3 依赖
4. 设置项目结构

### Phase 2: Web3 基础设施 (1小时)
1. 配置 RainbowKit + wagmi
2. 实现钱包连接组件
3. 网络切换功能
4. 显示钱包余额

### Phase 3: 核心 DApp 功能 (2小时)
1. **代币转账界面**
   - ETH 转账
   - ERC-20 代币转账
   - Gas 估算
   - 交易确认和状态追踪

2. **钱包分析仪表板**
   - 使用 Alchemy SDK 查询资产
   - 代币余额展示
   - 交易历史
   - NFT 持仓

3. **NFT 画廊**
   - NFT 网格展示
   - NFT 详情模态框
   - 地板价显示
   - 集合统计

### Phase 4: 后端 API (1小时)
1. 创建 FastAPI 后端
2. 迁移现有 Python 功能为 API 端点
3. CORS 配置
4. API 文档

### Phase 5: 集成和测试 (1小时)
1. 前后端连接
2. 完整用户流程测试
3. 错误处理优化
4. 性能优化

---

## 项目结构

```
stock-analysis-dapp/
├── frontend/                 # Next.js Web3 DApp
│   ├── app/
│   │   ├── page.tsx         # 首页
│   │   ├── wallet/          # 钱包分析页面
│   │   ├── transfer/        # 转账页面
│   │   ├── nft/             # NFT 画廊
│   │   └── layout.tsx       # 布局（含导航栏）
│   ├── components/
│   │   ├── wallet/
│   │   │   ├── ConnectButton.tsx
│   │   │   ├── WalletInfo.tsx
│   │   │   └── NetworkSwitcher.tsx
│   │   ├── transfer/
│   │   │   ├── SendETH.tsx
│   │   │   ├── SendERC20.tsx
│   │   │   └── GasEstimator.tsx
│   │   └── nft/
│   │       ├── NFTGrid.tsx
│   │       ├── NFTCard.tsx
│   │       └── NFTModal.tsx
│   ├── lib/
│   │   ├── web3.ts          # Web3 配置
│   │   ├── alchemy.ts       # Alchemy SDK 实例
│   │   └── api.ts           # 后端 API 客户端
│   ├── hooks/               # 自定义 React Hooks
│   └── package.json
│
├── backend/                  # Python API (FastAPI)
│   ├── main.py              # FastAPI 入口
│   ├── routers/
│   │   ├── stocks.py        # 股票数据 API
│   │   ├── ai.py            # AI 策略 API
│   │   ├── auth.py          # 认证 API
│   │   └── learning.py      # 学习系统 API
│   ├── utils/               # 现有工具模块
│   └── requirements.txt
│
└── shared/                   # 共享配置
    ├── .env.example
    └── README.md
```

---

## 关键功能实现

### 1. 钱包连接 (RainbowKit)

```tsx
// lib/web3.ts
import { getDefaultWallets } from '@rainbow-me/rainbowkit';
import { configureChains, createConfig } from 'wagmi';
import { mainnet, polygon, arbitrum, optimism, base } from 'wagmi/chains';
import { alchemyProvider } from 'wagmi/providers/alchemy';

const { chains, publicClient } = configureChains(
  [mainnet, polygon, arbitrum, optimism, base],
  [alchemyProvider({ apiKey: process.env.NEXT_PUBLIC_ALCHEMY_API_KEY! })]
);

const { connectors } = getDefaultWallets({
  appName: 'Stock Analysis DApp',
  projectId: 'YOUR_WALLETCONNECT_PROJECT_ID',
  chains,
});

export const wagmiConfig = createConfig({
  autoConnect: true,
  connectors,
  publicClient,
});

export { chains };
```

### 2. ETH 转账功能

```tsx
// components/transfer/SendETH.tsx
import { useSendTransaction, usePrepareSendTransaction } from 'wagmi';
import { parseEther } from 'viem';

export function SendETH() {
  const [to, setTo] = useState('');
  const [amount, setAmount] = useState('');

  const { config } = usePrepareSendTransaction({
    to,
    value: amount ? parseEther(amount) : undefined,
  });

  const { sendTransaction, isLoading } = useSendTransaction(config);

  return (
    <div>
      <input
        placeholder="接收地址"
        value={to}
        onChange={(e) => setTo(e.target.value)}
      />
      <input
        placeholder="金额 (ETH)"
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
      />
      <button
        onClick={() => sendTransaction?.()}
        disabled={!sendTransaction || isLoading}
      >
        {isLoading ? '发送中...' : '发送 ETH'}
      </button>
    </div>
  );
}
```

### 3. Alchemy SDK 集成

```tsx
// lib/alchemy.ts
import { Alchemy, Network } from 'alchemy-sdk';

export const alchemy = new Alchemy({
  apiKey: process.env.NEXT_PUBLIC_ALCHEMY_API_KEY!,
  network: Network.ETH_MAINNET,
});

// 获取 NFTs
export async function getNFTs(address: string) {
  const nfts = await alchemy.nft.getNftsForOwner(address);
  return nfts.ownedNfts;
}

// 获取代币余额
export async function getTokenBalances(address: string) {
  const balances = await alchemy.core.getTokenBalances(address);
  return balances.tokenBalances;
}
```

---

## 优势对比

### vs Streamlit 方案

| 特性 | Streamlit (方案 B) | React DApp (方案 A) |
|------|-------------------|---------------------|
| 钱包连接 | ❌ 不支持 | ✅ 原生支持 MetaMask |
| 交易功能 | ❌ 无法实现 | ✅ 完整交易能力 |
| UI/UX | ⚠️ 受限 | ✅ 完全自定义 |
| 性能 | ⚠️ 较慢 | ✅ 快速响应 |
| Web3 集成 | ⚠️ 间接 | ✅ 原生深度集成 |
| 开发速度 | ✅ 快速 | ⚠️ 需要时间 |
| 维护性 | ⚠️ 单体应用 | ✅ 前后端分离 |

---

## 下一步行动

1. ✅ 获得用户确认
2. ⏳ 创建 Next.js 项目
3. ⏳ 配置 Web3 基础设施
4. ⏳ 实现核心 DApp 功能
5. ⏳ 构建后端 API
6. ⏳ 测试和部署

---

**预计完成时间**: 4-6 小时  
**技术难度**: 中高  
**最终效果**: 功能完整的 Web3 DApp，媲美专业区块链应用
