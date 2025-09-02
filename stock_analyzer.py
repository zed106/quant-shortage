import yfinance as yf
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
import logging
from datetime import datetime, timedelta
import json
import os
from alpha_vantage.fundamentaldata import FundamentalData
from alpha_vantage.timeseries import TimeSeries

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockAnalyzer:
    """股票分析器，分析短缺对上市公司的影响并识别投资机会"""
    
    def __init__(self, alpha_vantage_api_key: str = None):
        self.alpha_vantage_api_key = alpha_vantage_api_key or os.getenv('ALPHA_VANTAGE_API_KEY')
        
        # 行业分类映射
        self.industry_mapping = {
            'semiconductors': ['TSM', 'INTC', 'AMD', 'NVDA', 'QCOM', 'AVGO', 'TXN', 'MU', 'KLAC', 'LRCX'],
            'rare_earths': ['MP', 'LYV', 'REEMF', 'AVLNF', 'URRE', 'UAMY', 'ASM', 'GWMGF'],
            'oil_gas': ['XOM', 'CVX', 'COP', 'EOG', 'PXD', 'SLB', 'HAL', 'BKR', 'KMI', 'OKE'],
            'steel': ['NUE', 'STLD', 'X', 'CLF', 'RS', 'CMC', 'SCHN', 'ATI', 'WOR', 'ZEUS'],
            'grain': ['ADM', 'BG', 'BUNGE', 'AGRO', 'FDP', 'INGR', 'SMG', 'MOS', 'NTR', 'CF'],
            'lithium': ['ALB', 'SQM', 'LTHM', 'LAC', 'PLL', 'LIVN', 'LIT', 'LITM', 'LPI', 'LTR'],
            'copper': ['FCX', 'SCCO', 'BHP', 'RIO', 'GLNCY', 'TECK', 'HBM', 'ERO', 'IVN', 'CSCO'],
            'aluminum': ['AA', 'CENX', 'KALU', 'AL', 'ACH', 'CSTM', 'Norsk Hydro', 'Rusal', 'Alcoa'],
            'logistics': ['UPS', 'FDX', 'DHL', 'CHRW', 'EXPD', 'JBHT', 'XPO', 'ODFL', 'SAIA', 'LSTR'],
            'automotive': ['TSLA', 'GM', 'F', 'TM', 'HMC', 'BMWYY', 'MBGYY', 'VWAGY', 'STLA', 'RACE']
        }
        
        # 地区股票映射
        self.regional_stocks = {
            'usa': {
                'semiconductors': ['INTC', 'AMD', 'NVDA', 'QCOM', 'AVGO', 'TXN', 'MU'],
                'rare_earths': ['MP', 'LYV', 'URRE', 'UAMY'],
                'oil_gas': ['XOM', 'CVX', 'COP', 'EOG', 'PXD'],
                'steel': ['NUE', 'STLD', 'X', 'CLF', 'RS'],
                'lithium': ['ALB', 'LTHM', 'LAC', 'PLL']
            },
            'china': {
                'semiconductors': ['SMIC', 'Huawei', 'ZTE'],
                'rare_earths': ['China Rare Earth', 'Inner Mongolia Baotou Steel'],
                'steel': ['Baosteel', 'Hebei Iron and Steel'],
                'lithium': ['Ganfeng Lithium', 'Tianqi Lithium']
            },
            'europe': {
                'semiconductors': ['ASML', 'Infineon', 'STMicroelectronics'],
                'rare_earths': ['REE', 'Neo Performance Materials'],
                'oil_gas': ['Shell', 'BP', 'TotalEnergies'],
                'steel': ['ArcelorMittal', 'ThyssenKrupp']
            }
        }
    
    def identify_opportunity_stocks(self, shortage_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """根据短缺分析识别机会股票"""
        opportunity_stocks = []
        
        # 获取短缺类型和受影响地区
        shortage_type = shortage_analysis.get('shortage_type')
        affected_regions = shortage_analysis.get('affected_regions', [])
        affected_commodity = shortage_analysis.get('affected_commodity')
        
        # 识别受益行业
        beneficiary_industries = self._identify_beneficiary_industries(shortage_type, affected_commodity)
        
        # 根据地区识别具体股票
        for region in affected_regions:
            if region in self.regional_stocks:
                region_stocks = self.regional_stocks[region]
                
                for industry in beneficiary_industries:
                    if industry in region_stocks:
                        stocks = region_stocks[industry]
                        
                        for stock_symbol in stocks:
                            try:
                                stock_info = self._analyze_stock(stock_symbol, shortage_analysis)
                                if stock_info:
                                    opportunity_stocks.append(stock_info)
                            except Exception as e:
                                logger.warning(f"Error analyzing stock {stock_symbol}: {e}")
                                continue
        
        # 按机会分数排序
        opportunity_stocks.sort(key=lambda x: x.get('opportunity_score', 0), reverse=True)
        
        return opportunity_stocks
    
    def _identify_beneficiary_industries(self, shortage_type: str, affected_commodity: str) -> List[str]:
        """识别受益行业"""
        beneficiaries = []
        
        # 根据短缺类型和商品识别受益行业
        if shortage_type == 'raw_material':
            if affected_commodity == 'rare_earths':
                beneficiaries.extend(['semiconductors', 'electric_vehicles', 'renewable_energy'])
            elif affected_commodity == 'lithium':
                beneficiaries.extend(['electric_vehicles', 'battery_manufacturing', 'energy_storage'])
            elif affected_commodity == 'copper':
                beneficiaries.extend(['construction', 'electrical_equipment', 'automotive'])
            elif affected_commodity == 'steel':
                beneficiaries.extend(['construction', 'automotive', 'machinery'])
        
        elif shortage_type == 'component':
            if affected_commodity == 'semiconductors':
                beneficiaries.extend(['semiconductor_equipment', 'semiconductor_materials', 'alternative_technologies'])
        
        elif shortage_type == 'energy':
            if affected_commodity == 'oil_gas':
                beneficiaries.extend(['renewable_energy', 'electric_vehicles', 'energy_efficiency'])
        
        elif shortage_type == 'logistics':
            beneficiaries.extend(['local_manufacturing', 'domestic_suppliers', 'logistics_technology'])
        
        # 添加通用受益行业
        beneficiaries.extend(['substitute_products', 'alternative_suppliers', 'local_manufacturers'])
        
        return list(set(beneficiaries))
    
    def _analyze_stock(self, stock_symbol: str, shortage_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """分析单只股票"""
        try:
            # 获取股票基本信息
            stock = yf.Ticker(stock_symbol)
            info = stock.info
            
            # 计算机会分数
            opportunity_score = self._calculate_opportunity_score(stock_symbol, shortage_analysis)
            
            # 获取财务指标
            financial_metrics = self._get_financial_metrics(stock_symbol)
            
            # 获取技术指标
            technical_indicators = self._get_technical_indicators(stock_symbol)
            
            stock_info = {
                'symbol': stock_symbol,
                'company_name': info.get('longName', 'Unknown'),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'market_cap': info.get('marketCap', 0),
                'current_price': info.get('currentPrice', 0),
                'opportunity_score': opportunity_score,
                'shortage_impact': self._assess_shortage_impact_on_stock(stock_symbol, shortage_analysis),
                'financial_metrics': financial_metrics,
                'technical_indicators': technical_indicators,
                'risk_assessment': self._assess_stock_risk(stock_symbol),
                'investment_recommendation': self._generate_investment_recommendation(opportunity_score, financial_metrics, technical_indicators),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            return stock_info
            
        except Exception as e:
            logger.error(f"Error analyzing stock {stock_symbol}: {e}")
            return None
    
    def _calculate_opportunity_score(self, stock_symbol: str, shortage_analysis: Dict[str, Any]) -> float:
        """计算股票的机会分数"""
        score = 0.0
        
        # 基于短缺影响级别
        impact_level = shortage_analysis.get('impact_level', 'minor')
        impact_scores = {
            'global': 10.0,
            'national': 8.0,
            'regional': 6.0,
            'company': 4.0,
            'minor': 2.0
        }
        score += impact_scores.get(impact_level, 0)
        
        # 基于短缺持续时间
        duration = shortage_analysis.get('shortage_duration', 'unknown')
        duration_scores = {
            'long_term': 5.0,
            'ongoing': 3.0,
            'short_term': 1.0,
            'unknown': 0.0
        }
        score += duration_scores.get(duration, 0)
        
        # 基于置信度
        confidence = shortage_analysis.get('confidence_score', 0)
        score += confidence * 0.5
        
        # 基于公司规模（小公司可能受益更多）
        try:
            stock = yf.Ticker(stock_symbol)
            market_cap = stock.info.get('marketCap', 0)
            if market_cap < 1e9:  # 小于10亿美元
                score += 2.0
            elif market_cap < 1e10:  # 小于100亿美元
                score += 1.0
        except:
            pass
        
        return min(score, 20.0)
    
    def _assess_shortage_impact_on_stock(self, stock_symbol: str, shortage_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """评估短缺对特定股票的影响"""
        impact = {
            'direct_benefit': False,
            'indirect_benefit': False,
            'substitute_supplier': False,
            'local_advantage': False,
            'technology_advantage': False
        }
        
        # 分析公司是否直接受益
        stock = yf.Ticker(stock_symbol)
        company_name = stock.info.get('longName', '').lower()
        business_description = stock.info.get('longBusinessSummary', '').lower()
        
        shortage_type = shortage_analysis.get('shortage_type', '')
        affected_commodity = shortage_analysis.get('affected_commodity', '')
        
        # 检查是否生产短缺商品
        if shortage_type == 'raw_material':
            if any(word in business_description for word in ['rare earth', 'mineral', 'mining']):
                impact['direct_benefit'] = True
        
        elif shortage_type == 'component':
            if any(word in business_description for word in ['semiconductor', 'chip', 'processor']):
                impact['direct_benefit'] = True
        
        # 检查是否提供替代方案
        if 'alternative' in business_description or 'substitute' in business_description:
            impact['substitute_supplier'] = True
        
        # 检查本地优势
        if 'local' in business_description or 'domestic' in business_description:
            impact['local_advantage'] = True
        
        return impact
    
    def _get_financial_metrics(self, stock_symbol: str) -> Dict[str, Any]:
        """获取财务指标"""
        try:
            stock = yf.Ticker(stock_symbol)
            
            # 获取财务报表
            balance_sheet = stock.balance_sheet
            income_stmt = stock.income_stmt
            cash_flow = stock.cash_flow
            
            metrics = {}
            
            if not balance_sheet.empty:
                latest_bs = balance_sheet.iloc[:, 0]
                metrics['total_debt'] = latest_bs.get('Total Debt', 0)
                metrics['total_equity'] = latest_bs.get('Total Stockholder Equity', 0)
                metrics['debt_to_equity'] = metrics['total_debt'] / metrics['total_equity'] if metrics['total_equity'] != 0 else 0
            
            if not income_stmt.empty:
                latest_is = income_stmt.iloc[:, 0]
                metrics['revenue'] = latest_is.get('Total Revenue', 0)
                metrics['net_income'] = latest_is.get('Net Income', 0)
                metrics['profit_margin'] = metrics['net_income'] / metrics['revenue'] if metrics['revenue'] != 0 else 0
            
            if not cash_flow.empty:
                latest_cf = cash_flow.iloc[:, 0]
                metrics['operating_cash_flow'] = latest_cf.get('Operating Cash Flow', 0)
                metrics['free_cash_flow'] = latest_cf.get('Free Cash Flow', 0)
            
            return metrics
            
        except Exception as e:
            logger.warning(f"Error getting financial metrics for {stock_symbol}: {e}")
            return {}
    
    def _get_technical_indicators(self, stock_symbol: str) -> Dict[str, Any]:
        """获取技术指标"""
        try:
            stock = yf.Ticker(stock_symbol)
            
            # 获取历史价格数据
            hist = stock.history(period="1y")
            
            if hist.empty:
                return {}
            
            # 计算移动平均线
            hist['SMA_20'] = hist['Close'].rolling(window=20).mean()
            hist['SMA_50'] = hist['Close'].rolling(window=50).mean()
            
            # 计算相对强弱指数 (RSI)
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            hist['RSI'] = 100 - (100 / (1 + rs))
            
            # 计算布林带
            hist['BB_middle'] = hist['Close'].rolling(window=20).mean()
            bb_std = hist['Close'].rolling(window=20).std()
            hist['BB_upper'] = hist['BB_middle'] + (bb_std * 2)
            hist['BB_lower'] = hist['BB_middle'] - (bb_std * 2)
            
            latest = hist.iloc[-1]
            
            indicators = {
                'current_price': latest['Close'],
                'sma_20': latest['SMA_20'],
                'sma_50': latest['SMA_50'],
                'rsi': latest['RSI'],
                'bb_upper': latest['BB_upper'],
                'bb_lower': latest['BB_lower'],
                'price_vs_sma20': (latest['Close'] - latest['SMA_20']) / latest['SMA_20'] * 100,
                'price_vs_sma50': (latest['Close'] - latest['SMA_50']) / latest['SMA_50'] * 100
            }
            
            return indicators
            
        except Exception as e:
            logger.warning(f"Error getting technical indicators for {stock_symbol}: {e}")
            return {}
    
    def _assess_stock_risk(self, stock_symbol: str) -> Dict[str, Any]:
        """评估股票风险"""
        risk_assessment = {
            'volatility_risk': 'low',
            'liquidity_risk': 'low',
            'financial_risk': 'low',
            'overall_risk': 'low'
        }
        
        try:
            stock = yf.Ticker(stock_symbol)
            hist = stock.history(period="1y")
            
            if not hist.empty:
                # 计算波动率
                returns = hist['Close'].pct_change().dropna()
                volatility = returns.std() * np.sqrt(252)  # 年化波动率
                
                if volatility > 0.4:
                    risk_assessment['volatility_risk'] = 'high'
                elif volatility > 0.25:
                    risk_assessment['volatility_risk'] = 'medium'
                
                # 计算流动性（基于平均成交量）
                avg_volume = hist['Volume'].mean()
                if avg_volume < 1000000:  # 少于100万股
                    risk_assessment['liquidity_risk'] = 'high'
                elif avg_volume < 5000000:  # 少于500万股
                    risk_assessment['liquidity_risk'] = 'medium'
            
            # 评估整体风险
            risk_scores = {
                'low': 1, 'medium': 2, 'high': 3
            }
            
            total_risk = sum(risk_scores[risk_assessment[key]] for key in ['volatility_risk', 'liquidity_risk', 'financial_risk'])
            
            if total_risk <= 4:
                risk_assessment['overall_risk'] = 'low'
            elif total_risk <= 6:
                risk_assessment['overall_risk'] = 'medium'
            else:
                risk_assessment['overall_risk'] = 'high'
                
        except Exception as e:
            logger.warning(f"Error assessing risk for {stock_symbol}: {e}")
        
        return risk_assessment
    
    def _generate_investment_recommendation(self, opportunity_score: float, financial_metrics: Dict, technical_indicators: Dict) -> Dict[str, Any]:
        """生成投资建议"""
        recommendation = {
            'action': 'hold',
            'confidence': 'low',
            'reasoning': [],
            'target_price': None,
            'stop_loss': None
        }
        
        # 基于机会分数
        if opportunity_score >= 15:
            recommendation['action'] = 'strong_buy'
            recommendation['confidence'] = 'high'
            recommendation['reasoning'].append(f"高机会分数: {opportunity_score:.1f}/20")
        elif opportunity_score >= 10:
            recommendation['action'] = 'buy'
            recommendation['confidence'] = 'medium'
            recommendation['reasoning'].append(f"中等机会分数: {opportunity_score:.1f}/20")
        elif opportunity_score >= 5:
            recommendation['action'] = 'hold'
            recommendation['confidence'] = 'medium'
            recommendation['reasoning'].append(f"低机会分数: {opportunity_score:.1f}/20")
        else:
            recommendation['action'] = 'sell'
            recommendation['confidence'] = 'low'
            recommendation['reasoning'].append(f"极低机会分数: {opportunity_score:.1f}/20")
        
        # 基于技术指标
        if technical_indicators:
            current_price = technical_indicators.get('current_price', 0)
            sma_20 = technical_indicators.get('sma_20', 0)
            sma_50 = technical_indicators.get('sma_50', 0)
            rsi = technical_indicators.get('rsi', 50)
            
            if current_price > sma_20 > sma_50:
                recommendation['reasoning'].append("价格趋势向上")
                if recommendation['action'] == 'hold':
                    recommendation['action'] = 'buy'
            elif current_price < sma_20 < sma_50:
                recommendation['reasoning'].append("价格趋势向下")
                if recommendation['action'] == 'buy':
                    recommendation['action'] = 'hold'
            
            if rsi > 70:
                recommendation['reasoning'].append("RSI显示超买")
            elif rsi < 30:
                recommendation['reasoning'].append("RSI显示超卖")
        
        # 设置目标价格和止损
        if technical_indicators and recommendation['action'] in ['buy', 'strong_buy']:
            current_price = technical_indicators.get('current_price', 0)
            if current_price > 0:
                recommendation['target_price'] = current_price * 1.15  # 15%上涨目标
                recommendation['stop_loss'] = current_price * 0.90    # 10%止损
        
        return recommendation
    
    def save_analysis_results(self, results: List[Dict[str, Any]], filename: str = None):
        """保存分析结果到文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"stock_analysis_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2, default=str)
            logger.info(f"Stock analysis results saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving stock analysis results: {e}")

if __name__ == "__main__":
    # 测试股票分析器
    analyzer = StockAnalyzer()
    
    # 模拟短缺分析数据
    test_shortage = {
        'shortage_type': 'raw_material',
        'affected_commodity': 'rare_earths',
        'impact_level': 'global',
        'affected_regions': ['usa', 'europe'],
        'shortage_duration': 'long_term',
        'confidence_score': 8.5
    }
    
    # 识别机会股票
    opportunity_stocks = analyzer.identify_opportunity_stocks(test_shortage)
    
    print(f"识别到 {len(opportunity_stocks)} 只机会股票:")
    for i, stock in enumerate(opportunity_stocks[:5]):
        print(f"\n{i+1}. {stock['company_name']} ({stock['symbol']})")
        print(f"   机会分数: {stock['opportunity_score']:.1f}")
        print(f"   投资建议: {stock['investment_recommendation']['action']}")
        print(f"   置信度: {stock['investment_recommendation']['confidence']}")
    
    # 保存结果
    if opportunity_stocks:
        analyzer.save_analysis_results(opportunity_stocks)
