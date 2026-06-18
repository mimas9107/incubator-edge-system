---
name:          "SPEC.md"
description:   "Incubator Edge System 規格說明書"
created_date:  "2026/06/18 10:15:00"
modified_date: "2026/06/18 10:15:00"
project_version: "1.1.0"
document_version: "1.0.0"
agent_sign: ['gemini cli/current_agent']
---

# Incubator Edge System 規格說明書

## 1. 系統目標
本系統旨在提供一個高度模組化、可擴展的邊緣計算 (Edge Computing) 孵化器控制方案。支援即時環境監控、自動化策略執行與中央化管理。

## 2. 硬體與軟體架構
- **邊緣節點 (Edge Node)**: 運行於 Raspberry Pi 或類似設備上的 Runtime 環境。
- **中央伺服器 (Central Server)**: 提供 Web Dashboard、API 與策略下發。
- **Plugin 系統**: 抽象化感測器與致動器操作。

## 3. 核心組件
- **Host Runtime**: 協調 Plugin、策略引擎與資料持久化。
- **Plugin Manager**: 動態載入並管理各種硬體 Plugin。
- **Policy Engine**: 基於 YAML 配置的宣告式控制邏輯，支援 All-match 評估與衝突解決。
- **Data Persistence**: 使用 SQLite 進行時序數據與事件記錄。
- **Health Monitor**: 追蹤系統穩定性，提供分級錯誤報告與安全停機機制。

## 4. 數據通訊
- **邊緣與中央**: 透過 HTTP REST API 進行觀測數據上傳與策略同步。
- **即時通知**: 支援 WebSocket (Socket.IO) 進行即時狀態更新。

## 5. 配置規範
使用 `config/policy.yaml` 定義控制規則：
```yaml
rules:
  - name: <rule_name>
    when:
      - { sensor: <sensor_type>, value_gt: <threshold> }
    then:
      - { plugin: <actuator_type>, action: <action>, value: <val>, priority: <int> }
```
