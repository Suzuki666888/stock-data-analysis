"""
自定义指标面板管理模块
允许用户保存、管理和加载个人指标组合配置
"""
import json
import streamlit as st
from datetime import datetime
from typing import Dict, List, Any
import os

class CustomIndicatorManager:
    """管理用户自定义指标配置"""
    
    def __init__(self, config_file="custom_indicators.json"):
        self.config_file = config_file
        self.user_configs = self._load_configs()
    
    def _load_configs(self) -> Dict[str, Any]:
        """从文件加载用户配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {"saved_configs": {}, "metadata": {"version": "1.0", "created": datetime.now().isoformat()}}
        except Exception as e:
            st.error(f"Error loading custom indicators: {str(e)}")
            return {"saved_configs": {}, "metadata": {"version": "1.0", "created": datetime.now().isoformat()}}
    
    def _save_configs(self):
        """保存配置到文件"""
        try:
            self.user_configs["metadata"]["last_updated"] = datetime.now().isoformat()
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.user_configs, f, ensure_ascii=False, indent=2)
        except Exception as e:
            st.error(f"Error saving custom indicators: {str(e)}")
    
    def save_config(self, name: str, config: Dict[str, Any], description: str = ""):
        """保存用户自定义指标配置
        
        参数:
        name: 配置名称
        config: 指标配置字典
        description: 配置描述
        """
        if not name.strip():
            return False, "配置名称不能为空"
        
        if name in self.user_configs["saved_configs"]:
            return False, f"配置名称 '{name}' 已存在，请使用其他名称"
        
        config_data = {
            "name": name,
            "description": description,
            "config": config,
            "created": datetime.now().isoformat(),
            "last_used": datetime.now().isoformat(),
            "usage_count": 0
        }
        
        self.user_configs["saved_configs"][name] = config_data
        self._save_configs()
        return True, f"配置 '{name}' 保存成功"
    
    def update_config(self, name: str, config: Dict[str, Any], description: str = None):
        """更新现有配置"""
        if name not in self.user_configs["saved_configs"]:
            return False, f"配置 '{name}' 不存在"
        
        self.user_configs["saved_configs"][name]["config"] = config
        if description is not None:
            self.user_configs["saved_configs"][name]["description"] = description
        self.user_configs["saved_configs"][name]["last_updated"] = datetime.now().isoformat()
        
        self._save_configs()
        return True, f"配置 '{name}' 更新成功"
    
    def load_config(self, name: str) -> tuple:
        """加载指定配置
        
        返回: (success: bool, config: Dict or error_msg: str)
        """
        if name not in self.user_configs["saved_configs"]:
            return False, f"配置 '{name}' 不存在"
        
        config_data = self.user_configs["saved_configs"][name]
        # 更新使用统计
        config_data["last_used"] = datetime.now().isoformat()
        config_data["usage_count"] = config_data.get("usage_count", 0) + 1
        self._save_configs()
        
        return True, config_data["config"]
    
    def delete_config(self, name: str) -> tuple:
        """删除配置"""
        if name not in self.user_configs["saved_configs"]:
            return False, f"配置 '{name}' 不存在"
        
        del self.user_configs["saved_configs"][name]
        self._save_configs()
        return True, f"配置 '{name}' 删除成功"
    
    def list_configs(self) -> List[Dict[str, Any]]:
        """获取所有保存的配置列表"""
        configs = []
        for name, data in self.user_configs["saved_configs"].items():
            config_info = {
                "name": name,
                "description": data.get("description", ""),
                "created": data.get("created", ""),
                "last_used": data.get("last_used", ""),
                "usage_count": data.get("usage_count", 0),
                "indicators": self._get_indicator_summary(data["config"])
            }
            configs.append(config_info)
        
        # 按最后使用时间排序
        configs.sort(key=lambda x: x["last_used"], reverse=True)
        return configs
    
    def _get_indicator_summary(self, config: Dict[str, Any]) -> str:
        """获取指标配置摘要"""
        active_indicators = []
        if config.get("ma", False):
            active_indicators.append("MA")
        if config.get("bollinger", False):
            active_indicators.append("BB")
        if config.get("macd", False):
            active_indicators.append("MACD")
        if config.get("rsi", False):
            active_indicators.append("RSI")
        
        return ", ".join(active_indicators) if active_indicators else "无指标"
    
    def export_configs(self) -> str:
        """导出所有配置为JSON字符串"""
        return json.dumps(self.user_configs, ensure_ascii=False, indent=2)
    
    def import_configs(self, json_data: str) -> tuple:
        """从JSON字符串导入配置"""
        try:
            imported_data = json.loads(json_data)
            if "saved_configs" not in imported_data:
                return False, "无效的配置文件格式"
            
            # 合并配置，避免覆盖现有配置
            conflicts = []
            imported = 0
            
            for name, config_data in imported_data["saved_configs"].items():
                if name in self.user_configs["saved_configs"]:
                    conflicts.append(name)
                else:
                    self.user_configs["saved_configs"][name] = config_data
                    imported += 1
            
            if imported > 0:
                self._save_configs()
            
            msg = f"成功导入 {imported} 个配置"
            if conflicts:
                msg += f"，跳过 {len(conflicts)} 个重名配置: {', '.join(conflicts)}"
            
            return True, msg
            
        except json.JSONDecodeError:
            return False, "JSON格式错误"
        except Exception as e:
            return False, f"导入失败: {str(e)}"

def get_default_indicator_configs():
    """获取默认指标配置模板"""
    return {
        "趋势分析": {
            "description": "长期趋势分析，包含移动平均线和布林带",
            "config": {"ma": True, "bollinger": True, "macd": False, "rsi": False}
        },
        "动量分析": {
            "description": "短期动量指标，RSI和MACD",
            "config": {"ma": False, "bollinger": False, "macd": True, "rsi": True}
        },
        "波动率分析": {
            "description": "市场波动率分析，布林带和RSI",
            "config": {"ma": False, "bollinger": True, "macd": False, "rsi": True}
        },
        "全面分析": {
            "description": "包含所有技术指标的完整分析",
            "config": {"ma": True, "bollinger": True, "macd": True, "rsi": True}
        },
        "简化视图": {
            "description": "仅显示基本移动平均线",
            "config": {"ma": True, "bollinger": False, "macd": False, "rsi": False}
        }
    }

def create_custom_indicator_ui(manager: CustomIndicatorManager):
    """创建自定义指标管理界面"""
    st.subheader("🎛️ 自定义指标面板")
    
    # 选项卡
    tab1, tab2, tab3 = st.tabs(["💾 保存配置", "📂 加载配置", "🔧 管理配置"])
    
    with tab1:
        st.markdown("**保存当前指标配置**")
        
        # 获取当前指标状态
        current_config = {
            "ma": st.session_state.get('checkbox_ma', False),
            "bollinger": st.session_state.get('checkbox_bollinger', False),
            "macd": st.session_state.get('checkbox_macd', False),
            "rsi": st.session_state.get('checkbox_rsi', False)
        }
        
        # 显示当前配置摘要
        active_indicators = []
        if current_config["ma"]: active_indicators.append("移动平均线")
        if current_config["bollinger"]: active_indicators.append("布林带")
        if current_config["macd"]: active_indicators.append("MACD")
        if current_config["rsi"]: active_indicators.append("RSI")
        
        if active_indicators:
            st.info(f"当前激活指标: {', '.join(active_indicators)}")
        else:
            st.warning("当前未选择任何指标")
        
        # 保存表单
        with st.form("save_config_form"):
            config_name = st.text_input("配置名称", placeholder="例如: 我的趋势分析")
            config_desc = st.text_area("配置描述", placeholder="描述这个配置的用途...")
            
            if st.form_submit_button("💾 保存配置", use_container_width=True):
                if active_indicators:  # 只有选择了指标才能保存
                    success, message = manager.save_config(config_name, current_config, config_desc)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error("请先选择至少一个技术指标")
    
    with tab2:
        st.markdown("**加载已保存的配置**")
        
        configs = manager.list_configs()
        if configs:
            # 显示默认配置
            st.markdown("**默认配置模板:**")
            default_configs = get_default_indicator_configs()
            
            col_count = 3
            cols = st.columns(col_count)
            
            for i, (name, data) in enumerate(default_configs.items()):
                with cols[i % col_count]:
                    if st.button(f"📋 {name}", key=f"default_{name}", use_container_width=True):
                        # 存储待应用的默认配置
                        st.session_state.pending_config_load = data["config"]
                        st.success(f"已应用默认配置: {name}")
                        st.rerun()
            
            st.markdown("---")
            st.markdown("**用户自定义配置:**")
            
            # 显示用户配置
            for config in configs:
                with st.expander(f"📊 {config['name']} ({config['indicators']})", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**描述:** {config['description']}")
                        st.write(f"**指标:** {config['indicators']}")
                        st.write(f"**创建:** {config['created'][:10]}")
                        st.write(f"**使用次数:** {config['usage_count']}")
                    
                    with col2:
                        if st.button("🔄 加载", key=f"load_{config['name']}", use_container_width=True):
                            success, config_data = manager.load_config(config['name'])
                            if success:
                                # 存储待应用的配置，在下次页面刷新时应用
                                st.session_state.pending_config_load = config_data
                                st.success(f"已加载配置: {config['name']}")
                                st.rerun()
                            else:
                                st.error(config_data)
        else:
            st.info("暂无已保存的自定义配置")
    
    with tab3:
        st.markdown("**管理和导出配置**")
        
        configs = manager.list_configs()
        if configs:
            # 删除配置
            st.markdown("**删除配置:**")
            config_to_delete = st.selectbox(
                "选择要删除的配置",
                [""] + [config["name"] for config in configs],
                key="delete_selector"
            )
            
            if config_to_delete and st.button("🗑️ 删除配置", type="secondary"):
                success, message = manager.delete_config(config_to_delete)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
            
            st.markdown("---")
            
            # 导出/导入
            st.markdown("**导出/导入配置:**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📤 导出所有配置", use_container_width=True):
                    export_data = manager.export_configs()
                    st.download_button(
                        label="⬇️ 下载配置文件",
                        data=export_data,
                        file_name="custom_indicators.json",
                        mime="application/json"
                    )
            
            with col2:
                uploaded_file = st.file_uploader(
                    "📥 导入配置文件",
                    type=["json"],
                    help="上传之前导出的配置文件"
                )
                
                if uploaded_file is not None:
                    try:
                        json_data = uploaded_file.read().decode('utf-8')
                        success, message = manager.import_configs(json_data)
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    except Exception as e:
                        st.error(f"文件读取失败: {str(e)}")
        else:
            st.info("暂无配置可管理")