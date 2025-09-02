# 量化交易系统 - 供应短缺分析

这是一个基于新闻分析的量化交易系统，能够识别和分析全球供应短缺事件，并为投资者提供股票推荐。

## 系统功能

### 1. 新闻获取与分析
- 实时获取全球新闻
- 识别供应短缺相关新闻
- 分析短缺的影响范围和程度

### 2. 短缺影响评估
- 全球性短缺
- 国家级短缺  
- 区域级短缺
- 公司级短缺
- 微小级别短缺

### 3. 投资机会分析
- 分析短缺对上市公司的影响
- 识别受益公司
- 评估投资机会

### 4. 股票推荐
- 基于短缺分析的股票推荐
- 风险评估
- 投资时机建议

## 安装与运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行系统
python main.py

# 启动Web界面
python web_app.py
```

## 配置

在运行前，请配置以下环境变量：
- `OPENAI_API_KEY`: OpenAI API密钥
- `ALPHA_VANTAGE_API_KEY`: Alpha Vantage API密钥
- `TWITTER_API_KEY`: Twitter API密钥

## 系统架构

- `news_collector.py`: 新闻收集模块
- `shortage_analyzer.py`: 短缺分析模块
- `stock_analyzer.py`: 股票分析模块
- `recommendation_engine.py`: 推荐引擎
- `main.py`: 主程序
- `web_app.py`: Web界面
