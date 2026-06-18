#!/usr/bin/env python3
"""
打包腳本 - 建立保留資料夾結構的壓縮檔
"""
import os
import zipfile
from pathlib import Path
import datetime


def create_archive():
    """建立專案壓縮檔"""
    
    # 專案根目錄
    project_root = Path(__file__).parent
    project_name = "incubator-edge-system"
    
    # 輸出檔案名稱（包含時間戳記）
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"{project_name}_v1.1.0_{timestamp}.zip"
    output_path = project_root / output_file
    
    # 要排除的檔案和資料夾
    exclude_patterns = {
        '__pycache__',
        '*.pyc',
        '.git',
        '.gitignore',
        'venv',
        '.venv',
        '.DS_Store',
        '*.log',
        output_file  # 排除輸出檔案本身
    }
    
    print("="*60)
    print(f"打包專案: {project_name}")
    print("="*60)
    
    # 建立壓縮檔
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        file_count = 0
        
        # 遍歷專案目錄
        for root, dirs, files in os.walk(project_root):
            # 移除排除的資料夾
            dirs[:] = [d for d in dirs if d not in exclude_patterns]
            
            # 計算相對路徑
            rel_root = Path(root).relative_to(project_root)
            
            # 跳過根目錄本身
            if str(rel_root) == '.':
                arc_root = Path(project_name)
            else:
                arc_root = Path(project_name) / rel_root
            
            # 加入檔案
            for file in files:
                # 跳過排除的檔案
                if any(file.endswith(pattern.replace('*', '')) for pattern in exclude_patterns if '*' in pattern):
                    continue
                if file in exclude_patterns:
                    continue
                if file.endswith('.zip'):
                    continue
                
                file_path = Path(root) / file
                arc_path = arc_root / file
                
                zipf.write(file_path, arc_path)
                file_count += 1
                print(f"  ✓ {arc_path}")
    
    # 檔案大小
    file_size = output_path.stat().st_size / 1024  # KB
    
    print("\n" + "="*60)
    print(f"✅ 打包完成！")
    print(f"   檔案: {output_file}")
    print(f"   大小: {file_size:.1f} KB")
    print(f"   檔案數: {file_count}")
    print("="*60)
    print("\n📦 下載此檔案即可獲得完整專案結構！")
    print(f"   解壓後會建立 '{project_name}/' 資料夾\n")
    
    return output_path


def create_readme_for_archive():
    """建立壓縮檔說明文件"""
    content = """# 📦 Incubator Edge System 完整壓縮包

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

版本: v1.1.0
最後更新: 2026-06-18
"""
    
    readme_path = Path(__file__).parent / "ARCHIVE_README.txt"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return readme_path


if __name__ == "__main__":
    # 建立說明文件
    readme_path = create_readme_for_archive()
    print(f"建立說明文件: {readme_path}\n")
    
    # 建立壓縮檔
    archive_path = create_archive()
    
    print("\n💡 提示:")
    print("   在 Claude.ai 右側找到這個 .zip 檔案並下載")
    print("   解壓後即可獲得完整的專案資料夾結構！\n")
