import json
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from dataclasses import dataclass, asdict

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class InvestmentRecommendation:
    """投资推荐数据结构"""
    stock_symbol: str
    company_name: str
    recommendation_action: str
    confidence_level: str
    opportunity_score: float
    risk_level: str
    target_price: float
    stop_loss: float
    reasoning: List[str]
    shortage_impact: Dict[str, Any]
    financial_health: str
    technical_signal: str
    investment_horizon: str
    portfolio_allocation: float
    timestamp: str

class RecommendationEngine:
    """推荐引擎，整合所有分析结果并生成最终投资推荐"""
    
    def __init__(self):
        self.risk_tolerance_levels = {
            'conservative': {'max_risk': 0.2, 'max_allocation': 0.05},
            'moderate': {'max_risk': 0.4, 'max_allocation': 0.10},
            'aggressive': {'max_risk': 0.6, 'max_allocation': 0.15}
        }
        
        self.investment_horizons = {
            'short_term': '1-6个月',
            'medium_term': '6-18个月',
            'long_term': '18个月以上'
        }
    
    def generate_recommendations(self, 
                                shortage_analyses: List[Dict[str, Any]], 
                                stock_analyses: List[Dict[str, Any]],
                                user_risk_tolerance: str = 'moderate',
                                investment_amount: float = 100000) -> List[InvestmentRecommendation]:
        """生成综合投资推荐"""
        
        recommendations = []
        
        # 为每个短缺分析生成推荐
        for shortage in shortage_analyses:
            shortage_recommendations = self._generate_shortage_based_recommendations(
                shortage, stock_analyses, user_risk_tolerance, investment_amount
            )
            recommendations.extend(shortage_recommendations)
        
        # 去重和排序
        unique_recommendations = self._deduplicate_recommendations(recommendations)
        sorted_recommendations = self._sort_recommendations(unique_recommendations)
        
        # 调整投资分配
        final_recommendations = self._adjust_portfolio_allocation(
            sorted_recommendations, investment_amount, user_risk_tolerance
        )
        
        return final_recommendations
    
    def _generate_shortage_based_recommendations(self, 
                                               shortage: Dict[str, Any], 
                                               stock_analyses: List[Dict[str, Any]],
                                               risk_tolerance: str,
                                               investment_amount: float) -> List[InvestmentRecommendation]:
        """基于特定短缺分析生成推荐"""
        
        recommendations = []
        shortage_id = f"{shortage.get('shortage_type', 'unknown')}_{shortage.get('affected_commodity', 'unknown')}"
        
        # 筛选相关的股票分析
        relevant_stocks = [
            stock for stock in stock_analyses 
            if self._is_stock_relevant_to_shortage(stock, shortage)
        ]
        
        # 为每只相关股票生成推荐
        for stock in relevant_stocks:
            try:
                recommendation = self._create_recommendation(stock, shortage, risk_tolerance)
                if recommendation:
                    recommendations.append(recommendation)
            except Exception as e:
                logger.warning(f"Error creating recommendation for {stock.get('symbol', 'unknown')}: {e}")
                continue
        
        return recommendations
    
    def _is_stock_relevant_to_shortage(self, stock: Dict[str, Any], shortage: Dict[str, Any]) -> bool:
        """判断股票是否与短缺相关"""
        
        # 检查行业相关性
        shortage_type = shortage.get('shortage_type', '')
        affected_commodity = shortage.get('affected_commodity', '')
        stock_industry = stock.get('industry', '').lower()
        
        # 基于短缺类型和商品的行业匹配
        relevance_rules = {
            'raw_material': {
                'rare_earths': ['semiconductors', 'mining', 'materials'],
                'lithium': ['automotive', 'batteries', 'mining'],
                'copper': ['mining', 'materials', 'electrical'],
                'steel': ['materials', 'mining', 'construction']
            },
            'component': {
                'semiconductors': ['semiconductors', 'technology', 'electronics']
            },
            'energy': {
                'oil_gas': ['energy', 'oil', 'gas', 'renewable']
            }
        }
        
        if shortage_type in relevance_rules:
            relevant_industries = relevance_rules[shortage_type].get(affected_commodity, [])
            if any(industry in stock_industry for industry in relevant_industries):
                return True
        
        # 检查短缺影响
        shortage_impact = stock.get('shortage_impact', {})
        if any(shortage_impact.values()):
            return True
        
        return False
    
    def _create_recommendation(self, stock: Dict[str, Any], shortage: Dict[str, Any], risk_tolerance: str) -> InvestmentRecommendation:
        """创建单个投资推荐"""
        
        # 获取基本信息
        symbol = stock.get('symbol', 'Unknown')
        company_name = stock.get('company_name', 'Unknown')
        opportunity_score = stock.get('opportunity_score', 0)
        
        # 投资建议
        investment_rec = stock.get('investment_recommendation', {})
        recommendation_action = investment_rec.get('action', 'hold')
        confidence_level = investment_rec.get('confidence', 'low')
        
        # 风险评估
        risk_assessment = stock.get('risk_assessment', {})
        risk_level = risk_assessment.get('overall_risk', 'medium')
        
        # 技术指标
        technical_indicators = stock.get('technical_indicators', {})
        technical_signal = self._assess_technical_signal(technical_indicators)
        
        # 财务健康度
        financial_metrics = stock.get('financial_metrics', {})
        financial_health = self._assess_financial_health(financial_metrics)
        
        # 投资期限
        investment_horizon = self._determine_investment_horizon(shortage, technical_indicators)
        
        # 目标价格和止损
        target_price = investment_rec.get('target_price', 0)
        stop_loss = investment_rec.get('stop_loss', 0)
        
        # 推理逻辑
        reasoning = investment_rec.get('reasoning', [])
        reasoning.extend(self._generate_additional_reasoning(stock, shortage))
        
        # 初始投资分配（将在后续调整）
        portfolio_allocation = 0.0
        
        return InvestmentRecommendation(
            stock_symbol=symbol,
            company_name=company_name,
            recommendation_action=recommendation_action,
            confidence_level=confidence_level,
            opportunity_score=opportunity_score,
            risk_level=risk_level,
            target_price=target_price,
            stop_loss=stop_loss,
            reasoning=reasoning,
            shortage_impact=stock.get('shortage_impact', {}),
            financial_health=financial_health,
            technical_signal=technical_signal,
            investment_horizon=investment_horizon,
            portfolio_allocation=portfolio_allocation,
            timestamp=datetime.now().isoformat()
        )
    
    def _assess_technical_signal(self, technical_indicators: Dict[str, Any]) -> str:
        """评估技术信号"""
        if not technical_indicators:
            return 'neutral'
        
        current_price = technical_indicators.get('current_price', 0)
        sma_20 = technical_indicators.get('sma_20', 0)
        sma_50 = technical_indicators.get('sma_50', 0)
        rsi = technical_indicators.get('rsi', 50)
        
        if current_price > sma_20 > sma_50 and rsi < 70:
            return 'bullish'
        elif current_price < sma_20 < sma_50 and rsi > 30:
            return 'bearish'
        else:
            return 'neutral'
    
    def _assess_financial_health(self, financial_metrics: Dict[str, Any]) -> str:
        """评估财务健康度"""
        if not financial_metrics:
            return 'unknown'
        
        debt_to_equity = financial_metrics.get('debt_to_equity', 0)
        profit_margin = financial_metrics.get('profit_margin', 0)
        free_cash_flow = financial_metrics.get('free_cash_flow', 0)
        
        score = 0
        
        # 债务比率评估
        if debt_to_equity < 0.5:
            score += 2
        elif debt_to_equity < 1.0:
            score += 1
        
        # 利润率评估
        if profit_margin > 0.15:
            score += 2
        elif profit_margin > 0.05:
            score += 1
        
        # 现金流评估
        if free_cash_flow > 0:
            score += 1
        
        if score >= 4:
            return 'excellent'
        elif score >= 2:
            return 'good'
        elif score >= 1:
            return 'fair'
        else:
            return 'poor'
    
    def _determine_investment_horizon(self, shortage: Dict[str, Any], technical_indicators: Dict[str, Any]) -> str:
        """确定投资期限"""
        shortage_duration = shortage.get('shortage_duration', 'unknown')
        
        if shortage_duration == 'long_term':
            return 'long_term'
        elif shortage_duration == 'ongoing':
            return 'medium_term'
        elif shortage_duration == 'short_term':
            return 'short_term'
        else:
            # 基于技术指标判断
            if technical_indicators:
                current_price = technical_indicators.get('current_price', 0)
                sma_50 = technical_indicators.get('sma_50', 0)
                if current_price > sma_50:
                    return 'medium_term'
                else:
                    return 'short_term'
            return 'medium_term'
    
    def _generate_additional_reasoning(self, stock: Dict[str, Any], shortage: Dict[str, Any]) -> List[str]:
        """生成额外的推理逻辑"""
        reasoning = []
        
        # 基于短缺影响级别的推理
        impact_level = shortage.get('impact_level', 'minor')
        if impact_level == 'global':
            reasoning.append("全球性短缺影响，投资机会显著")
        elif impact_level == 'national':
            reasoning.append("国家级短缺影响，区域投资机会明确")
        
        # 基于短缺持续时间的推理
        duration = shortage.get('shortage_duration', 'unknown')
        if duration == 'long_term':
            reasoning.append("长期短缺，投资周期较长")
        elif duration == 'ongoing':
            reasoning.append("持续短缺，中期投资机会")
        
        # 基于公司规模的推理
        market_cap = stock.get('market_cap', 0)
        if market_cap < 1e9:
            reasoning.append("小市值公司，弹性较大")
        elif market_cap < 1e10:
            reasoning.append("中等市值公司，平衡风险收益")
        else:
            reasoning.append("大市值公司，相对稳定")
        
        return reasoning
    
    def _deduplicate_recommendations(self, recommendations: List[InvestmentRecommendation]) -> List[InvestmentRecommendation]:
        """去重推荐"""
        seen_symbols = set()
        unique_recommendations = []
        
        for rec in recommendations:
            if rec.stock_symbol not in seen_symbols:
                seen_symbols.add(rec.stock_symbol)
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def _sort_recommendations(self, recommendations: List[InvestmentRecommendation]) -> List[InvestmentRecommendation]:
        """排序推荐"""
        # 按机会分数、置信度和风险等级排序
        def sort_key(rec):
            # 机会分数权重最高
            score_weight = rec.opportunity_score * 0.5
            
            # 置信度权重
            confidence_weights = {'high': 0.3, 'medium': 0.2, 'low': 0.1}
            confidence_weight = confidence_weights.get(rec.confidence_level, 0.1)
            
            # 风险等级权重（低风险优先）
            risk_weights = {'low': 0.2, 'medium': 0.1, 'high': 0.0}
            risk_weight = risk_weights.get(rec.risk_level, 0.0)
            
            return score_weight + confidence_weight + risk_weight
        
        return sorted(recommendations, key=sort_key, reverse=True)
    
    def _adjust_portfolio_allocation(self, 
                                   recommendations: List[InvestmentRecommendation], 
                                   total_investment: float,
                                   risk_tolerance: str) -> List[InvestmentRecommendation]:
        """调整投资组合分配"""
        
        if not recommendations:
            return []
        
        risk_config = self.risk_tolerance_levels.get(risk_tolerance, self.risk_tolerance_levels['moderate'])
        max_allocation = risk_config['max_allocation']
        
        # 计算每只股票的分配比例
        total_score = sum(rec.opportunity_score for rec in recommendations)
        
        for i, rec in enumerate(recommendations):
            if total_score > 0:
                # 基于机会分数的分配
                score_allocation = (rec.opportunity_score / total_score) * 0.8  # 80%基于分数
                
                # 基于排名的分配
                rank_allocation = (1 / (i + 1)) * 0.2  # 20%基于排名
                
                # 综合分配比例
                allocation = min(score_allocation + rank_allocation, max_allocation)
                rec.portfolio_allocation = allocation
        
        # 重新标准化分配比例
        total_allocation = sum(rec.portfolio_allocation for rec in recommendations)
        if total_allocation > 0:
            for rec in recommendations:
                rec.portfolio_allocation = rec.portfolio_allocation / total_allocation
        
        return recommendations
    
    def generate_summary_report(self, recommendations: List[InvestmentRecommendation]) -> Dict[str, Any]:
        """生成汇总报告"""
        if not recommendations:
            return {}
        
        # 统计推荐分布
        action_counts = {}
        risk_counts = {}
        horizon_counts = {}
        
        for rec in recommendations:
            action_counts[rec.recommendation_action] = action_counts.get(rec.recommendation_action, 0) + 1
            risk_counts[rec.risk_level] = risk_counts.get(rec.risk_level, 0) + 1
            horizon_counts[rec.investment_horizon] = horizon_counts.get(rec.investment_horizon, 0) + 1
        
        # 计算平均指标
        avg_opportunity_score = sum(rec.opportunity_score for rec in recommendations) / len(recommendations)
        avg_allocation = sum(rec.portfolio_allocation for rec in recommendations) / len(recommendations)
        
        # 识别顶级推荐
        top_recommendations = [
            {
                'symbol': rec.stock_symbol,
                'company_name': rec.company_name,
                'opportunity_score': rec.opportunity_score,
                'recommendation': rec.recommendation_action,
                'allocation': rec.portfolio_allocation
            }
            for rec in recommendations[:5]
        ]
        
        return {
            'total_recommendations': len(recommendations),
            'action_distribution': action_counts,
            'risk_distribution': risk_counts,
            'horizon_distribution': horizon_counts,
            'average_opportunity_score': avg_opportunity_score,
            'average_allocation': avg_allocation,
            'top_recommendations': top_recommendations,
            'generated_at': datetime.now().isoformat()
        }
    
    def save_recommendations(self, recommendations: List[InvestmentRecommendation], filename: str = None):
        """保存推荐结果到文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"investment_recommendations_{timestamp}.json"
        
        try:
            # 转换为字典格式
            rec_dicts = [asdict(rec) for rec in recommendations]
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(rec_dicts, f, ensure_ascii=False, indent=2, default=str)
            logger.info(f"Recommendations saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving recommendations: {e}")
    
    def export_to_excel(self, recommendations: List[InvestmentRecommendation], filename: str = None):
        """导出推荐到Excel文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"investment_recommendations_{timestamp}.xlsx"
        
        try:
            # 转换为DataFrame
            data = []
            for rec in recommendations:
                data.append({
                    '股票代码': rec.stock_symbol,
                    '公司名称': rec.company_name,
                    '投资建议': rec.recommendation_action,
                    '置信度': rec.confidence_level,
                    '机会分数': rec.opportunity_score,
                    '风险等级': rec.risk_level,
                    '目标价格': rec.target_price,
                    '止损价格': rec.stop_loss,
                    '财务健康度': rec.financial_health,
                    '技术信号': rec.technical_signal,
                    '投资期限': rec.investment_horizon,
                    '投资比例': f"{rec.portfolio_allocation:.2%}",
                    '推理逻辑': '; '.join(rec.reasoning)
                })
            
            df = pd.DataFrame(data)
            
            # 创建Excel写入器
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='投资推荐', index=False)
                
                # 添加汇总报告
                summary = self.generate_summary_report(recommendations)
                summary_df = pd.DataFrame([summary])
                summary_df.to_excel(writer, sheet_name='汇总报告', index=False)
            
            logger.info(f"Recommendations exported to Excel: {filename}")
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")

if __name__ == "__main__":
    # 测试推荐引擎
    engine = RecommendationEngine()
    
    # 模拟数据
    mock_shortage = {
        'shortage_type': 'raw_material',
        'affected_commodity': 'rare_earths',
        'impact_level': 'global',
        'shortage_duration': 'long_term'
    }
    
    mock_stock_analysis = [
        {
            'symbol': 'MP',
            'company_name': 'MP Materials Corp',
            'opportunity_score': 18.5,
            'investment_recommendation': {
                'action': 'strong_buy',
                'confidence': 'high',
                'reasoning': ['高机会分数', '稀土短缺受益'],
                'target_price': 45.0,
                'stop_loss': 35.0
            },
            'risk_assessment': {'overall_risk': 'medium'},
            'technical_indicators': {'current_price': 40.0, 'sma_20': 38.0, 'sma_50': 35.0, 'rsi': 65},
            'financial_metrics': {'debt_to_equity': 0.3, 'profit_margin': 0.25, 'free_cash_flow': 1000000},
            'shortage_impact': {'direct_benefit': True, 'local_advantage': True},
            'industry': 'mining'
        }
    ]
    
    # 生成推荐
    recommendations = engine.generate_recommendations(
        [mock_shortage], mock_stock_analysis, 'moderate', 100000
    )
    
    print(f"生成了 {len(recommendations)} 条投资推荐:")
    for rec in recommendations:
        print(f"\n{rec.company_name} ({rec.stock_symbol})")
        print(f"  建议: {rec.recommendation_action}")
        print(f"  机会分数: {rec.opportunity_score:.1f}")
        print(f"  投资比例: {rec.portfolio_allocation:.2%}")
    
    # 生成汇总报告
    summary = engine.generate_summary_report(recommendations)
    print(f"\n汇总报告: {summary}")
    
    # 保存结果
    engine.save_recommendations(recommendations)
    engine.export_to_excel(recommendations)
