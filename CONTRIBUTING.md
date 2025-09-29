# 🤝 贡献指南

感谢您对 Stock Data Analysis 项目的兴趣！我们欢迎所有形式的贡献，包括但不限于：

- 🐛 报告bug
- 💡 提出新功能建议  
- 📝 改进文档
- 🔧 提交代码修复
- ⚡ 性能优化
- 🎨 用户界面改进

## 开始之前

在开始贡献之前，请确保您已经：

1. ⭐ 给项目点星 - 这对我们很重要！
2. 📋 阅读了 [README.md](README.md)
3. 🔍 搜索现有的 Issues 和 Pull Requests，避免重复工作
4. 💬 如果是重大功能，建议先创建 Issue 讨论

## 开发环境设置

### 1. Fork 和 Clone
```bash
# Fork 项目到您的GitHub账户
# 然后clone您的fork
git clone https://github.com/your-username/stock-data-analysis.git
cd stock-data-analysis
```

### 2. 设置开发环境
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -e .

# 安装开发依赖 (可选)
pip install pytest black flake8 mypy
```

### 3. 配置环境变量
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，添加您的API密钥
```

### 4. 运行项目
```bash
streamlit run app.py
```

## 代码规范

我们遵循以下代码规范：

### Python 代码风格
- 使用 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 代码风格
- 使用 [Black](https://black.readthedocs.io/) 进行代码格式化
- 使用类型注解 (Type Hints)
- 遵循 [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

### 代码格式化
```bash
# 使用Black格式化代码
black .

# 使用flake8检查代码质量
flake8 .

# 使用mypy检查类型注解
mypy .
```

### 文档字符串
使用 Google 风格的文档字符串：

```python
def calculate_rsi(prices: pd.Series, window: int = 14) -> pd.Series:
    """计算相对强弱指数(RSI)。
    
    Args:
        prices: 价格序列
        window: 计算窗口期，默认14天
        
    Returns:
        RSI值序列，范围0-100
        
    Examples:
        >>> prices = pd.Series([100, 102, 101, 105, 107])
        >>> rsi = calculate_rsi(prices)
        >>> print(rsi.iloc[-1])
        75.5
    """
```

## 贡献类型

### 🐛 报告Bug

使用 [Bug Report 模板](https://github.com/your-username/stock-data-analysis/issues/new?template=bug_report.md) 报告bug：

**好的Bug报告包含：**
- 清晰的标题和描述
- 重现步骤
- 期望的行为
- 实际的行为
- 环境信息 (Python版本、操作系统等)
- 截图 (如果适用)

### 💡 功能建议

使用 [Feature Request 模板](https://github.com/your-username/stock-data-analysis/issues/new?template=feature_request.md) 提出功能建议：

**好的功能建议包含：**
- 清晰的用例描述
- 期望的解决方案
- 替代方案 (如果有)
- 相关截图或原型

### 🔧 代码贡献

#### Pull Request 流程

1. **创建功能分支**
   ```bash
   git checkout -b feature/amazing-feature
   ```

2. **进行更改**
   - 编写代码
   - 添加测试
   - 更新文档
   - 确保代码通过所有检查

3. **测试您的更改**
   ```bash
   # 运行测试
   pytest
   
   # 检查代码格式
   black --check .
   flake8 .
   
   # 检查类型注解
   mypy .
   ```

4. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

5. **推送到您的Fork**
   ```bash
   git push origin feature/amazing-feature
   ```

6. **创建Pull Request**
   - 使用清晰的标题
   - 详细描述您的更改
   - 链接相关的Issue
   - 添加截图 (如果适用)

#### 提交信息规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

**类型 (Type):**
- `feat`: 新功能
- `fix`: bug修复
- `docs`: 文档更改
- `style`: 代码格式更改
- `refactor`: 重构
- `test`: 添加测试
- `chore`: 其他更改

**示例:**
```
feat(sentiment): add news sentiment analysis
fix(charts): resolve candlestick display issue
docs: update installation guide
```

## 测试指南

### 运行测试
```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_stock_data.py

# 运行测试并查看覆盖率
pytest --cov=utils
```

### 编写测试
我们使用 pytest 进行测试。测试文件应该：

- 位于 `tests/` 目录
- 以 `test_` 开头命名
- 包含有意义的测试用例

```python
import pytest
from utils.stock_data import StockDataFetcher

def test_stock_data_fetcher():
    """测试股票数据获取功能。"""
    fetcher = StockDataFetcher()
    data = fetcher.get_stock_data("AAPL", "1y")
    
    assert data is not None
    assert "historical" in data
    assert len(data["historical"]) > 0
```

## 特定领域贡献

### 📊 技术指标
添加新的技术指标时：

1. 在 `utils/chart_utils.py` 中添加计算函数
2. 在 `utils/chart_utils_enhanced.py` 中添加可视化
3. 更新UI选项
4. 添加单元测试
5. 更新文档

### 🤖 策略回测
添加新的策略时：

1. 在 `utils/strategy_backtesting.py` 中实现策略
2. 添加参数配置界面
3. 实现性能指标计算
4. 添加可视化图表
5. 编写测试用例

### 🎨 用户界面
改进UI时：

1. 遵循现有的设计风格
2. 确保响应式设计
3. 测试不同屏幕尺寸
4. 考虑可访问性
5. 添加适当的帮助文本

## 文档贡献

### 改进文档
- README更新
- API文档完善
- 添加使用示例
- 翻译支持

### 文档风格
- 使用清晰、简洁的语言
- 提供实际的代码示例
- 包含截图说明
- 保持中英文一致性

## 代码审查流程

所有Pull Request都会经过代码审查：

### 审查标准
- ✅ 代码质量和可读性
- ✅ 测试覆盖率
- ✅ 文档完整性
- ✅ 性能影响
- ✅ 安全性考虑

### 审查过程
1. 自动化检查 (CI/CD)
2. 维护者审查
3. 社区反馈
4. 最终批准和合并

## 发布流程

### 版本号规范
我们使用 [Semantic Versioning](https://semver.org/):

- `MAJOR.MINOR.PATCH`
- `1.0.0` -> `1.0.1` (补丁)
- `1.0.0` -> `1.1.0` (小版本)
- `1.0.0` -> `2.0.0` (大版本)

### 变更日志
所有重要更改都会记录在 `CHANGELOG.md` 中。

## 社区准则

### 行为准则
我们致力于营造开放、友好的社区环境：

- 🤝 相互尊重，包容不同观点
- 💡 建设性地提供反馈
- 🎯 专注于对项目有益的事情
- 📚 乐于分享和学习

### 获得帮助
- 💬 [GitHub Discussions](https://github.com/your-username/stock-data-analysis/discussions)
- 🐛 [GitHub Issues](https://github.com/your-username/stock-data-analysis/issues)
- 📧 Email: your-email@example.com

## 认可贡献者

我们会在以下地方认可贡献者：
- README.md 中的贡献者列表
- 发布说明中的感谢
- GitHub 贡献者页面

## 许可证

通过贡献，您同意您的贡献将在 [MIT License](LICENSE) 下获得许可。

---

再次感谢您的贡献！每一个贡献都会让这个项目变得更好。🚀