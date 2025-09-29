"""
PowerPoint presentation generator for stock analysis data
"""
import pandas as pd
import plotly.graph_objects as go
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import tempfile
import os
from datetime import datetime
import streamlit as st


class StockPPTGenerator:
    """Stock analysis PowerPoint presentation generator"""
    
    def __init__(self):
        self.presentation = Presentation()
        self.temp_files = []
        
    def create_presentation(self, stock_symbol, stock_data, chart_config, technical_indicators=None):
        """
        Create a complete PowerPoint presentation for stock analysis
        
        Args:
            stock_symbol (str): Stock symbol
            stock_data (pd.DataFrame): Stock price data
            chart_config (dict): Chart configuration and technical indicators
            technical_indicators (dict): Technical indicator data
        
        Returns:
            str: Path to the generated PowerPoint file
        """
        try:
            # Create new presentation
            self.presentation = Presentation()
            
            # Add title slide
            self._add_title_slide(stock_symbol)
            
            # Add stock overview slide
            self._add_stock_overview_slide(stock_symbol, stock_data)
            
            # Add price chart slide
            self._add_price_chart_slide(stock_symbol, stock_data, chart_config)
            
            # Add technical analysis slide
            if technical_indicators:
                self._add_technical_analysis_slide(stock_symbol, technical_indicators)
            
            # Add summary slide
            self._add_summary_slide(stock_symbol, stock_data)
            
            # Save presentation
            output_path = tempfile.mktemp(suffix='.pptx')
            self.presentation.save(output_path)
            
            return output_path
            
        except Exception as e:
            st.error(f"生成PPT时出错: {str(e)}")
            return None
    
    def _add_title_slide(self, stock_symbol):
        """Add title slide"""
        slide_layout = self.presentation.slide_layouts[0]  # Title slide layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Set title
        title = slide.shapes.title
        title.text = f"股票分析报告\n{stock_symbol.upper()}"
        
        # Set subtitle
        subtitle = slide.placeholders[1]
        subtitle.text = f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n使用 Stock Data Analysis 系统生成"
        
        # Format title
        title_frame = title.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(44)
        title_para.font.bold = True
        title_para.font.color.rgb = RGBColor(31, 73, 125)
        title_para.alignment = PP_ALIGN.CENTER
        
        # Format subtitle
        subtitle_frame = subtitle.text_frame
        subtitle_para = subtitle_frame.paragraphs[0]
        subtitle_para.font.size = Pt(18)
        subtitle_para.font.color.rgb = RGBColor(89, 89, 89)
        subtitle_para.alignment = PP_ALIGN.CENTER
    
    def _add_stock_overview_slide(self, stock_symbol, stock_data):
        """Add stock overview slide with key metrics"""
        slide_layout = self.presentation.slide_layouts[1]  # Title and content layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Set title
        title = slide.shapes.title
        title.text = f"{stock_symbol.upper()} 股票概览"
        
        # Calculate key metrics
        latest_price = stock_data['Close'].iloc[-1]
        price_change = stock_data['Close'].iloc[-1] - stock_data['Close'].iloc[-2]
        price_change_pct = (price_change / stock_data['Close'].iloc[-2]) * 100
        period_high = stock_data['High'].max()
        period_low = stock_data['Low'].min()
        avg_volume = stock_data['Volume'].mean()
        
        # Create text content
        # Format dates safely
        try:
            start_date = stock_data.index[0]
            end_date = stock_data.index[-1]
            
            # Convert to datetime if needed
            if hasattr(start_date, 'strftime'):
                start_date_str = start_date.strftime('%Y-%m-%d')
            else:
                start_date_str = str(start_date)[:10]  # Take first 10 chars as fallback
                
            if hasattr(end_date, 'strftime'):
                end_date_str = end_date.strftime('%Y-%m-%d')
            else:
                end_date_str = str(end_date)[:10]  # Take first 10 chars as fallback
        except Exception:
            start_date_str = "开始日期"
            end_date_str = "结束日期"

        content_text = f"""关键指标:

• 当前价格: ${latest_price:.2f}
• 价格变动: ${price_change:+.2f} ({price_change_pct:+.2f}%)
• 期间最高价: ${period_high:.2f}
• 期间最低价: ${period_low:.2f}
• 平均成交量: {avg_volume:,.0f}

数据期间: {start_date_str} 至 {end_date_str}
数据点数: {len(stock_data)} 个交易日
"""
        
        # Add content to slide
        content = slide.placeholders[1]
        content.text = content_text
        
        # Format content text
        content_frame = content.text_frame
        for paragraph in content_frame.paragraphs:
            paragraph.font.size = Pt(16)
            paragraph.font.name = 'Microsoft YaHei'
    
    def _add_price_chart_slide(self, stock_symbol, stock_data, chart_config):
        """Add price chart slide"""
        slide_layout = self.presentation.slide_layouts[5]  # Blank layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Add title manually
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = f"{stock_symbol.upper()} 价格走势图"
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = RGBColor(31, 73, 125)
        title_para.alignment = PP_ALIGN.CENTER
        
        # Generate chart image
        chart_image_path = self._create_chart_image(stock_symbol, stock_data, chart_config)
        
        if chart_image_path:
            # Add chart image to slide
            slide.shapes.add_picture(
                chart_image_path, 
                Inches(1), 
                Inches(1.5), 
                Inches(8), 
                Inches(5.5)
            )
            self.temp_files.append(chart_image_path)
    
    def _create_chart_image(self, stock_symbol, stock_data, chart_config):
        """Create chart image for PowerPoint"""
        try:
            # Create candlestick chart
            fig = go.Figure()
            
            # Add candlestick
            fig.add_trace(go.Candlestick(
                x=stock_data.index,
                open=stock_data['Open'],
                high=stock_data['High'],
                low=stock_data['Low'],
                close=stock_data['Close'],
                name=stock_symbol.upper()
            ))
            
            # Add technical indicators if configured
            if chart_config.get('show_ma', False):
                ma20 = stock_data['Close'].rolling(window=20).mean()
                ma50 = stock_data['Close'].rolling(window=50).mean()
                
                fig.add_trace(go.Scatter(
                    x=stock_data.index, 
                    y=ma20, 
                    mode='lines', 
                    name='MA20',
                    line=dict(color='orange', width=1)
                ))
                
                fig.add_trace(go.Scatter(
                    x=stock_data.index, 
                    y=ma50, 
                    mode='lines', 
                    name='MA50',
                    line=dict(color='blue', width=1)
                ))
            
            if chart_config.get('show_bollinger', False):
                # Calculate Bollinger Bands
                sma = stock_data['Close'].rolling(window=20).mean()
                std = stock_data['Close'].rolling(window=20).std()
                upper_band = sma + (std * 2)
                lower_band = sma - (std * 2)
                
                fig.add_trace(go.Scatter(
                    x=stock_data.index, 
                    y=upper_band, 
                    mode='lines', 
                    name='布林上轨',
                    line=dict(color='red', width=1, dash='dash'),
                    opacity=0.7
                ))
                
                fig.add_trace(go.Scatter(
                    x=stock_data.index, 
                    y=lower_band, 
                    mode='lines', 
                    name='布林下轨',
                    line=dict(color='red', width=1, dash='dash'),
                    opacity=0.7,
                    fill='tonexty',
                    fillcolor='rgba(255,0,0,0.1)'
                ))
            
            # Update layout
            fig.update_layout(
                title=dict(
                    text=f'{stock_symbol.upper()} 股价走势',
                    font=dict(size=20)
                ),
                xaxis_title='日期',
                yaxis_title='价格 ($)',
                width=1200,
                height=600,
                showlegend=True,
                plot_bgcolor='white',
                paper_bgcolor='white'
            )
            
            # Save chart image
            chart_path = tempfile.mktemp(suffix='.png')
            fig.write_image(chart_path, engine="kaleido")
            
            return chart_path
            
        except Exception as e:
            st.error(f"生成图表图像时出错: {str(e)}")
            return None
    
    def _add_technical_analysis_slide(self, stock_symbol, technical_indicators):
        """Add technical analysis slide"""
        slide_layout = self.presentation.slide_layouts[1]  # Title and content layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Set title
        title = slide.shapes.title
        title.text = f"{stock_symbol.upper()} 技术指标分析"
        
        # Create technical indicators content
        content_text = "技术指标概览:\n\n"
        
        if 'rsi' in technical_indicators:
            rsi_current = technical_indicators['rsi'].iloc[-1]
            content_text += f"• RSI (14日): {rsi_current:.2f}\n"
            if rsi_current > 70:
                content_text += "  - 超买信号\n"
            elif rsi_current < 30:
                content_text += "  - 超卖信号\n"
            else:
                content_text += "  - 中性区间\n"
            content_text += "\n"
        
        if 'macd' in technical_indicators:
            macd_line = technical_indicators['macd'].iloc[-1]
            macd_signal = technical_indicators['macd_signal'].iloc[-1]
            content_text += f"• MACD: {macd_line:.4f}\n"
            content_text += f"• MACD信号线: {macd_signal:.4f}\n"
            if macd_line > macd_signal:
                content_text += "  - 看涨信号\n"
            else:
                content_text += "  - 看跌信号\n"
            content_text += "\n"
        
        content_text += "\n注意：此分析仅供参考，不构成投资建议。"
        
        # Add content to slide
        content = slide.placeholders[1]
        content.text = content_text
        
        # Format content text
        content_frame = content.text_frame
        for paragraph in content_frame.paragraphs:
            paragraph.font.size = Pt(16)
            paragraph.font.name = 'Microsoft YaHei'
    
    def _add_summary_slide(self, stock_symbol, stock_data):
        """Add summary slide"""
        slide_layout = self.presentation.slide_layouts[1]  # Title and content layout
        slide = self.presentation.slides.add_slide(slide_layout)
        
        # Set title
        title = slide.shapes.title
        title.text = "分析总结"
        
        # Calculate summary metrics
        total_return = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100
        volatility = stock_data['Close'].pct_change().std() * 100
        max_drawdown = ((stock_data['Close'].cummax() - stock_data['Close']) / stock_data['Close'].cummax()).max() * 100
        
        # Create summary content
        content_text = f"""股票分析总结 ({stock_symbol.upper()}):

投资回报分析:
• 期间总回报: {total_return:+.2f}%
• 价格波动率: {volatility:.2f}%
• 最大回撤: {max_drawdown:.2f}%

风险评估:
"""
        if volatility > 3:
            content_text += "• 高波动性股票，风险较大\n"
        elif volatility > 1.5:
            content_text += "• 中等波动性股票，风险适中\n"
        else:
            content_text += "• 低波动性股票，风险较小\n"

        content_text += f"""
数据来源: Yahoo Finance
分析工具: Stock Data Analysis 系统
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}

免责声明:
本报告仅供参考，不构成投资建议。投资有风险，入市需谨慎。
"""
        
        # Add content to slide
        content = slide.placeholders[1]
        content.text = content_text
        
        # Format content text
        content_frame = content.text_frame
        for paragraph in content_frame.paragraphs:
            paragraph.font.size = Pt(14)
            paragraph.font.name = 'Microsoft YaHei'
    
    def cleanup_temp_files(self):
        """Clean up temporary files"""
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except:
                pass
        self.temp_files.clear()


def create_stock_presentation(stock_symbol, stock_data, technical_indicators=None, show_ma=False, show_bollinger=False):
    """
    Convenience function to create a stock analysis presentation
    
    Args:
        stock_symbol (str): Stock symbol
        stock_data (pd.DataFrame): Stock price data
        technical_indicators (dict): Technical indicator data
        show_ma (bool): Show moving averages
        show_bollinger (bool): Show Bollinger bands
    
    Returns:
        str: Path to generated PowerPoint file
    """
    generator = StockPPTGenerator()
    
    chart_config = {
        'show_ma': show_ma,
        'show_bollinger': show_bollinger
    }
    
    try:
        ppt_path = generator.create_presentation(
            stock_symbol, 
            stock_data, 
            chart_config, 
            technical_indicators
        )
        return ppt_path
    finally:
        generator.cleanup_temp_files()