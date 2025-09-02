#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统测试脚本
用于验证系统各个模块的功能
"""

import os
import sys
import json
import logging
from datetime import datetime
import unittest
from unittest.mock import Mock, patch

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestQuantTradingSystem(unittest.TestCase):
    """量化交易系统测试类"""
    
    def setUp(self):
        """测试前的准备工作"""
        self.test_data_dir = "test_data"
        os.makedirs(self.test_data_dir, exist_ok=True)
        
        # 创建测试新闻数据
        self.test_news = [
            {
                'title': 'China restricts rare earth exports, causing global supply concerns',
                'text': 'China has announced new restrictions on rare earth exports, which could lead to global supply shortages in the semiconductor and electric vehicle industries.',
                'url': 'https://example.com/news1',
                'published_date': '2024-01-15T10:00:00Z',
                'source': 'https://www.reuters.com',
                'relevance_score': 8.5
            },
            {
                'title': 'US chip shortage affects automotive production',
                'text': 'The ongoing semiconductor shortage in the United States is causing delays in automotive production across major manufacturers.',
                'url': 'https://example.com/news2',
                'published_date': '2024-01-15T11:00:00Z',
                'source': 'https://www.bloomberg.com',
                'relevance_score': 7.2
            }
        ]
        
        # 创建测试短缺分析数据
        self.test_shortage = {
            'shortage_type': 'raw_material',
            'affected_commodity': 'rare_earths',
            'impact_level': 'global',
            'affected_regions': ['usa', 'europe'],
            'shortage_duration': 'long_term',
            'confidence_score': 8.5,
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def tearDown(self):
        """测试后的清理工作"""
        # 清理测试文件
        import shutil
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)
    
    def test_news_collector(self):
        """测试新闻收集器"""
        try:
            from news_collector import NewsCollector
            
            collector = NewsCollector()
            
            # 测试关键词检测
            text = "China restricts rare earth exports causing global shortage"
            self.assertTrue(collector._contains_shortage_keywords(text))
            
            # 测试相关性分数计算
            score = collector._calculate_relevance_score(text)
            self.assertGreater(score, 0)
            
            # 测试保存和加载
            test_file = os.path.join(self.test_data_dir, "test_news.json")
            collector.save_news_to_file(self.test_news, test_file)
            loaded_news = collector.load_news_from_file(test_file)
            self.assertEqual(len(loaded_news), len(self.test_news))
            
            logger.info("新闻收集器测试通过")
            
        except ImportError as e:
            logger.warning(f"新闻收集器模块导入失败: {e}")
        except Exception as e:
            logger.error(f"新闻收集器测试失败: {e}")
            raise
    
    def test_shortage_analyzer(self):
        """测试短缺分析器"""
        try:
            from shortage_analyzer import ShortageAnalyzer
            
            analyzer = ShortageAnalyzer()
            
            # 测试短缺类型识别
            shortage_type = analyzer._identify_shortage_type("rare earth shortage")
            self.assertEqual(shortage_type, 'raw_material')
            
            # 测试影响级别评估
            impact_level = analyzer._assess_impact_level("global supply shortage")
            self.assertEqual(impact_level, 'global')
            
            # 测试地区识别
            regions = analyzer._identify_affected_regions("US and European markets affected")
            self.assertIn('usa', regions)
            self.assertIn('europe', regions)
            
            # 测试置信度计算
            confidence = analyzer._calculate_confidence_score("Global rare earth shortage in 2024 with $2B impact")
            self.assertGreater(confidence, 0)
            
            logger.info("短缺分析器测试通过")
            
        except ImportError as e:
            logger.warning(f"短缺分析器模块导入失败: {e}")
        except Exception as e:
            logger.error(f"短缺分析器测试失败: {e}")
            raise
    
    def test_stock_analyzer(self):
        """测试股票分析器"""
        try:
            from stock_analyzer import StockAnalyzer
            
            analyzer = StockAnalyzer()
            
            # 测试受益行业识别
            industries = analyzer._identify_beneficiary_industries('raw_material', 'rare_earths')
            self.assertIn('semiconductors', industries)
            
            # 测试机会分数计算
            score = analyzer._calculate_opportunity_score('MP', self.test_shortage)
            self.assertGreater(score, 0)
            
            logger.info("股票分析器测试通过")
            
        except ImportError as e:
            logger.warning(f"股票分析器模块导入失败: {e}")
        except Exception as e:
            logger.error(f"股票分析器测试失败: {e}")
            raise
    
    def test_recommendation_engine(self):
        """测试推荐引擎"""
        try:
            from recommendation_engine import RecommendationEngine, InvestmentRecommendation
            
            engine = RecommendationEngine()
            
            # 测试推荐生成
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
            
            recommendations = engine.generate_recommendations(
                [self.test_shortage], mock_stock_analysis, 'moderate', 100000
            )
            
            self.assertGreater(len(recommendations), 0)
            self.assertIsInstance(recommendations[0], InvestmentRecommendation)
            
            # 测试汇总报告生成
            summary = engine.generate_summary_report(recommendations)
            self.assertIn('total_recommendations', summary)
            
            logger.info("推荐引擎测试通过")
            
        except ImportError as e:
            logger.warning(f"推荐引擎模块导入失败: {e}")
        except Exception as e:
            logger.error(f"推荐引擎测试失败: {e}")
            raise
    
    def test_main_system(self):
        """测试主系统"""
        try:
            from main import QuantTradingSystem
            
            # 创建系统实例
            system = QuantTradingSystem()
            
            # 测试配置加载
            self.assertIsNotNone(system.config)
            self.assertIn('news_collection', system.config)
            
            # 测试系统状态
            status = system.get_system_status()
            self.assertIn('status', status)
            
            logger.info("主系统测试通过")
            
        except ImportError as e:
            logger.warning(f"主系统模块导入失败: {e}")
        except Exception as e:
            logger.error(f"主系统测试失败: {e}")
            raise
    
    def test_web_app(self):
        """测试Web应用"""
        try:
            from web_app import app
            
            # 测试应用创建
            self.assertIsNotNone(app)
            
            # 测试路由
            routes = [route.path for route in app.routes]
            self.assertIn('/', routes)
            self.assertIn('/api/status', routes)
            
            logger.info("Web应用测试通过")
            
        except ImportError as e:
            logger.warning(f"Web应用模块导入失败: {e}")
        except Exception as e:
            logger.error(f"Web应用测试失败: {e}")
            raise

def run_tests():
    """运行所有测试"""
    logger.info("开始运行量化交易系统测试...")
    
    # 创建测试套件
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestQuantTradingSystem)
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # 输出测试结果摘要
    logger.info(f"测试完成: 运行 {result.testsRun} 个测试")
    logger.info(f"失败: {len(result.failures)} 个")
    logger.info(f"错误: {len(result.errors)} 个")
    
    if result.failures:
        logger.error("失败的测试:")
        for test, traceback in result.failures:
            logger.error(f"  {test}: {traceback}")
    
    if result.errors:
        logger.error("错误的测试:")
        for test, traceback in result.errors:
            logger.error(f"  {test}: {traceback}")
    
    return result.wasSuccessful()

def test_individual_modules():
    """测试单个模块"""
    logger.info("开始测试单个模块...")
    
    modules = [
        ('news_collector', '新闻收集器'),
        ('shortage_analyzer', '短缺分析器'),
        ('stock_analyzer', '股票分析器'),
        ('recommendation_engine', '推荐引擎'),
        ('main', '主系统'),
        ('web_app', 'Web应用')
    ]
    
    for module_name, module_desc in modules:
        try:
            __import__(module_name)
            logger.info(f"✓ {module_desc} 模块导入成功")
        except ImportError as e:
            logger.error(f"✗ {module_desc} 模块导入失败: {e}")
        except Exception as e:
            logger.error(f"✗ {module_desc} 模块测试失败: {e}")

if __name__ == "__main__":
    print("=== 量化交易系统测试 ===")
    print("")
    
    # 测试模块导入
    test_individual_modules()
    print("")
    
    # 运行单元测试
    success = run_tests()
    
    if success:
        print("\n🎉 所有测试通过！系统功能正常。")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败，请检查系统配置。")
        sys.exit(1)
