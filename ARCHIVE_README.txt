# 📦 Incubator Edge System 完整壓縮包

## 解壓縮後的資料夾結構

```
incubator-edge-system/
├── README.md                    # 專案說明
├── INDEX.md                     # 總覽文件
├── DEMO_GUIDE.md               # 展示指南
├── PRESENTATION.md             # 技術簡報
├── DEPLOYMENT_CHECKLIST.md     # 部署檢查清單
├── CHANGELOG.md                # 修正記錄
│
├── requirements.txt            # Python 依賴
├── start.sh / start.bat        # 啟動腳本
├── test_system.py              # 系統測試
├── test_runtime.py             # Runtime 測試
│
├── config/
│   └── policy.yaml             # Policy 配置
│
├── central/
│   ├── central_server.py       # Central Server
│   └── templates/
│       └── dashboard.html      # Dashboard UI
│
├── node/
│   ├── host_runtime.py         # Edge Node 主程式
│   ├── plugin_manager.py       # Plugin 管理器
│   └── policy_engine.py        # Policy 引擎
│
└── plugins/
    ├── base_plugin.py          # Plugin 基礎介面
    ├── sensors/                # 感測器
    ├── actuators/              # 致動器
    └── display/                # 顯示器
```

## 快速開始

1. 解壓縮檔案
2. 進入資料夾: `cd incubator-edge-system`
3. 安裝依賴: `pip install -r requirements.txt`
4. 測試系統: `python test_system.py`
5. 啟動展示: `./start.sh` (或 `start.bat`)

## 注意事項

- 所有檔案已包含在此壓縮檔中
- 解壓後保留完整資料夾結構
- 不需要額外下載其他檔案
- Bug 已修正，可直接使用

版本: v1.0.1
最後更新: 2026-01-03
