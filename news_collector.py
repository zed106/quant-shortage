import requests
import newspaper
from newspaper import Article
import tweepy
import os
from datetime import datetime, timedelta
import json
from typing import List, Dict, Any
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsCollector:
    """新闻收集器，从多个来源获取新闻"""
    
    def __init__(self):
        self.news_sources = [
            'https://www.reuters.com',
            'https://www.bloomberg.com',
            'https://www.cnbc.com',
            'https://www.ft.com',
            'https://www.wsj.com',
            'https://www.bbc.com/news',
            'https://www.cnn.com',
            'https://www.nytimes.com'
        ]
        
        # 短缺相关关键词
        self.shortage_keywords = [
            'shortage', 'supply chain', 'export ban', 'import restriction',
            'sanction', 'embargo', 'trade war', 'shortfall', 'deficit',
            'supply disruption', 'production halt', 'factory shutdown',
            'logistics problem', 'transportation issue', 'warehouse shortage',
            'inventory shortage', 'raw material shortage', 'component shortage',
            'chip shortage', 'semiconductor shortage', 'energy shortage',
            'gas shortage', 'oil shortage', 'mineral shortage', 'rare earth',
            'supply constraint', 'capacity constraint', 'bottleneck'
        ]
        
        # 中文关键词
        self.chinese_keywords = [
            '短缺', '供应不足', '出口管制', '进口限制', '制裁', '禁运',
            '贸易战', '供应链', '生产中断', '工厂停产', '物流问题',
            '运输问题', '库存不足', '原材料短缺', '零部件短缺',
            '芯片短缺', '半导体短缺', '能源短缺', '天然气短缺',
            '石油短缺', '矿产短缺', '稀土', '供应约束', '产能约束'
        ]
        
    def collect_news_from_newspaper(self, source_url: str, limit: int = 10) -> List[Dict[str, Any]]:
        """从新闻网站收集新闻"""
        try:
            # 构建新闻源
            source = newspaper.build(source_url, memoize_articles=False)
            articles = []
            
            for article in source.articles[:limit]:
                try:
                    article.download()
                    article.parse()
                    
                    if article.title and article.text:
                        # 检查是否包含短缺相关关键词
                        if self._contains_shortage_keywords(article.title + ' ' + article.text):
                            articles.append({
                                'title': article.title,
                                'text': article.text[:1000],  # 限制文本长度
                                'url': article.url,
                                'published_date': article.publish_date.isoformat() if article.publish_date else None,
                                'source': source_url,
                                'relevance_score': self._calculate_relevance_score(article.title + ' ' + article.text)
                            })
                except Exception as e:
                    logger.warning(f"Error processing article: {e}")
                    continue
                    
            return articles
            
        except Exception as e:
            logger.error(f"Error collecting news from {source_url}: {e}")
            return []
    
    def collect_news_from_api(self, api_key: str = None) -> List[Dict[str, Any]]:
        """从新闻API收集新闻"""
        # 这里可以集成各种新闻API，如NewsAPI、GNews等
        # 目前返回空列表，需要配置相应的API密钥
        return []
    
    def _contains_shortage_keywords(self, text: str) -> bool:
        """检查文本是否包含短缺相关关键词"""
        text_lower = text.lower()
        
        # 检查英文关键词
        for keyword in self.shortage_keywords:
            if keyword.lower() in text_lower:
                return True
        
        # 检查中文关键词
        for keyword in self.chinese_keywords:
            if keyword in text:
                return True
        
        return False
    
    def _calculate_relevance_score(self, text: str) -> float:
        """计算新闻与短缺主题的相关性分数"""
        text_lower = text.lower()
        score = 0.0
        
        # 英文关键词权重
        for keyword in self.shortage_keywords:
            if keyword.lower() in text_lower:
                score += 1.0
        
        # 中文关键词权重
        for keyword in self.chinese_keywords:
            if keyword in text:
                score += 1.0
        
        # 根据关键词密度调整分数
        word_count = len(text.split())
        if word_count > 0:
            score = score / word_count * 1000  # 标准化分数
        
        return min(score, 10.0)  # 限制最高分数为10
    
    def collect_all_news(self, limit_per_source: int = 5) -> List[Dict[str, Any]]:
        """从所有新闻源收集新闻"""
        all_articles = []
        
        for source in self.news_sources:
            logger.info(f"Collecting news from {source}")
            articles = self.collect_news_from_newspaper(source, limit_per_source)
            all_articles.extend(articles)
        
        # 按相关性分数排序
        all_articles.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        logger.info(f"Collected {len(all_articles)} relevant articles")
        return all_articles
    
    def save_news_to_file(self, articles: List[Dict[str, Any]], filename: str = None):
        """保存新闻到文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"collected_news_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(articles, f, ensure_ascii=False, indent=2)
            logger.info(f"News saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving news to file: {e}")
    
    def load_news_from_file(self, filename: str) -> List[Dict[str, Any]]:
        """从文件加载新闻"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            logger.info(f"Loaded {len(articles)} articles from {filename}")
            return articles
        except Exception as e:
            logger.error(f"Error loading news from file: {e}")
            return []

if __name__ == "__main__":
    # 测试新闻收集器
    collector = NewsCollector()
    articles = collector.collect_all_news(limit_per_source=3)
    
    if articles:
        print(f"收集到 {len(articles)} 条相关新闻:")
        for i, article in enumerate(articles[:5]):
            print(f"\n{i+1}. {article['title']}")
            print(f"   来源: {article['source']}")
            print(f"   相关性分数: {article['relevance_score']:.2f}")
            print(f"   摘要: {article['text'][:200]}...")
        
        # 保存到文件
        collector.save_news_to_file(articles)
    else:
        print("未收集到相关新闻")
