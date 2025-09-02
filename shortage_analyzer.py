import re
import json
from typing import List, Dict, Any, Tuple
from datetime import datetime
import logging
from textblob import TextBlob
import openai
import os

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ShortageAnalyzer:
    """短缺分析器，分析新闻中的短缺影响程度和范围"""
    
    def __init__(self, openai_api_key: str = None):
        self.openai_api_key = openai_api_key or os.getenv('OPENAI_API_KEY')
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        # 影响级别定义
        self.impact_levels = {
            'global': '全球性',
            'national': '国家级', 
            'regional': '区域级',
            'company': '公司级',
            'minor': '微小级别'
        }
        
        # 短缺类型定义
        self.shortage_types = {
            'raw_material': '原材料短缺',
            'component': '零部件短缺',
            'energy': '能源短缺',
            'logistics': '物流短缺',
            'labor': '劳动力短缺',
            'technology': '技术短缺',
            'financial': '资金短缺'
        }
        
        # 地理区域映射
        self.geographic_regions = {
            'china': ['中国', 'china', 'chinese'],
            'usa': ['美国', 'united states', 'usa', 'american'],
            'europe': ['欧洲', 'europe', 'european', 'eu'],
            'asia': ['亚洲', 'asia', 'asian'],
            'middle_east': ['中东', 'middle east'],
            'africa': ['非洲', 'africa', 'african'],
            'latin_america': ['拉丁美洲', 'latin america'],
            'global': ['全球', 'global', 'worldwide', 'international']
        }
    
    def analyze_shortage_impact(self, news_articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """分析新闻中的短缺影响"""
        analyzed_shortages = []
        
        for article in news_articles:
            try:
                shortage_info = self._extract_shortage_info(article)
                if shortage_info:
                    shortage_info['source_article'] = {
                        'title': article['title'],
                        'url': article['url'],
                        'published_date': article['published_date']
                    }
                    analyzed_shortages.append(shortage_info)
                    
            except Exception as e:
                logger.error(f"Error analyzing article: {e}")
                continue
        
        return analyzed_shortages
    
    def _extract_shortage_info(self, article: Dict[str, Any]) -> Dict[str, Any]:
        """从单篇文章中提取短缺信息"""
        text = article['title'] + ' ' + article['text']
        
        # 使用规则和AI分析相结合的方法
        shortage_info = {
            'shortage_type': self._identify_shortage_type(text),
            'affected_commodity': self._identify_affected_commodity(text),
            'impact_level': self._assess_impact_level(text),
            'affected_regions': self._identify_affected_regions(text),
            'affected_companies': self._identify_affected_companies(text),
            'shortage_duration': self._estimate_shortage_duration(text),
            'confidence_score': self._calculate_confidence_score(text),
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # 如果配置了OpenAI API，使用AI进行深度分析
        if self.openai_api_key:
            ai_analysis = self._ai_enhanced_analysis(text)
            shortage_info.update(ai_analysis)
        
        return shortage_info
    
    def _identify_shortage_type(self, text: str) -> str:
        """识别短缺类型"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['chip', 'semiconductor', 'processor']):
            return 'component'
        elif any(word in text_lower for word in ['oil', 'gas', 'energy', 'electricity']):
            return 'energy'
        elif any(word in text_lower for word in ['rare earth', 'mineral', 'metal', 'ore']):
            return 'raw_material'
        elif any(word in text_lower for word in ['logistics', 'transport', 'shipping', 'warehouse']):
            return 'logistics'
        elif any(word in text_lower for word in ['labor', 'worker', 'staff', 'employee']):
            return 'labor'
        elif any(word in text_lower for word in ['technology', 'patent', 'license']):
            return 'technology'
        elif any(word in text_lower for word in ['funding', 'capital', 'investment', 'money']):
            return 'financial'
        else:
            return 'raw_material'  # 默认类型
    
    def _identify_affected_commodity(self, text: str) -> str:
        """识别受影响的商品"""
        # 常见商品关键词
        commodities = {
            'semiconductors': ['chip', 'semiconductor', 'processor', 'microchip'],
            'rare_earths': ['rare earth', 'lanthanide', 'neodymium', 'dysprosium'],
            'oil_gas': ['oil', 'gas', 'petroleum', 'natural gas', 'lng'],
            'steel': ['steel', 'iron', 'metal'],
            'grain': ['grain', 'wheat', 'corn', 'rice', 'soybean'],
            'lithium': ['lithium', 'battery', 'ev battery'],
            'copper': ['copper', 'copper ore'],
            'aluminum': ['aluminum', 'aluminium', 'bauxite']
        }
        
        text_lower = text.lower()
        for commodity, keywords in commodities.items():
            if any(keyword in text_lower for keyword in keywords):
                return commodity
        
        return 'general'
    
    def _assess_impact_level(self, text: str) -> str:
        """评估影响级别"""
        text_lower = text.lower()
        
        # 全球性指标
        global_indicators = ['global', 'worldwide', 'international', 'world', 'global market']
        if any(indicator in text_lower for indicator in global_indicators):
            return 'global'
        
        # 国家级指标
        national_indicators = ['national', 'country', 'nation', 'federal', 'government']
        if any(indicator in text_lower for indicator in national_indicators):
            return 'national'
        
        # 区域级指标
        regional_indicators = ['region', 'regional', 'area', 'zone', 'province', 'state']
        if any(indicator in text_lower for indicator in regional_indicators):
            return 'regional'
        
        # 公司级指标
        company_indicators = ['company', 'corporation', 'firm', 'enterprise', 'business']
        if any(indicator in text_lower for indicator in company_indicators):
            return 'company'
        
        return 'minor'
    
    def _identify_affected_regions(self, text: str) -> List[str]:
        """识别受影响的地区"""
        affected_regions = []
        text_lower = text.lower()
        
        for region, keywords in self.geographic_regions.items():
            if any(keyword.lower() in text_lower for keyword in keywords):
                affected_regions.append(region)
        
        return affected_regions
    
    def _identify_affected_companies(self, text: str) -> List[str]:
        """识别受影响的公司"""
        # 使用正则表达式匹配公司名称
        company_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc|Corp|Corporation|Company|Ltd|Limited|LLC)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Group|Holdings|International|Global)\b'
        ]
        
        companies = []
        for pattern in company_patterns:
            matches = re.findall(pattern, text)
            companies.extend(matches)
        
        return list(set(companies))
    
    def _estimate_shortage_duration(self, text: str) -> str:
        """估算短缺持续时间"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['temporary', 'short-term', 'weeks', 'months']):
            return 'short_term'
        elif any(word in text_lower for word in ['long-term', 'years', 'permanent', 'structural']):
            return 'long_term'
        elif any(word in text_lower for word in ['ongoing', 'continuing', 'persistent']):
            return 'ongoing'
        else:
            return 'unknown'
    
    def _calculate_confidence_score(self, text: str) -> float:
        """计算分析结果的置信度分数"""
        score = 0.0
        
        # 基于文本长度和关键词密度
        word_count = len(text.split())
        if word_count > 100:
            score += 2.0
        
        # 基于具体性指标
        if re.search(r'\d+', text):  # 包含数字
            score += 1.0
        if re.search(r'\$[\d,]+', text):  # 包含金额
            score += 1.0
        if re.search(r'\b\d{4}\b', text):  # 包含年份
            score += 1.0
        
        # 基于情感分析
        try:
            blob = TextBlob(text)
            if abs(blob.sentiment.polarity) > 0.3:  # 强烈情感
                score += 1.0
        except:
            pass
        
        return min(score, 10.0)
    
    def _ai_enhanced_analysis(self, text: str) -> Dict[str, Any]:
        """使用AI进行增强分析"""
        try:
            if not self.openai_api_key:
                return {}
            
            prompt = f"""
            请分析以下新闻文本，识别供应短缺相关信息：
            
            文本：{text[:2000]}
            
            请以JSON格式返回以下信息：
            {{
                "shortage_summary": "短缺的简要描述",
                "economic_impact": "经济影响分析",
                "affected_industries": ["受影响的行业列表"],
                "investment_opportunities": ["投资机会描述"],
                "risk_factors": ["风险因素"],
                "timeline": "预期时间线"
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3
            )
            
            ai_response = response.choices[0].message.content
            try:
                return json.loads(ai_response)
            except json.JSONDecodeError:
                return {"ai_analysis": ai_response}
                
        except Exception as e:
            logger.warning(f"AI analysis failed: {e}")
            return {}
    
    def save_analysis_results(self, results: List[Dict[str, Any]], filename: str = None):
        """保存分析结果到文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"shortage_analysis_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            logger.info(f"Analysis results saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving analysis results: {e}")
    
    def generate_summary_report(self, analyzed_shortages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成汇总报告"""
        if not analyzed_shortages:
            return {}
        
        # 统计各影响级别的数量
        impact_counts = {}
        for shortage in analyzed_shortages:
            level = shortage.get('impact_level', 'unknown')
            impact_counts[level] = impact_counts.get(level, 0) + 1
        
        # 统计短缺类型分布
        type_counts = {}
        for shortage in analyzed_shortages:
            shortage_type = shortage.get('shortage_type', 'unknown')
            type_counts[shortage_type] = type_counts.get(shortage_type, 0) + 1
        
        # 统计受影响地区
        region_counts = {}
        for shortage in analyzed_shortages:
            regions = shortage.get('affected_regions', [])
            for region in regions:
                region_counts[region] = region_counts.get(region, 0) + 1
        
        return {
            'total_shortages': len(analyzed_shortages),
            'impact_level_distribution': impact_counts,
            'shortage_type_distribution': type_counts,
            'affected_regions_distribution': region_counts,
            'average_confidence_score': sum(s.get('confidence_score', 0) for s in analyzed_shortages) / len(analyzed_shortages),
            'generated_at': datetime.now().isoformat()
        }

if __name__ == "__main__":
    # 测试短缺分析器
    analyzer = ShortageAnalyzer()
    
    # 模拟新闻数据
    test_news = [
        {
            'title': 'China restricts rare earth exports, causing global supply concerns',
            'text': 'China has announced new restrictions on rare earth exports, which could lead to global supply shortages in the semiconductor and electric vehicle industries.',
            'url': 'https://example.com/news1',
            'published_date': '2024-01-15T10:00:00Z'
        },
        {
            'title': 'US chip shortage affects automotive production',
            'text': 'The ongoing semiconductor shortage in the United States is causing delays in automotive production across major manufacturers.',
            'url': 'https://example.com/news2',
            'published_date': '2024-01-15T11:00:00Z'
        }
    ]
    
    # 分析短缺
    results = analyzer.analyze_shortage_impact(test_news)
    
    print("短缺分析结果:")
    for i, result in enumerate(results):
        print(f"\n{i+1}. 短缺类型: {result['shortage_type']}")
        print(f"   影响级别: {result['impact_level']}")
        print(f"   受影响地区: {result['affected_regions']}")
        print(f"   置信度: {result['confidence_score']:.2f}")
    
    # 生成汇总报告
    summary = analyzer.generate_summary_report(results)
    print(f"\n汇总报告: {summary}")
    
    # 保存结果
    analyzer.save_analysis_results(results)
