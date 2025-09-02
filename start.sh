#!/bin/bash

# 量化交易系统启动脚本

echo "=== 量化交易系统启动脚本 ==="
echo ""

# 检查Python版本
python_version=$(python3 --version 2>&1)
if [[ $? -ne 0 ]]; then
    echo "错误: 未找到Python3，请先安装Python3"
    exit 1
fi
echo "Python版本: $python_version"

# 检查是否已安装依赖
echo "检查依赖包..."
if ! python3 -c "import yfinance, pandas, numpy" 2>/dev/null; then
    echo "安装依赖包..."
    pip3 install -r requirements.txt
    if [[ $? -ne 0 ]]; then
        echo "错误: 依赖包安装失败"
        exit 1
    fi
    echo "依赖包安装完成"
else
    echo "依赖包已安装"
fi

# 创建输出目录
mkdir -p output
echo "输出目录已创建"

# 检查环境变量
if [[ -z "$OPENAI_API_KEY" ]]; then
    echo "警告: 未设置OPENAI_API_KEY环境变量，AI增强分析功能将不可用"
fi

if [[ -z "$ALPHA_VANTAGE_API_KEY" ]]; then
    echo "警告: 未设置ALPHA_VANTAGE_API_KEY环境变量，部分股票数据可能无法获取"
fi

echo ""
echo "选择启动模式:"
echo "1. 命令行模式 (运行一次分析)"
echo "2. 定时模式 (每6小时运行一次)"
echo "3. Web界面模式"
echo "4. 显示系统状态"
echo ""

read -p "请输入选择 (1-4): " choice

case $choice in
    1)
        echo "启动命令行模式..."
        python3 main.py --run
        ;;
    2)
        echo "启动定时模式..."
        python3 main.py --schedule
        ;;
    3)
        echo "启动Web界面..."
        echo "Web界面将在 http://localhost:8000 启动"
        python3 web_app.py
        ;;
    4)
        echo "显示系统状态..."
        python3 main.py --status
        ;;
    *)
        echo "无效选择，启动默认模式..."
        python3 main.py --run
        ;;
esac
