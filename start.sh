#!/bin/bash

echo "========================================="
echo "Incubator Edge System - Quick Start"
echo "========================================="
echo ""

# 檢查是否已安裝依賴
if [ ! -d "venv" ]; then
    echo "⚠️  虛擬環境不存在，正在建立..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    echo "✓ 依賴安裝完成"
else
    source venv/bin/activate
    echo "✓ 使用現有虛擬環境"
fi

echo ""
echo "請選擇啟動模式："
echo "1. 啟動 Central Server (監控中心)"
echo "2. 啟動 Edge Node (邊緣節點)"
echo "3. 同時啟動 (開發模式)"
echo ""
read -p "請輸入選項 [1-3]: " choice

case $choice in
    1)
        echo ""
        echo "正在啟動 Central Server..."
        echo "Dashboard: http://localhost:5000"
        python central/central_server.py
        ;;
    2)
        echo ""
        echo "正在啟動 Edge Node..."
        python node/host_runtime.py
        ;;
    3)
        echo ""
        echo "正在同時啟動 Central Server 和 Edge Node..."
        echo "Dashboard: http://localhost:5000"
        echo ""
        
        # 在背景啟動 Central Server
        python central/central_server.py &
        CENTRAL_PID=$!
        
        # 等待 3 秒讓 Central Server 啟動
        sleep 3
        
        # 啟動 Edge Node
        python node/host_runtime.py
        
        # 清理：當 Node 停止時，也停止 Central
        kill $CENTRAL_PID 2>/dev/null
        ;;
    *)
        echo "無效的選項"
        exit 1
        ;;
esac
