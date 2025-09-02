#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统Web界面
提供可视化的系统操作界面
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, Any, List
import asyncio
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from pydantic import BaseModel

# 导入量化交易系统
from main import QuantTradingSystem

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="量化交易系统",
    description="基于新闻分析的供应短缺投资机会识别系统",
    version="1.0.0"
)

# 创建模板目录
templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(exist_ok=True)

# 创建静态文件目录
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)

# 挂载静态文件
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# 创建Jinja2模板
templates = Jinja2Templates(directory=str(templates_dir))

# 全局系统实例
quant_system = None

# 数据模型
class AnalysisRequest(BaseModel):
    risk_tolerance: str = "moderate"
    investment_amount: float = 100000
    force_refresh: bool = False

class ConfigUpdate(BaseModel):
    config_section: str
    config_key: str
    config_value: Any

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    global quant_system
    try:
        quant_system = QuantTradingSystem()
        logger.info("量化交易系统Web界面启动成功")
    except Exception as e:
        logger.error(f"量化交易系统初始化失败: {e}")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """主页"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/status")
async def get_status():
    """获取系统状态"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        status = quant_system.get_system_status()
        return JSONResponse(content=status)
    except Exception as e:
        logger.error(f"获取系统状态失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze")
async def run_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """运行分析"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        # 在后台运行分析
        background_tasks.add_task(
            quant_system.run_full_analysis,
            force_refresh=request.force_refresh,
            risk_tolerance=request.risk_tolerance,
            investment_amount=request.investment_amount
        )
        
        return JSONResponse(content={
            "message": "分析已启动",
            "status": "running",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"启动分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/results")
async def get_latest_results():
    """获取最新分析结果"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        # 查找最新的结果文件
        output_dir = quant_system.config['output']['output_directory']
        if not os.path.exists(output_dir):
            return JSONResponse(content={"message": "暂无分析结果"})
        
        # 查找最新的推荐文件
        import glob
        rec_files = glob.glob(os.path.join(output_dir, "recommendations_*.json"))
        if not rec_files:
            return JSONResponse(content={"message": "暂无分析结果"})
        
        latest_rec_file = max(rec_files)
        
        with open(latest_rec_file, 'r', encoding='utf-8') as f:
            recommendations = json.load(f)
        
        # 查找对应的Excel报告
        excel_files = glob.glob(os.path.join(output_dir, "investment_report_*.xlsx"))
        latest_excel = max(excel_files) if excel_files else None
        
        return JSONResponse(content={
            "recommendations": recommendations,
            "excel_report": latest_excel,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"获取结果失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    """获取系统配置"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    return JSONResponse(content=quant_system.config)

@app.post("/api/config")
async def update_config(config_update: ConfigUpdate):
    """更新系统配置"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        section = config_update.config_section
        key = config_update.config_key
        value = config_update.config_value
        
        if section in quant_system.config and key in quant_system.config[section]:
            quant_system.config[section][key] = value
            return JSONResponse(content={"message": "配置更新成功"})
        else:
            raise HTTPException(status_code=400, detail="无效的配置项")
            
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/news")
async def get_latest_news():
    """获取最新新闻"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        # 查找最新的新闻文件
        import glob
        news_files = glob.glob("collected_news_*.json")
        if not news_files:
            return JSONResponse(content={"message": "暂无新闻数据"})
        
        latest_news_file = max(news_files)
        
        with open(latest_news_file, 'r', encoding='utf-8') as f:
            news_data = json.load(f)
        
        return JSONResponse(content={
            "news": news_data,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"获取新闻失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/shortages")
async def get_shortage_analyses():
    """获取短缺分析结果"""
    if not quant_system:
        raise HTTPException(status_code=500, detail="系统未初始化")
    
    try:
        # 查找最新的短缺分析文件
        output_dir = quant_system.config['output']['output_directory']
        if not os.path.exists(output_dir):
            return JSONResponse(content={"message": "暂无短缺分析结果"})
        
        import glob
        shortage_files = glob.glob(os.path.join(output_dir, "shortage_analysis_*.json"))
        if not shortage_files:
            return JSONResponse(content={"message": "暂无短缺分析结果"})
        
        latest_shortage_file = max(shortage_files)
        
        with open(latest_shortage_file, 'r', encoding='utf-8') as f:
            shortage_data = json.load(f)
        
        return JSONResponse(content={
            "shortages": shortage_data,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"获取短缺分析失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 创建HTML模板
def create_html_templates():
    """创建HTML模板文件"""
    
    # 主页模板
    index_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>量化交易系统 - 供应短缺分析</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.7.2/font/bootstrap-icons.css" rel="stylesheet">
    <style>
        .card-header { background-color: #f8f9fa; }
        .status-indicator { width: 12px; height: 12px; border-radius: 50%; display: inline-block; margin-right: 8px; }
        .status-running { background-color: #28a745; }
        .status-idle { background-color: #6c757d; }
        .status-error { background-color: #dc3545; }
        .metric-card { text-align: center; padding: 20px; }
        .metric-value { font-size: 2rem; font-weight: bold; color: #007bff; }
        .metric-label { color: #6c757d; margin-top: 10px; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="#">
                <i class="bi bi-graph-up"></i> 量化交易系统
            </a>
            <span class="navbar-text">供应短缺投资机会识别</span>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- 系统状态 -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-info-circle"></i> 系统状态</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-3">
                                <div class="metric-card">
                                    <div class="metric-value" id="status-indicator">●</div>
                                    <div class="metric-label">系统状态</div>
                                </div>
                            </div>
                            <div class="col-md-3">
                                <div class="metric-card">
                                    <div class="metric-value" id="last-run">-</div>
                                    <div class="metric-label">最后运行</div>
                                </div>
                            </div>
                            <div class="col-md-3">
                                <div class="metric-card">
                                    <div class="metric-value" id="total-news">0</div>
                                    <div class="metric-label">处理新闻</div>
                                </div>
                            </div>
                            <div class="col-md-3">
                                <div class="metric-card">
                                    <div class="metric-value" id="total-recommendations">0</div>
                                    <div class="metric-label">生成推荐</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 操作控制 -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-play-circle"></i> 系统操作</h5>
                    </div>
                    <div class="card-body">
                        <form id="analysis-form">
                            <div class="row">
                                <div class="col-md-3">
                                    <label for="risk-tolerance" class="form-label">风险承受能力</label>
                                    <select class="form-select" id="risk-tolerance">
                                        <option value="conservative">保守型</option>
                                        <option value="moderate" selected>平衡型</option>
                                        <option value="aggressive">激进型</option>
                                    </select>
                                </div>
                                <div class="col-md-3">
                                    <label for="investment-amount" class="form-label">投资金额</label>
                                    <input type="number" class="form-control" id="investment-amount" value="100000" min="10000">
                                </div>
                                <div class="col-md-3">
                                    <div class="form-check mt-4">
                                        <input class="form-check-input" type="checkbox" id="force-refresh">
                                        <label class="form-check-label" for="force-refresh">
                                            强制刷新新闻
                                        </label>
                                    </div>
                                </div>
                                <div class="col-md-3">
                                    <button type="submit" class="btn btn-primary btn-lg mt-4 w-100">
                                        <i class="bi bi-play-fill"></i> 开始分析
                                    </button>
                                </div>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>

        <!-- 分析结果 -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-bar-chart"></i> 分析结果</h5>
                    </div>
                    <div class="card-body">
                        <div id="results-content">
                            <p class="text-muted text-center">点击"开始分析"按钮开始分析</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 投资推荐 -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-lightbulb"></i> 投资推荐</h5>
                    </div>
                    <div class="card-body">
                        <div id="recommendations-content">
                            <p class="text-muted text-center">分析完成后将显示投资推荐</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // 页面加载完成后获取系统状态
        document.addEventListener('DOMContentLoaded', function() {
            updateSystemStatus();
            
            // 设置定时刷新
            setInterval(updateSystemStatus, 30000); // 每30秒刷新一次
        });

        // 分析表单提交
        document.getElementById('analysis-form').addEventListener('submit', function(e) {
            e.preventDefault();
            runAnalysis();
        });

        // 更新系统状态
        async function updateSystemStatus() {
            try {
                const response = await fetch('/api/status');
                const status = await response.json();
                
                // 更新状态指示器
                const statusIndicator = document.getElementById('status-indicator');
                if (status.status === 'running') {
                    statusIndicator.className = 'metric-value status-running';
                    statusIndicator.textContent = '●';
                } else if (status.status === 'idle') {
                    statusIndicator.className = 'metric-value status-idle';
                    statusIndicator.textContent = '●';
                } else {
                    statusIndicator.className = 'metric-value status-error';
                    statusIndicator.textContent = '●';
                }
                
                // 更新其他指标
                document.getElementById('last-run').textContent = status.last_run_time ? 
                    new Date(status.last_run_time).toLocaleString() : '-';
                document.getElementById('total-news').textContent = status.total_news_processed;
                document.getElementById('total-recommendations').textContent = status.total_recommendations_generated;
                
            } catch (error) {
                console.error('获取系统状态失败:', error);
            }
        }

        // 运行分析
        async function runAnalysis() {
            const riskTolerance = document.getElementById('risk-tolerance').value;
            const investmentAmount = parseFloat(document.getElementById('investment-amount').value);
            const forceRefresh = document.getElementById('force-refresh').checked;
            
            try {
                // 显示加载状态
                document.getElementById('results-content').innerHTML = 
                    '<div class="text-center"><div class="spinner-border" role="status"></div><p class="mt-2">分析进行中...</p></div>';
                
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        risk_tolerance: riskTolerance,
                        investment_amount: investmentAmount,
                        force_refresh: forceRefresh
                    })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    // 分析已启动，开始轮询结果
                    pollResults();
                } else {
                    throw new Error(result.detail || '分析启动失败');
                }
                
            } catch (error) {
                console.error('运行分析失败:', error);
                document.getElementById('results-content').innerHTML = 
                    `<div class="alert alert-danger">分析失败: ${error.message}</div>`;
            }
        }

        // 轮询分析结果
        async function pollResults() {
            let attempts = 0;
            const maxAttempts = 60; // 最多等待5分钟
            
            const poll = async () => {
                try {
                    const response = await fetch('/api/results');
                    const result = await response.json();
                    
                    if (response.ok && result.recommendations) {
                        // 分析完成，显示结果
                        displayResults(result);
                        return;
                    }
                    
                    attempts++;
                    if (attempts < maxAttempts) {
                        // 继续轮询
                        setTimeout(poll, 5000); // 每5秒检查一次
                    } else {
                        // 超时
                        document.getElementById('results-content').innerHTML = 
                            '<div class="alert alert-warning">分析超时，请稍后检查结果</div>';
                    }
                    
                } catch (error) {
                    console.error('轮询结果失败:', error);
                    attempts++;
                    if (attempts < maxAttempts) {
                        setTimeout(poll, 5000);
                    }
                }
            };
            
            poll();
        }

        // 显示分析结果
        function displayResults(result) {
            const recommendations = result.recommendations;
            
            // 显示结果摘要
            document.getElementById('results-content').innerHTML = `
                <div class="alert alert-success">
                    <h6>分析完成！</h6>
                    <p>生成了 ${recommendations.length} 条投资推荐</p>
                    ${result.excel_report ? `<p>Excel报告: ${result.excel_report}</p>` : ''}
                </div>
            `;
            
            // 显示投资推荐
            displayRecommendations(recommendations);
            
            // 更新系统状态
            updateSystemStatus();
        }

        // 显示投资推荐
        function displayRecommendations(recommendations) {
            if (!recommendations || recommendations.length === 0) {
                document.getElementById('recommendations-content').innerHTML = 
                    '<p class="text-muted text-center">暂无投资推荐</p>';
                return;
            }
            
            let html = '<div class="table-responsive"><table class="table table-striped">';
            html += '<thead><tr><th>股票代码</th><th>公司名称</th><th>投资建议</th><th>机会分数</th><th>风险等级</th><th>投资比例</th></tr></thead><tbody>';
            
            recommendations.forEach(rec => {
                const actionClass = rec.recommendation_action === 'strong_buy' ? 'text-success' : 
                                  rec.recommendation_action === 'buy' ? 'text-primary' : 'text-warning';
                
                html += `<tr>
                    <td><strong>${rec.stock_symbol}</strong></td>
                    <td>${rec.company_name}</td>
                    <td><span class="${actionClass}">${rec.recommendation_action}</span></td>
                    <td>${rec.opportunity_score.toFixed(1)}</td>
                    <td>${rec.risk_level}</td>
                    <td>${(rec.portfolio_allocation * 100).toFixed(1)}%</td>
                </tr>`;
            });
            
            html += '</tbody></table></div>';
            
            document.getElementById('recommendations-content').innerHTML = html;
        }
    </script>
</body>
</html>
    """
    
    # 写入模板文件
    with open(templates_dir / "index.html", "w", encoding="utf-8") as f:
        f.write(index_html)
    
    logger.info("HTML模板文件创建完成")

# 创建静态文件
def create_static_files():
    """创建静态文件"""
    
    # 创建CSS文件
    css_content = """
/* 自定义样式 */
.status-indicator {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
}

.status-running {
    background-color: #28a745;
}

.status-idle {
    background-color: #6c757d;
}

.status-error {
    background-color: #dc3545;
}

.metric-card {
    text-align: center;
    padding: 20px;
}

.metric-value {
    font-size: 2rem;
    font-weight: bold;
    color: #007bff;
}

.metric-label {
    color: #6c757d;
    margin-top: 10px;
}

.table th {
    background-color: #f8f9fa;
    border-top: none;
}

.alert {
    border-radius: 8px;
}

.card {
    border-radius: 10px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.card-header {
    border-radius: 10px 10px 0 0 !important;
}
    """
    
    with open(static_dir / "style.css", "w", encoding="utf-8") as f:
        f.write(css_content)
    
    logger.info("静态文件创建完成")

if __name__ == "__main__":
    # 创建必要的文件
    create_html_templates()
    create_static_files()
    
    # 启动Web服务器
    uvicorn.run(
        "web_app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
