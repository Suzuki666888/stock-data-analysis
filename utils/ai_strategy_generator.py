"""
AI Strategy Generator - DeepSeek API Integration
使用DeepSeek AI将自然语言描述转换为可执行的交易策略代码
"""

import os
import re
import json
from typing import Dict, Optional, Tuple
import requests


class AIStrategyGenerator:
    """AI驱动的交易策略生成器"""
    
    def __init__(self):
        self.api_key = os.environ.get('DEEPSEEK_API_KEY')
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        
        # 系统提示词 - 定义AI的行为和输出格式
        self.system_prompt = """你是一个专业的量化交易策略开发专家。你的任务是将用户的自然语言策略描述转换为Python函数代码。

**严格要求：**
1. 函数签名必须是：def strategy(data: pd.DataFrame) -> pd.Series
2. data是包含以下列的DataFrame：Open, High, Low, Close, Volume，索引是datetime类型的日期
3. 返回值是交易信号Series：1=买入信号，-1=卖出信号，0=持有/无信号
4. 只能使用pandas (pd) 和 numpy (np) 库，这两个库已经导入
5. 可以使用常见技术指标计算函数（如SMA、EMA、RSI等）
6. 不允许任何文件操作、网络请求、系统调用、import语句
7. 代码必须简洁、高效、易读
8. 必须处理边界情况（如指标计算初期的NaN值）
9. 不要访问data.index.dt或任何datetime属性，直接使用价格和成交量数据

**常用技术指标计算示例：**
- 简单移动平均：data['Close'].rolling(window=20).mean()
- 价格变化：data['Close'].diff() 或 data['Close'].pct_change()
- RSI：需要自己实现或使用pandas计算
- MACD：使用EMA差值
- 布林带：使用rolling mean和std

**重要提醒：**
- 始终使用pandas Series/DataFrame方法，不要转换为numpy数组
- 使用data['Close']而不是data['Close'].values
- 使用.diff(), .pct_change(), .shift()等pandas方法
- 不要使用np.diff()，使用pandas的.diff()方法

**输出格式：**
只输出Python代码，不要有任何解释文字。代码必须以```python开始，以```结束。

**示例1 - 双均线策略：**
用户输入："当5日均线上穿20日均线时买入，下穿时卖出"
你的输出：
```python
def strategy(data):
    signals = pd.Series(0, index=data.index)
    ma5 = data['Close'].rolling(window=5).mean()
    ma20 = data['Close'].rolling(window=20).mean()
    
    # 金叉买入
    signals[(ma5 > ma20) & (ma5.shift(1) <= ma20.shift(1))] = 1
    # 死叉卖出
    signals[(ma5 < ma20) & (ma5.shift(1) >= ma20.shift(1))] = -1
    
    return signals
```

**示例2 - RSI策略：**
用户输入："当RSI低于30时买入，高于70时卖出"
你的输出：
```python
def strategy(data):
    signals = pd.Series(0, index=data.index)
    
    # 计算RSI
    delta = data['Close'].diff()
    gain = delta.where(delta > 0, 0).rolling(window=14).mean()
    loss = -delta.where(delta < 0, 0).rolling(window=14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    # 买卖信号
    signals[rsi < 30] = 1
    signals[rsi > 70] = -1
    
    return signals
```
"""
    
    def generate_strategy(self, user_description: str, max_retries: int = 3) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        生成策略代码
        
        Args:
            user_description: 用户的自然语言策略描述
            max_retries: 最大重试次数
            
        Returns:
            Tuple[策略代码, 策略名称, 错误信息]
        """
        if not self.api_key:
            return None, None, "错误：未找到DEEPSEEK_API_KEY环境变量"
        
        # 构建请求
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"请根据以下策略描述生成Python代码：\n\n{user_description}"}
            ],
            "temperature": 0.3,  # 较低温度保证代码质量
            "max_tokens": 2000
        }
        
        # 尝试调用API
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    ai_response = result['choices'][0]['message']['content']
                    
                    # 提取代码
                    code = self._extract_code(ai_response)
                    if code:
                        # 验证代码安全性
                        is_safe, error = self._validate_code_safety(code)
                        if is_safe:
                            # 生成策略名称
                            strategy_name = self._generate_strategy_name(user_description)
                            return code, strategy_name, None
                        else:
                            return None, None, f"代码安全验证失败：{error}"
                    else:
                        return None, None, "无法从AI响应中提取有效代码"
                else:
                    error_msg = f"API请求失败 (状态码 {response.status_code})"
                    if attempt < max_retries - 1:
                        continue
                    return None, None, error_msg
                    
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    continue
                return None, None, "API请求超时，请稍后重试"
            except Exception as e:
                return None, None, f"API调用错误：{str(e)}"
        
        return None, None, "生成失败，已达到最大重试次数"
    
    def _extract_code(self, ai_response: str) -> Optional[str]:
        """从AI响应中提取Python代码"""
        # 尝试提取代码块
        pattern = r'```python\s*(.*?)\s*```'
        matches = re.findall(pattern, ai_response, re.DOTALL)
        
        if matches:
            return matches[0].strip()
        
        # 如果没有代码块标记，尝试直接提取def strategy开头的代码
        if 'def strategy' in ai_response:
            lines = ai_response.split('\n')
            code_lines = []
            in_function = False
            
            for line in lines:
                if 'def strategy' in line:
                    in_function = True
                if in_function:
                    code_lines.append(line)
            
            if code_lines:
                return '\n'.join(code_lines).strip()
        
        return None
    
    def _validate_code_safety(self, code: str) -> Tuple[bool, Optional[str]]:
        """验证代码安全性"""
        # 危险关键词检查
        dangerous_keywords = [
            'import os', 'import sys', 'import subprocess',
            'open(', 'exec(', 'eval(', '__import__',
            'compile(', 'globals(', 'locals(',
            'file', 'read', 'write', 'delete',
            'requests.', 'urllib', 'socket',
            'os.', 'sys.', 'subprocess.'
        ]
        
        code_lower = code.lower()
        for keyword in dangerous_keywords:
            if keyword.lower() in code_lower:
                return False, f"检测到危险操作：{keyword}"
        
        # 验证函数签名
        if 'def strategy' not in code:
            return False, "缺少必需的strategy函数定义"
        
        # 验证返回语句
        if 'return' not in code:
            return False, "函数缺少return语句"
        
        return True, None
    
    def _generate_strategy_name(self, description: str) -> str:
        """根据描述生成策略名称"""
        # 简单提取关键词生成名称
        description_clean = re.sub(r'[^\w\s]', '', description)
        words = description_clean.split()[:5]  # 取前5个词
        name = '_'.join(words) if words else 'custom_strategy'
        return f"AI_{name}"
    
    def get_example_strategies(self) -> Dict[str, str]:
        """返回示例策略描述"""
        return {
            "双均线策略": "当5日均线上穿20日均线时买入，下穿时卖出",
            "RSI超买超卖": "当RSI低于30时买入，高于70时卖出",
            "MACD金叉死叉": "当MACD线上穿信号线时买入，下穿时卖出",
            "布林带突破": "当价格突破布林带上轨时卖出，跌破下轨时买入",
            "动量策略": "当10日收益率大于5%时买入，小于-5%时卖出"
        }
