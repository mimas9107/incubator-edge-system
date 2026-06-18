---
name:          "README.md"
description:   "Incubator Edge System 專案說明文件"
created_date:  "2026/01/01 09:00:00"
modified_date: "2026/06/18 10:00:00"
project_version: "1.1.0"
document_version: "1.1.0"
agent_sign: ['human/PM', 'gemini cli/current_agent']
---

# Incubator Edge System - 完整展示版本

## 專案概述

這是一個完整可執行的 Edge Computing 孵化器控制系統，展示：
- Plugin 化架構設計
- 宣告式 Policy 配置
- Host Runtime 自動控制
- Central 監控系統
- 模擬感測器與致動器

## 系統架構

```
┌─────────────────────────────────────────┐
│           Central System                │
│  (Flask Dashboard + API + Policy Engine)│
└──────────────┬──────────────────────────┘
               │ HTTP/REST
               │
┌──────────────▼──────────────────────────┐
│         Host Runtime (Node)             │
│  - Plugin Manager                       │
│  - Policy Evaluator                     │
│  - Command Dispatcher                   │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼───┐  ┌──▼───┐  ┌──▼────┐
│Sensors│  │Actua-│  │Display│
│Plugin │  │tors  │  │Plugin │
└───────┘  └──────┘  └───────┘
```

## 快速開始

### 1. 安裝依賴
```bash
pip install -r requirements.txt
```

### 2. 測試系統（重要！）
```bash
# 先執行測試確保所有組件正常
python test_system.py

# 測試完整 Runtime（可選）
python test_runtime.py
```

應該看到：
```
🎉 所有測試通過！系統準備就緒。
```

### 3. 啟動 Central System
```bash
python central/central_server.py
```
訪問: http://localhost:5000

### 3. 啟動 Edge Node
```bash
python node/host_runtime.py
```

## 展示功能

1. **即時監控**: Dashboard 顯示溫度、濕度、設備狀態
2. **自動控制**: 根據 Policy 自動調節風扇、LED
3. **歷史數據**: 記錄所有感測數據和控制動作
4. **Policy 管理**: 可動態修改控制規則
5. **多節點支援**: 支援多個 Edge Node 同時運行

## 文件結構

```
incubator-edge-system/
├── central/              # Central 監控系統
│   ├── central_server.py
│   ├── templates/        # Dashboard UI
│   └── static/          # CSS/JS
├── node/                # Edge Node Runtime
│   ├── host_runtime.py
│   ├── policy_engine.py
│   └── plugin_manager.py
├── plugins/             # 各類 Plugin
│   ├── sensors/
│   ├── actuators/
│   └── display/
├── config/              # 配置文件
│   └── policy.yaml
└── tests/              # 測試文件
```

## 配置說明

編輯 `config/policy.yaml` 來調整控制規則：

```yaml
targets:
  temperature: { min: 36.5, max: 37.5 }
  humidity: { min: 55, max: 65 }
```

## 技術特點

- ✅ 完全模組化設計
- ✅ 熱插拔 Plugin 支援
- ✅ 宣告式配置
- ✅ 即時 WebSocket 更新
- ✅ RESTful API
- ✅ 完整日誌記錄

## 故障排除

### Plugin 載入失敗

如果看到類似錯誤：
```
[PluginManager] Error registering plugin status_led: module has no attribute 'LedActuatorPlugin'
```

**解決方法**:
1. 確認已安裝所有依賴: `pip install -r requirements.txt`
2. 執行測試腳本: `python test_system.py`
3. 查看 CHANGELOG.md 了解最新修正

### 連接埠被佔用

如果 5000 埠被佔用：
```bash
# Linux/Mac
lsof -i :5000
kill -9 <PID>

# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### 更多幫助

查看詳細文件：
- **DEMO_GUIDE.md** - 展示流程
- **DEPLOYMENT_CHECKLIST.md** - 部署檢查清單
- **CHANGELOG.md** - 修正記錄

