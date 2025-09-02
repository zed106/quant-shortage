# 量化交易系统 - 快速开始指南

## 🚀 快速开始

### 1. 环境准备

确保您的系统已安装：
- Python 3.8+
- pip 包管理器

### 2. 安装依赖

```bash
# 安装所有必需的Python包
pip install -r requirements.txt
```

### 3. 配置API密钥

复制环境变量配置文件：
```bash
cp env_example.txt .env
```

编辑 `.env` 文件，填入您的API密钥：
```bash
# OpenAI API密钥 (用于AI增强分析)
OPENAI_API_KEY=your_actual_openai_api_key

# Alpha Vantage API密钥 (用于股票数据)
ALPHA_VANTAGE_API_KEY=your_actual_alpha_vantage_api_key
```

### 4. 运行系统

#### 方式1: 使用启动脚本 (推荐)
```bash
./start.sh
```

#### 方式2: 命令行运行
```bash
# 运行一次分析
python main.py --run

# 启动定时分析 (每6小时)
python main.py --schedule

# 启动Web界面
python web_app.py
```

#### 方式3: 直接运行主程序
```bash
python main.py
```

## 📊 系统功能

### 核心功能
1. **新闻收集**: 自动收集全球新闻，识别供应短缺相关信息
2. **短缺分析**: 分析短缺的影响程度和范围
3. **股票分析**: 识别受益于短缺的上市公司
4. **投资推荐**: 生成基于短缺分析的投资建议

### 影响级别分类
- **全球性**: 影响全球市场
- **国家级**: 影响特定国家
- **区域级**: 影响特定地区
- **公司级**: 影响特定公司
- **微小级别**: 影响较小

### 短缺类型
- 原材料短缺 (稀土、锂、铜等)
- 零部件短缺 (芯片、半导体等)
- 能源短缺 (石油、天然气等)
- 物流短缺 (运输、仓储等)

## 🎯 使用示例

### 示例1: 稀土短缺分析
```bash
# 运行分析，保守型风险承受能力
python main.py --run --risk conservative --amount 50000
```

### 示例2: 芯片短缺分析
```bash
# 运行分析，激进型风险承受能力，强制刷新新闻
python main.py --run --risk aggressive --amount 200000 --force
```

### 示例3: 启动Web界面
```bash
python web_app.py
# 然后在浏览器中访问 http://localhost:8000
```

## 📁 输出文件

系统运行后会在 `output/` 目录生成以下文件：
- `news_YYYYMMDD_HHMMSS.json`: 收集的新闻数据
- `shortage_analysis_YYYYMMDD_HHMMSS.json`: 短缺分析结果
- `stock_analysis_YYYYMMDD_HHMMSS.json`: 股票分析结果
- `recommendations_YYYYMMDD_HHMMSS.json`: 投资推荐
- `investment_report_YYYYMMDD_HHMMSS.xlsx`: Excel格式的投资报告

## ⚙️ 配置选项

### 新闻收集配置
```json
{
  "news_collection": {
    "enabled": true,
    "interval_hours": 6,
    "max_articles_per_source": 10,
    "min_relevance_score": 3.0
  }
}
```

### 短缺分析配置
```json
{
  "shortage_analysis": {
    "enabled": true,
    "use_ai_enhancement": true,
    "min_confidence_score": 5.0
  }
}
```

### 股票分析配置
```json
{
  "stock_analysis": {
    "enabled": true,
    "max_stocks_per_shortage": 20,
    "min_market_cap": 100000000
  }
}
```

## 🔧 故障排除

### 常见问题

1. **依赖包安装失败**
   ```bash
   # 升级pip
   pip install --upgrade pip
   
   # 使用国内镜像源
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
   ```

2. **API密钥错误**
   - 检查 `.env` 文件中的API密钥是否正确
   - 确认API密钥是否有效且有足够配额

3. **网络连接问题**
   - 检查网络连接
   - 如果在中国大陆，可能需要配置代理

4. **权限问题**
   ```bash
   # 给启动脚本添加执行权限
   chmod +x start.sh
   ```

### 日志文件
系统运行日志保存在 `quant_system.log` 文件中，可以查看详细的运行信息。

## 📚 高级用法

### 自定义配置
创建自定义配置文件 `my_config.json`：
```json
{
  "news_collection": {
    "max_articles_per_source": 20,
    "min_relevance_score": 5.0
  },
  "recommendation": {
    "default_risk_tolerance": "aggressive",
    "max_recommendations": 100
  }
}
```

使用自定义配置运行：
```bash
python main.py --config my_config.json --run
```

### 定时分析
```bash
# 每4小时运行一次分析
python main.py --schedule --interval 4
```

### 批量分析
```bash
# 分析多个风险承受能力级别
for risk in conservative moderate aggressive; do
    python main.py --run --risk $risk --amount 100000
done
```

## 🧪 测试系统

运行系统测试：
```bash
python test_system.py
```

## 📞 技术支持

如果遇到问题，请：
1. 查看日志文件 `quant_system.log`
2. 运行测试脚本 `python test_system.py`
3. 检查配置文件和环境变量
4. 查看README.md获取更多信息

## 🎉 开始使用

现在您已经了解了系统的基本使用方法，可以开始您的量化交易之旅了！

记住：
- 首次运行建议使用 `--force` 参数强制刷新新闻数据
- 根据您的风险承受能力选择合适的风险级别
- 定期查看输出文件了解分析结果
- 使用Web界面可以更方便地操作和查看结果

祝您投资顺利！ 🚀📈
