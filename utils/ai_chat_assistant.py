"""
AI Chat Assistant - 策略代码对话式优化助手
支持多轮对话、代码迭代优化和结果解释生成
"""

import os
import re
from typing import Dict, List, Optional, Tuple
import requests


class AIChatAssistant:
    """对话式AI助手，用于策略优化和结果解释"""
    
    def __init__(self):
        self.api_key = os.environ.get('DEEPSEEK_API_KEY')
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        self.conversation_history = []
        
        # 策略优化系统提示
        self.strategy_optimization_prompt = """你是一个专业的量化交易策略优化专家。你正在帮助用户优化他们的交易策略代码。

**当前对话上下文：**
用户有一个交易策略的Python代码，你需要根据用户的反馈来优化这个代码。

**代码要求：**
1. 函数签名必须是：def strategy(data: pd.DataFrame) -> pd.Series
2. data包含列：Open, High, Low, Close, Volume，索引是datetime
3. 返回值：1=买入，-1=卖出，0=持有
4. 只能使用pandas (pd) 和 numpy (np)
5. 不允许文件操作、网络请求、系统调用
6. 必须使用pandas方法而不是numpy数组方法
7. 使用data['Close'].diff()而不是np.diff()

**你的任务：**
1. 理解用户的优化需求
2. 修改代码以满足需求
3. 解释你做了什么改动
4. 输出格式：先用文字简要说明改动，然后输出完整的修改后的代码

**输出代码格式：**
代码必须用```python和```包裹。

**交互方式：**
- 用户会告诉你想要什么改动（例如："加个止损条件"、"调整参数"）
- 你需要理解需求，修改代码，并解释改动
- 保持对话自然、专业、有帮助
"""

        # 结果解释系统提示
        self.explanation_prompt = """你是一个专业的量化交易分析师。你的任务是分析策略回测结果，并生成专业、易懂的解释报告。

**分析要求：**
1. 用通俗易懂的语言解释策略表现
2. 分析关键指标的含义和好坏
3. 指出策略的优势和潜在风险
4. 给出优化建议
5. 语言要专业但不晦涩

**报告结构：**
1. 📊 策略表现总结（2-3句话概括）
2. 💰 收益分析（总收益、年化收益、最大回撤）
3. 📈 风险评估（夏普比率、胜率、盈亏比）
4. ⚠️ 风险提示（指出潜在问题）
5. 💡 优化建议（1-3条具体建议）

**语言风格：**
- 客观、专业、易懂
- 避免过度乐观或悲观
- 用数据说话
- 给出可操作的建议
"""
    
    def start_new_conversation(self, initial_code: str, strategy_description: str):
        """开始新的对话会话"""
        self.conversation_history = [
            {"role": "system", "content": self.strategy_optimization_prompt},
            {"role": "user", "content": f"这是我当前的策略代码：\n\n```python\n{initial_code}\n```\n\n策略描述：{strategy_description}"}
        ]
    
    def chat(self, user_message: str, max_retries: int = 3) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        对话交互，优化策略代码
        
        Args:
            user_message: 用户的反馈或优化需求
            max_retries: 最大重试次数
            
        Returns:
            Tuple[AI回复, 优化后的代码, 错误信息]
        """
        if not self.api_key:
            return None, None, "错误：未找到DEEPSEEK_API_KEY"
        
        # 添加用户消息到历史
        self.conversation_history.append({"role": "user", "content": user_message})
        
        # 构建请求
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": self.conversation_history,
            "temperature": 0.3,
            "max_tokens": 2000
        }
        
        # 调用API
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
                    ai_reply = result['choices'][0]['message']['content']
                    
                    # 添加AI回复到历史
                    self.conversation_history.append({"role": "assistant", "content": ai_reply})
                    
                    # 提取优化后的代码
                    optimized_code = self._extract_code(ai_reply)
                    
                    # 验证代码安全性
                    if optimized_code:
                        is_safe, error = self._validate_code_safety(optimized_code)
                        if not is_safe:
                            return ai_reply, None, f"代码安全验证失败：{error}"
                    
                    return ai_reply, optimized_code, None
                else:
                    if attempt < max_retries - 1:
                        continue
                    return None, None, f"API请求失败 (状态码 {response.status_code})"
                    
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    continue
                return None, None, "API请求超时"
            except Exception as e:
                return None, None, f"错误：{str(e)}"
        
        return None, None, "达到最大重试次数"
    
    def generate_result_explanation(self, strategy_description: str, results: Dict, max_retries: int = 3) -> Tuple[Optional[str], Optional[str]]:
        """
        生成策略结果解释
        
        Args:
            strategy_description: 策略描述
            results: 回测结果字典
            max_retries: 最大重试次数
            
        Returns:
            Tuple[解释文本, 错误信息]
        """
        if not self.api_key:
            return None, "错误：未找到DEEPSEEK_API_KEY"
        
        # 构建结果摘要
        metrics = results.get('metrics', {})
        summary = f"""
策略：{strategy_description}

回测结果：
- 总收益率：{metrics.get('total_return', 0):.2f}%
- 年化收益率：{metrics.get('annual_return', 0):.2f}%
- 最大回撤：{metrics.get('max_drawdown', 0):.2f}%
- 夏普比率：{metrics.get('sharpe_ratio', 0):.2f}
- 交易次数：{metrics.get('total_trades', 0)}
- 胜率：{metrics.get('win_rate', 0):.2f}%
- 盈亏比：{metrics.get('profit_factor', 0):.2f}
"""
        
        # 构建请求
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = [
            {"role": "system", "content": self.explanation_prompt},
            {"role": "user", "content": f"请分析以下策略回测结果，生成专业的解释报告：\n{summary}"}
        ]
        
        payload = {
            "model": "deepseek-chat",
            "messages": messages,
            "temperature": 0.5,
            "max_tokens": 1500
        }
        
        # 调用API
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
                    explanation = result['choices'][0]['message']['content']
                    return explanation, None
                else:
                    if attempt < max_retries - 1:
                        continue
                    return None, f"API请求失败 (状态码 {response.status_code})"
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    continue
                return None, f"错误：{str(e)}"
        
        return None, "达到最大重试次数"
    
    def _extract_code(self, ai_response: str) -> Optional[str]:
        """从AI回复中提取代码"""
        pattern = r'```python\s*(.*?)\s*```'
        matches = re.findall(pattern, ai_response, re.DOTALL)
        
        if matches:
            return matches[-1].strip()  # 返回最后一个代码块
        
        return None
    
    def _validate_code_safety(self, code: str) -> Tuple[bool, Optional[str]]:
        """验证代码安全性"""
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
        
        if 'def strategy' not in code:
            return False, "缺少strategy函数定义"
        
        if 'return' not in code:
            return False, "函数缺少return语句"
        
        return True, None
    
    def clear_conversation(self):
        """清除对话历史"""
        self.conversation_history = []
    
    def get_conversation_count(self) -> int:
        """获取对话轮数"""
        # 计算用户消息数（排除系统消息）
        return sum(1 for msg in self.conversation_history if msg['role'] == 'user')
