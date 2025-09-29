"""
News sentiment analysis and financial events integration using Alpha Vantage API
"""
import requests
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import os
from typing import Dict, List, Optional, Tuple
import json


class NewsAnalyzer:
    """Alpha Vantage news sentiment analyzer"""
    
    def __init__(self):
        self.api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.base_url = 'https://www.alphavantage.co/query'
        
    def get_news_sentiment(self, symbol: str, limit: int = 50, time_from: Optional[str] = None, 
                          time_to: Optional[str] = None) -> Optional[Dict]:
        """
        Get news sentiment data for a stock symbol
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            limit: Number of news items to return (max 1000)
            time_from: Start date in YYYYMMDDTHHMM format
            time_to: End date in YYYYMMDDTHHMM format
            
        Returns:
            Dict with news sentiment data or None if error
        """
        if not self.api_key:
            st.error("Alpha Vantage API密钥未找到。请设置ALPHA_VANTAGE_API_KEY环境变量。")
            return None
            
        params = {
            'function': 'NEWS_SENTIMENT',
            'tickers': symbol,
            'apikey': self.api_key,
            'limit': limit
        }
        
        # Add time filters if provided
        if time_from:
            params['time_from'] = time_from
        if time_to:
            params['time_to'] = time_to
            
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if 'Error Message' in data:
                st.error(f"API错误: {data['Error Message']}")
                return None
            elif 'Note' in data:
                st.warning(f"API限制: {data['Note']}")
                return None
            elif 'Information' in data:
                st.info(f"API信息: {data['Information']}")
                return None
                
            return data
            
        except requests.exceptions.RequestException as e:
            st.error(f"获取新闻数据时出错: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            st.error(f"解析新闻数据时出错: {str(e)}")
            return None
    
    def process_news_data(self, news_data: Dict) -> Tuple[pd.DataFrame, Dict]:
        """
        Process raw news sentiment data into structured format
        
        Args:
            news_data: Raw data from Alpha Vantage API
            
        Returns:
            Tuple of (news_dataframe, sentiment_summary)
        """
        if not news_data or 'feed' not in news_data:
            return pd.DataFrame(), {}
            
        # Extract news articles
        articles = []
        for article in news_data['feed']:
            processed_article = {
                'title': article.get('title', ''),
                'summary': article.get('summary', ''),
                'url': article.get('url', ''),
                'time_published': article.get('time_published', ''),
                'source': article.get('source', ''),
                'category_within_source': article.get('category_within_source', ''),
                'overall_sentiment_score': float(article.get('overall_sentiment_score', 0)),
                'overall_sentiment_label': article.get('overall_sentiment_label', 'Neutral'),
            }
            
            # Extract ticker-specific sentiment if available
            if 'ticker_sentiment' in article:
                for ticker_data in article['ticker_sentiment']:
                    processed_article[f'ticker_sentiment_score'] = float(ticker_data.get('ticker_sentiment_score', 0))
                    processed_article[f'ticker_sentiment_label'] = ticker_data.get('ticker_sentiment_label', 'Neutral')
                    processed_article[f'ticker_relevance_score'] = float(ticker_data.get('relevance_score', 0))
                    break  # Take first ticker sentiment
            
            # Parse publication time
            try:
                if processed_article['time_published']:
                    time_str = processed_article['time_published']
                    processed_article['published_datetime'] = datetime.strptime(time_str, '%Y%m%dT%H%M%S')
                else:
                    processed_article['published_datetime'] = None
            except ValueError:
                processed_article['published_datetime'] = None
            
            articles.append(processed_article)
        
        # Create DataFrame
        df = pd.DataFrame(articles)
        
        # Calculate sentiment summary with proper Alpha Vantage 5-level mapping
        sentiment_summary = {}
        if not df.empty:
            # Map Alpha Vantage's 5-level sentiment to 3 categories
            def map_sentiment_to_category(label):
                if label in ['Bullish', 'Somewhat-Bullish']:
                    return 'Positive'
                elif label in ['Bearish', 'Somewhat-Bearish']:
                    return 'Negative'
                else:  # Neutral
                    return 'Neutral'
            
            df['sentiment_category'] = df['overall_sentiment_label'].apply(map_sentiment_to_category)
            
            sentiment_summary = {
                'total_articles': len(df),
                'avg_sentiment_score': df['overall_sentiment_score'].mean(),
                'positive_count': len(df[df['sentiment_category'] == 'Positive']),
                'neutral_count': len(df[df['sentiment_category'] == 'Neutral']),
                'negative_count': len(df[df['sentiment_category'] == 'Negative']),
                'bullish_count': len(df[df['overall_sentiment_label'] == 'Bullish']),
                'somewhat_bullish_count': len(df[df['overall_sentiment_label'] == 'Somewhat-Bullish']),
                'somewhat_bearish_count': len(df[df['overall_sentiment_label'] == 'Somewhat-Bearish']),
                'bearish_count': len(df[df['overall_sentiment_label'] == 'Bearish']),
                'latest_article_time': df['published_datetime'].max() if df['published_datetime'].notna().any() else None,
                'sources': df['source'].value_counts().to_dict()
            }
        
        return df, sentiment_summary
    
    def get_market_sentiment_summary(self, symbol: str, days: int = 7) -> Optional[Dict]:
        """
        Get market sentiment summary for the past N days
        
        Args:
            symbol: Stock symbol
            days: Number of days to look back
            
        Returns:
            Dictionary with sentiment summary or None
        """
        # Calculate time range
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)
        
        time_from = start_time.strftime('%Y%m%dT%H%M')
        time_to = end_time.strftime('%Y%m%dT%H%M')
        
        # Get news data
        news_data = self.get_news_sentiment(
            symbol=symbol,
            limit=200,  # Get more articles for better analysis
            time_from=time_from,
            time_to=time_to
        )
        
        if not news_data:
            return None
            
        # Process data
        df, summary = self.process_news_data(news_data)
        
        return {
            'period_days': days,
            'news_df': df,
            'summary': summary,
            'raw_data': news_data
        }


def create_news_sentiment_ui(symbol: str):
    """
    Create news sentiment analysis UI component
    
    Args:
        symbol: Stock symbol to analyze
    """
    st.subheader("📰 新闻情绪分析")
    
    if not symbol:
        st.info("请先输入股票代码以获取新闻情绪数据")
        return
    
    analyzer = NewsAnalyzer()
    
    # Settings
    col1, col2 = st.columns([2, 1])
    
    with col1:
        days_back = st.selectbox(
            "分析时间范围",
            options=[1, 3, 7, 14, 30],
            index=2,  # Default to 7 days
            format_func=lambda x: f"过去 {x} 天"
        )
    
    with col2:
        if st.button("🔄 刷新新闻", use_container_width=True):
            st.session_state.news_refresh = True
    
    # Get and display sentiment data
    if st.button("📊 分析新闻情绪", use_container_width=True) or st.session_state.get('news_refresh', False):
        with st.spinner("正在获取新闻数据和情绪分析..."):
            sentiment_data = analyzer.get_market_sentiment_summary(symbol, days_back)
            
        if sentiment_data:
            news_df = sentiment_data['news_df']
            summary = sentiment_data['summary']
            
            if not news_df.empty:
                # Display sentiment summary
                st.markdown("### 📈 情绪总览")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "新闻总数",
                        summary['total_articles']
                    )
                
                with col2:
                    sentiment_score = summary['avg_sentiment_score']
                    sentiment_color = "green" if sentiment_score > 0 else "red" if sentiment_score < 0 else "gray"
                    st.metric(
                        "平均情绪评分",
                        f"{sentiment_score:.3f}",
                        delta=None
                    )
                
                with col3:
                    positive_pct = (summary['positive_count'] / summary['total_articles']) * 100
                    st.metric(
                        "看涨新闻占比",
                        f"{positive_pct:.1f}%"
                    )
                
                with col4:
                    negative_pct = (summary['negative_count'] / summary['total_articles']) * 100
                    st.metric(
                        "看跌新闻占比",
                        f"{negative_pct:.1f}%"
                    )
                
                # Sentiment distribution chart
                st.markdown("### 📊 情绪分布")
                
                # Show both 3-category and detailed 5-category views
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**总体情绪分类**")
                    sentiment_counts = {
                        '看涨': summary['positive_count'],
                        '中性': summary['neutral_count'],
                        '看跌': summary['negative_count']
                    }
                    
                    import plotly.graph_objects as go
                    
                    fig = go.Figure(data=[
                        go.Bar(
                            x=list(sentiment_counts.keys()),
                            y=list(sentiment_counts.values()),
                            marker_color=['green', 'gray', 'red'],
                            text=list(sentiment_counts.values()),
                            textposition='outside'
                        )
                    ])
                    
                    fig.update_layout(
                        title=f"情绪分布概览",
                        yaxis_title="新闻数量",
                        showlegend=False,
                        height=300
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("**详细情绪分析**")
                    detailed_counts = {
                        '强烈看涨': summary.get('bullish_count', 0),
                        '温和看涨': summary.get('somewhat_bullish_count', 0),
                        '中性': summary['neutral_count'],
                        '温和看跌': summary.get('somewhat_bearish_count', 0),
                        '强烈看跌': summary.get('bearish_count', 0)
                    }
                    
                    fig2 = go.Figure(data=[
                        go.Bar(
                            x=list(detailed_counts.keys()),
                            y=list(detailed_counts.values()),
                            marker_color=['darkgreen', 'lightgreen', 'gray', 'lightcoral', 'darkred'],
                            text=list(detailed_counts.values()),
                            textposition='outside'
                        )
                    ])
                    
                    fig2.update_layout(
                        title=f"5级情绪详细分析",
                        yaxis_title="新闻数量",
                        showlegend=False,
                        height=300,
                        xaxis_tickangle=-45
                    )
                    
                    st.plotly_chart(fig2, use_container_width=True)
                
                # Recent news articles
                st.markdown("### 📰 最新相关新闻")
                
                # Sort by publication time
                recent_news = news_df.sort_values('published_datetime', ascending=False).head(10)
                
                for _, article in recent_news.iterrows():
                    with st.expander(f"📄 {article['title'][:100]}..."):
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.markdown(f"**摘要**: {article['summary'][:300]}...")
                            st.markdown(f"**来源**: {article['source']}")
                            if article['published_datetime']:
                                st.markdown(f"**发布时间**: {article['published_datetime'].strftime('%Y-%m-%d %H:%M')}")
                            if article['url']:
                                st.markdown(f"[🔗 阅读全文]({article['url']})")
                        
                        with col2:
                            # Sentiment info with proper 5-level mapping
                            sentiment_label = article['overall_sentiment_label']
                            sentiment_score = article['overall_sentiment_score']
                            
                            if sentiment_label in ['Bullish', 'Somewhat-Bullish']:
                                emoji = "😊" if sentiment_label == 'Bullish' else "🙂"
                                label_cn = "强烈看涨" if sentiment_label == 'Bullish' else "温和看涨"
                                st.success(f"{emoji} {label_cn}\n评分: {sentiment_score:.3f}")
                            elif sentiment_label in ['Bearish', 'Somewhat-Bearish']:
                                emoji = "😟" if sentiment_label == 'Bearish' else "😐"
                                label_cn = "强烈看跌" if sentiment_label == 'Bearish' else "温和看跌"
                                st.error(f"{emoji} {label_cn}\n评分: {sentiment_score:.3f}")
                            else:
                                st.info(f"😐 中性\n评分: {sentiment_score:.3f}")
                            
                            # Show ticker-specific sentiment if available
                            ticker_score = article.get('ticker_sentiment_score')
                            ticker_label = article.get('ticker_sentiment_label', 'N/A')
                            ticker_relevance = article.get('ticker_relevance_score', 0)
                            
                            if ticker_score is not None and not pd.isna(ticker_score) and ticker_score != 0:
                                st.caption(f"🎯 针对{symbol}: {ticker_label} ({ticker_score:.3f})")
                            elif ticker_relevance > 0:
                                st.caption(f"📊 相关性: {ticker_relevance:.3f}")
                            else:
                                st.caption("📰 通用财经新闻")
                
                # News sources breakdown
                if summary['sources']:
                    st.markdown("### 📺 新闻来源分布")
                    
                    sources_df = pd.DataFrame(
                        list(summary['sources'].items()), 
                        columns=['来源', '新闻数量']
                    ).sort_values('新闻数量', ascending=False)
                    
                    st.dataframe(sources_df, hide_index=True, use_container_width=True)
                
            else:
                st.warning(f"过去{days_back}天内未找到关于 {symbol} 的相关新闻")
        else:
            st.error("获取新闻情绪数据失败，请稍后重试")
        
        # Clear refresh flag
        if 'news_refresh' in st.session_state:
            del st.session_state.news_refresh


def create_market_events_ui(symbol: str):
    """
    Create market events UI (using Alpha Vantage data when available)
    
    Args:
        symbol: Stock symbol to analyze
    """
    st.subheader("📅 重要事件")
    
    if not symbol:
        st.info("请先输入股票代码以查看重要事件")
        return
    
    # For now, show a placeholder since Alpha Vantage news can include earnings mentions
    st.info("重要事件功能正在开发中。目前可以通过新闻情绪分析查看相关的财报和重要事件新闻。")
    
    # Basic events placeholder
    events_data = [
        {"日期": "2024-11-01", "事件类型": "财报发布", "描述": "Q3 2024 财报发布"},
        {"日期": "2024-12-15", "事件类型": "分红派息", "描述": "季度分红派息"},
    ]
    
    events_df = pd.DataFrame(events_data)
    st.dataframe(events_df, hide_index=True, use_container_width=True)