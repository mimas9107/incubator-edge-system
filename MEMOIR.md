---
name:          "MEMOIR.md"
description:   "Incubator Edge System 專案備忘錄與架構演進"
created_date:  "2026/06/18 10:20:00"
modified_date: "2026/06/18 10:20:00"
project_version: "1.1.0"
document_version: "1.0.0"
agent_sign: ['gemini cli/current_agent']
---

# Incubator Edge System 專案備忘錄

## 1. 專案背景
本專案最初設計為一個簡單的控制系統，但在演進過程中發現了對於複雜規則、數據可靠性與系統穩定性的強烈需求。

## 2. 關鍵架構決策

### 2.1 All-match 策略 (v1.1.0)
- **背景**: 舊有的 First-match 策略導致當溫度與濕度同時觸發規則時，只有其中之一能被執行。
- **決策**: 改採 All-match 策略，並引入基於優先級 (Priority) 的衝突解決方案。
- **影響**: 顯著提升了控制邏輯的靈活性與反應能力。

### 2.2 資料持久化 (v1.1.0)
- **背景**: 原系統數據僅存於記憶體，重啟後數據遺失且無法分析趨勢。
- **決策**: 引入 SQLite 作為邊緣端資料庫。
- **理由**: SQLite 是輕量級、免配置的檔案式資料庫，非常適合邊緣節點環境。

### 2.3 健康監控系統 (v1.1.0)
- **背景**: Plugin 載入失敗或通訊超時常導致系統在「亞健康」狀態下運作而不被發覺。
- **決策**: 實作 `HealthMonitor` 與 `Severity` 分級機制。
- **規則**: 對於關鍵 Plugin (如溫度計、風扇) 的連續失敗將觸發 CRITICAL 警報並安全停機。

## 3. 經驗與教訓
- **命名一致性**: 在 v1.0.1 修正了 LED/LCD 類別名稱大小寫問題，學到在自動載入機制中，嚴格的命名慣例 (Naming Convention) 至關重要。
- **異步 IO**: 目前系統主循環仍以同步為主，未來若 Plugin 數量大幅增加，可能需要考慮全面異步化 (asyncio)。

## 4. 未來展望
- 支援 PID 控制演算法以減少溫度震盪。
- 整合 Prometheus/Grafana 進行更深入的效能監控。
- 實作 Plugin 的熱更新機制。
