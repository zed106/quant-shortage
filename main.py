#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统主程序
基于新闻分析的供应短缺投资机会识别系统
"""

import os
import sys
import logging
import json
import argparse
from datetime import datetime, timedelta
from typing import List, Dict, Any
import schedule
import time

# 导入自定义模块
from news_collector import NewsCollector
from shortage_analyzer import ShortageAnalyzer
from stock_analyzer import StockAnalyzer
from recommendation_engine import RecommendationEngine, InvestmentRecommendation

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('quant_system.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class QuantTradingSystem:
    """量化交易系统主类"""
    
    def __init__(self, config_file: str = None):
        self.config = self._load_config(config_file)
        self.news_collector = NewsCollector()
        self.shortage_analyzer = ShortageAnalyzer(
            openai_api_key=os.getenv('OPENAI_API_KEY')
        )
        self.stock_analyzer = StockAnalyzer(
            alpha_vantage_api_key=os.getenv('ALPHA_VANTAGE_API_KEY')
        )
        self.recommendation_engine = RecommendationEngine()
        
        # 系统状态
        self.last_run_time = None
        self.total_news_processed = 0
        self.total_shortages_identified = 0
        self.total_recommendations_generated = 0
        
        logger.info("量化交易系统初始化完成")
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            'news_collection': {
                'enabled': True,
                'interval_hours': 6,
                'max_articles_per_source': 10,
                'min_relevance_score': 3.0
            },
            'shortage_analysis': {
                'enabled': True,
                'use_ai_enhancement': True,
                'min_confidence_score': 5.0
            },
            'stock_analysis': {
                'enabled': True,
                'max_stocks_per_shortage': 20,
                'min_market_cap': 100000000  # 1亿美元
            },
            'recommendation': {
                'enabled': True,
                'default_risk_tolerance': 'moderate',
                'default_investment_amount': 100000,
                'max_recommendations': 50
            },
            'output': {
                'save_json': True,
                'save_excel': True,
                'output_directory': 'output'
            }
        }
        
        if config_file and os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # 合并用户配置和默认配置
                    for key, value in user_config.items():
                        if key in default_config:
                            if isinstance(value, dict):
                                default_config[key].update(value)
                            else:
                                default_config[key] = value
                logger.info(f"已加载配置文件: {config_file}")
            except Exception as e:
                logger.warning(f"配置文件加载失败: {e}，使用默认配置")
        
        return default_config
    
    def run_full_analysis(self, 
                         force_refresh: bool = False,
                         risk_tolerance: str = None,
                         investment_amount: float = None) -> Dict[str, Any]:
        """运行完整的分析流程"""
        
        start_time = datetime.now()
        logger.info("开始运行完整分析流程")
        
        try:
            # 1. 收集新闻
            logger.info("步骤1: 收集新闻")
            news_articles = self._collect_news(force_refresh)
            if not news_articles:
                logger.warning("未收集到相关新闻，分析终止")
                return {'error': 'No news collected'}
            
            self.total_news_processed += len(news_articles)
            logger.info(f"收集到 {len(news_articles)} 条相关新闻")
            
            # 2. 分析短缺
            logger.info("步骤2: 分析短缺影响")
            shortage_analyses = self._analyze_shortages(news_articles)
            if not shortage_analyses:
                logger.warning("未识别到短缺情况，分析终止")
                return {'error': 'No shortages identified'}
            
            self.total_shortages_identified += len(shortage_analyses)
            logger.info(f"识别到 {len(shortage_analyses)} 个短缺情况")
            
            # 3. 分析股票
            logger.info("步骤3: 分析相关股票")
            stock_analyses = self._analyze_stocks(shortage_analyses)
            if not stock_analyses:
                logger.warning("未找到相关股票，分析终止")
                return {'error': 'No relevant stocks found'}
            
            logger.info(f"分析了 {len(stock_analyses)} 只相关股票")
            
            # 4. 生成投资推荐
            logger.info("步骤4: 生成投资推荐")
            risk_tolerance = risk_tolerance or self.config['recommendation']['default_risk_tolerance']
            investment_amount = investment_amount or self.config['recommendation']['default_investment_amount']
            
            recommendations = self._generate_recommendations(
                shortage_analyses, stock_analyses, risk_tolerance, investment_amount
            )
            
            if not recommendations:
                logger.warning("未生成投资推荐")
                return {'error': 'No recommendations generated'}
            
            self.total_recommendations_generated += len(recommendations)
            logger.info(f"生成了 {len(recommendations)} 条投资推荐")
            
            # 5. 保存结果
            logger.info("步骤5: 保存分析结果")
            output_files = self._save_results(news_articles, shortage_analyses, stock_analyses, recommendations)
            
            # 6. 生成汇总报告
            summary = self._generate_summary_report(
                news_articles, shortage_analyses, stock_analyses, recommendations
            )
            
            # 更新系统状态
            self.last_run_time = datetime.now()
            
            # 计算运行时间
            run_duration = (self.last_run_time - start_time).total_seconds()
            
            result = {
                'success': True,
                'run_duration_seconds': run_duration,
                'summary': summary,
                'output_files': output_files,
                'timestamp': self.last_run_time.isoformat()
            }
            
            logger.info(f"分析流程完成，耗时 {run_duration:.2f} 秒")
            return result
            
        except Exception as e:
            logger.error(f"分析流程执行失败: {e}")
            return {'error': str(e)}
    
    def _collect_news(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """收集新闻"""
        try:
            if force_refresh or self.config['news_collection']['enabled']:
                articles = self.news_collector.collect_all_news(
                    limit_per_source=self.config['news_collection']['max_articles_per_source']
                )
                
                # 过滤低相关性新闻
                min_score = self.config['news_collection']['min_relevance_score']
                filtered_articles = [
                    article for article in articles 
                    if article.get('relevance_score', 0) >= min_score
                ]
                
                return filtered_articles
            else:
                # 尝试从文件加载最近的新闻
                return self._load_latest_news()
                
        except Exception as e:
            logger.error(f"新闻收集失败: {e}")
            return []
    
    def _load_latest_news(self) -> List[Dict[str, Any]]:
        """加载最新的新闻数据"""
        try:
            # 查找最新的新闻文件
            import glob
            news_files = glob.glob("collected_news_*.json")
            if news_files:
                latest_file = max(news_files)
                return self.news_collector.load_news_from_file(latest_file)
        except Exception as e:
            logger.warning(f"加载最新新闻失败: {e}")
        
        return []
    
    def _analyze_shortages(self, news_articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """分析短缺情况"""
        try:
            if self.config['shortage_analysis']['enabled']:
                analyses = self.shortage_analyzer.analyze_shortage_impact(news_articles)
                
                # 过滤低置信度分析
                min_confidence = self.config['shortage_analysis']['min_confidence_score']
                filtered_analyses = [
                    analysis for analysis in analyses
                    if analysis.get('confidence_score', 0) >= min_confidence
                ]
                
                return filtered_analyses
            else:
                return []
                
        except Exception as e:
            logger.error(f"短缺分析失败: {e}")
            return []
    
    def _analyze_stocks(self, shortage_analyses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """分析相关股票"""
        try:
            if not self.config['stock_analysis']['enabled']:
                return []
            
            all_stock_analyses = []
            max_stocks = self.config['stock_analysis']['max_stocks_per_shortage']
            
            for shortage in shortage_analyses:
                stocks = self.stock_analyzer.identify_opportunity_stocks(shortage)
                # 限制每类短缺的股票数量
                stocks = stocks[:max_stocks]
                all_stock_analyses.extend(stocks)
            
            return all_stock_analyses
            
        except Exception as e:
            logger.error(f"股票分析失败: {e}")
            return []
    
    def _generate_recommendations(self, 
                                shortage_analyses: List[Dict[str, Any]], 
                                stock_analyses: List[Dict[str, Any]],
                                risk_tolerance: str,
                                investment_amount: float) -> List[InvestmentRecommendation]:
        """生成投资推荐"""
        try:
            if not self.config['recommendation']['enabled']:
                return []
            
            recommendations = self.recommendation_engine.generate_recommendations(
                shortage_analyses, stock_analyses, risk_tolerance, investment_amount
            )
            
            # 限制推荐数量
            max_recs = self.config['recommendation']['max_recommendations']
            if len(recommendations) > max_recs:
                recommendations = recommendations[:max_recs]
            
            return recommendations
            
        except Exception as e:
            logger.error(f"推荐生成失败: {e}")
            return []
    
    def _save_results(self, 
                     news_articles: List[Dict[str, Any]], 
                     shortage_analyses: List[Dict[str, Any]],
                     stock_analyses: List[Dict[str, Any]], 
                     recommendations: List[InvestmentRecommendation]) -> Dict[str, str]:
        """保存分析结果"""
        output_files = {}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 创建输出目录
        output_dir = self.config['output']['output_directory']
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            # 保存新闻数据
            if self.config['output']['save_json']:
                news_file = os.path.join(output_dir, f"news_{timestamp}.json")
                self.news_collector.save_news_to_file(news_articles, news_file)
                output_files['news'] = news_file
            
            # 保存短缺分析
            if self.config['output']['save_json']:
                shortage_file = os.path.join(output_dir, f"shortage_analysis_{timestamp}.json")
                self.shortage_analyzer.save_analysis_results(shortage_analyses, shortage_file)
                output_files['shortage_analysis'] = shortage_file
            
            # 保存股票分析
            if self.config['output']['save_json']:
                stock_file = os.path.join(output_dir, f"stock_analysis_{timestamp}.json")
                self.stock_analyzer.save_analysis_results(stock_analyses, stock_file)
                output_files['stock_analysis'] = stock_file
            
            # 保存投资推荐
            if self.config['output']['save_json']:
                rec_file = os.path.join(output_dir, f"recommendations_{timestamp}.json")
                self.recommendation_engine.save_recommendations(recommendations, rec_file)
                output_files['recommendations'] = rec_file
            
            # 导出Excel
            if self.config['output']['save_excel']:
                excel_file = os.path.join(output_dir, f"investment_report_{timestamp}.xlsx")
                self.recommendation_engine.export_to_excel(recommendations, excel_file)
                output_files['excel_report'] = excel_file
            
            logger.info(f"结果已保存到目录: {output_dir}")
            
        except Exception as e:
            logger.error(f"结果保存失败: {e}")
        
        return output_files
    
    def _generate_summary_report(self, 
                               news_articles: List[Dict[str, Any]], 
                               shortage_analyses: List[Dict[str, Any]],
                               stock_analyses: List[Dict[str, Any]], 
                               recommendations: List[InvestmentRecommendation]) -> Dict[str, Any]:
        """生成汇总报告"""
        try:
            # 新闻汇总
            news_summary = {
                'total_articles': len(news_articles),
                'sources': list(set(article.get('source', '') for article in news_articles)),
                'date_range': {
                    'earliest': min(article.get('published_date', '') for article in news_articles if article.get('published_date')),
                    'latest': max(article.get('published_date', '') for article in news_articles if article.get('published_date'))
                }
            }
            
            # 短缺分析汇总
            shortage_summary = self.shortage_analyzer.generate_summary_report(shortage_analyses)
            
            # 股票分析汇总
            stock_summary = {
                'total_stocks': len(stock_analyses),
                'industries': list(set(stock.get('industry', '') for stock in stock_analyses if stock.get('industry'))),
                'average_opportunity_score': sum(stock.get('opportunity_score', 0) for stock in stock_analyses) / len(stock_analyses) if stock_analyses else 0
            }
            
            # 投资推荐汇总
            recommendation_summary = self.recommendation_engine.generate_summary_report(recommendations)
            
            # 系统状态汇总
            system_summary = {
                'total_news_processed': self.total_news_processed,
                'total_shortages_identified': self.total_shortages_identified,
                'total_recommendations_generated': self.total_recommendations_generated,
                'last_run_time': self.last_run_time.isoformat() if self.last_run_time else None
            }
            
            return {
                'news_summary': news_summary,
                'shortage_summary': shortage_summary,
                'stock_summary': stock_summary,
                'recommendation_summary': recommendation_summary,
                'system_summary': system_summary,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"汇总报告生成失败: {e}")
            return {'error': str(e)}
    
    def schedule_analysis(self, interval_hours: int = 6):
        """设置定时分析"""
        try:
            schedule.every(interval_hours).hours.do(self.run_full_analysis)
            logger.info(f"已设置定时分析，每 {interval_hours} 小时运行一次")
            
            while True:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
                
        except KeyboardInterrupt:
            logger.info("定时分析已停止")
        except Exception as e:
            logger.error(f"定时分析执行失败: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            'last_run_time': self.last_run_time.isoformat() if self.last_run_time else None,
            'total_news_processed': self.total_news_processed,
            'total_shortages_identified': self.total_shortages_identified,
            'total_recommendations_generated': self.total_recommendations_generated,
            'config': self.config,
            'status': 'running' if self.last_run_time else 'idle'
        }

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='量化交易系统 - 供应短缺分析')
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--run', '-r', action='store_true', help='立即运行一次分析')
    parser.add_argument('--schedule', '-s', action='store_true', help='启动定时分析')
    parser.add_argument('--interval', '-i', type=int, default=6, help='定时分析间隔（小时）')
    parser.add_argument('--risk', choices=['conservative', 'moderate', 'aggressive'], 
                       default='moderate', help='风险承受能力')
    parser.add_argument('--amount', '-a', type=float, default=100000, help='投资金额')
    parser.add_argument('--force', '-f', action='store_true', help='强制刷新新闻数据')
    parser.add_argument('--status', action='store_true', help='显示系统状态')
    
    args = parser.parse_args()
    
    try:
        # 初始化系统
        system = QuantTradingSystem(args.config)
        
        if args.status:
            # 显示系统状态
            status = system.get_system_status()
            print(json.dumps(status, indent=2, ensure_ascii=False))
            return
        
        if args.run:
            # 运行一次分析
            logger.info("开始运行分析...")
            result = system.run_full_analysis(
                force_refresh=args.force,
                risk_tolerance=args.risk,
                investment_amount=args.amount
            )
            
            if result.get('success'):
                print("分析完成！")
                print(f"运行时间: {result['run_duration_seconds']:.2f} 秒")
                print(f"输出文件: {result['output_files']}")
            else:
                print(f"分析失败: {result.get('error', 'Unknown error')}")
                return 1
        
        if args.schedule:
            # 启动定时分析
            logger.info("启动定时分析...")
            system.schedule_analysis(args.interval)
        
        if not args.run and not args.schedule and not args.status:
            # 默认运行一次分析
            logger.info("开始运行分析...")
            result = system.run_full_analysis(
                force_refresh=args.force,
                risk_tolerance=args.risk,
                investment_amount=args.amount
            )
            
            if result.get('success'):
                print("分析完成！")
                print(f"运行时间: {result['run_duration_seconds']:.2f} 秒")
                print(f"输出文件: {result['output_files']}")
            else:
                print(f"分析失败: {result.get('error', 'Unknown error')}")
                return 1
        
        return 0
        
    except Exception as e:
        logger.error(f"系统运行失败: {e}")
        print(f"系统运行失败: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
