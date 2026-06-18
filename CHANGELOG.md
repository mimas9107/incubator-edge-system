---
name:          "CHANGELOG.md"
description:   "專案修正與版本更新記錄"
created_date:  "2026/01/01 09:00:00"
modified_date: "2026/06/18 10:00:00"
project_version: "1.1.0"
document_version: "1.1.0"
agent_sign: ['human/PM', 'gemini cli/current_agent']
---

# 修正記錄

## 版本 v1.1.0 (2026-06-18)

### 🚀 主要功能與效能提升

**1. 規則衝突處理與複合條件支援**
- 實作 All-match 策略，允許同時執行多條匹配規則。
- 引入智能衝突解決機制，確保同一 Plugin 的命令按優先級執行。
- 支援複合條件 (AND 邏輯) 規則配置。

**2. 資料持久化 (Data Persistence)**
- 整合 SQLite 資料庫，將感測數據、命令記錄與系統事件永久保存。
- 實作 `DataPersistence` 類別，提供高效的時序資料儲存與查詢。
- 支援自動資料清理與統計資訊取得。

**3. 錯誤處理與健康監控 (Health Monitoring)**
- 實作分級錯誤處理 (DEBUG, INFO, WARNING, ERROR, CRITICAL)。
- 引入 `HealthMonitor` 自動追蹤 Plugin 健康狀態與連續失敗。
- 實作 `SafeExecutor` 提供自動重試與安全執行包裝。
- 增加系統保護機制，當關鍵 Plugin 失敗時自動停機。

### ✅ 驗證結果

**測試通過**: 
```bash
python test_enhanced.py
# 增強功能測試通過 ✅

python test_system.py
# 系統整合測試通過 ✅
```

## 版本 v1.0.1 (2026-01-03)

### 🐛 Bug 修正

**問題**: LED 和 LCD Plugin 類別名稱大小寫不一致導致無法載入

**修正內容**:
1. **plugins/actuators/led_actuator.py**: 修正類別名稱為 `LedActuatorPlugin`。
2. **plugins/display/lcd_display.py**: 修正類別名稱為 `LcdDisplayPlugin`。
3. **test_system.py**: 更新 import 語句。

### 📝 命名規則說明

為保持一致性，Plugin Manager 使用以下命名轉換規則：
- `temperature` → `TemperatureSensorPlugin`
- `humidity` → `HumiditySensorPlugin`
- `fan` → `FanActuatorPlugin`
- `led` → `LedActuatorPlugin`
- `lcd` → `LcdDisplayPlugin`
