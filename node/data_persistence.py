"""
Data Persistence Module
使用 SQLite 實現資料持久化（類似時序資料庫）
"""
import sqlite3
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import threading


class DataPersistence:
    """資料持久化管理"""
    
    def __init__(self, db_path: str = "data/observations.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        
        # 確保資料目錄存在
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # 初始化資料庫
        self._init_database()
        
        print(f"[DataPersistence] Database initialized: {db_path}")
    
    def _init_database(self):
        """初始化資料庫表結構"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 觀測資料表（時序資料）
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    node_id TEXT NOT NULL,
                    plugin_id TEXT NOT NULL,
                    capability TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    value REAL,
                    value_text TEXT,
                    unit TEXT,
                    quality TEXT,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 命令執行記錄
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS commands (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    node_id TEXT NOT NULL,
                    target_plugin TEXT NOT NULL,
                    command TEXT NOT NULL,
                    params TEXT,
                    rule_name TEXT,
                    priority INTEGER,
                    timestamp TEXT NOT NULL,
                    success BOOLEAN,
                    error_message TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 系統事件記錄
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    node_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    severity TEXT,
                    message TEXT,
                    details TEXT,
                    timestamp TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 建立索引提升查詢效能
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_obs_timestamp 
                ON observations(timestamp DESC)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_obs_node_capability 
                ON observations(node_id, capability)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_cmd_timestamp 
                ON commands(timestamp DESC)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_events_timestamp 
                ON events(timestamp DESC)
            ''')
            
            conn.commit()
    
    def store_observation(self, observation: Dict[str, Any], node_id: str = "unknown") -> bool:
        """
        儲存單筆觀測數據
        
        Args:
            observation: 觀測數據
            node_id: 節點 ID
        """
        try:
            with self.lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    value = observation.get('value')
                    value_num = float(value) if isinstance(value, (int, float)) else None
                    value_text = str(value) if value_num is None else None
                    
                    cursor.execute('''
                        INSERT INTO observations 
                        (node_id, plugin_id, capability, timestamp, value, value_text, unit, quality, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        node_id,
                        observation.get('plugin_id', 'unknown'),
                        observation.get('capability', 'unknown'),
                        observation.get('timestamp', datetime.utcnow().isoformat()),
                        value_num,
                        value_text,
                        observation.get('unit', ''),
                        observation.get('quality', 'ok'),
                        json.dumps(observation.get('metadata', {}))
                    ))
                    
                    conn.commit()
            return True
            
        except Exception as e:
            print(f"[DataPersistence] Error storing observation: {e}")
            return False
    
    def store_observations_batch(self, observations: List[Dict[str, Any]], node_id: str = "unknown") -> int:
        """
        批次儲存觀測數據
        
        Returns:
            成功儲存的數量
        """
        success_count = 0
        
        try:
            with self.lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    for obs in observations:
                        try:
                            value = obs.get('value')
                            value_num = float(value) if isinstance(value, (int, float)) else None
                            value_text = str(value) if value_num is None else None
                            
                            cursor.execute('''
                                INSERT INTO observations 
                                (node_id, plugin_id, capability, timestamp, value, value_text, unit, quality, metadata)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                node_id,
                                obs.get('plugin_id', 'unknown'),
                                obs.get('capability', 'unknown'),
                                obs.get('timestamp', datetime.utcnow().isoformat()),
                                value_num,
                                value_text,
                                obs.get('unit', ''),
                                obs.get('quality', 'ok'),
                                json.dumps(obs.get('metadata', {}))
                            ))
                            success_count += 1
                        except Exception as e:
                            print(f"[DataPersistence] Error in batch item: {e}")
                    
                    conn.commit()
            
            return success_count
            
        except Exception as e:
            print(f"[DataPersistence] Error in batch store: {e}")
            return success_count
    
    def store_command(self, command: Dict[str, Any], node_id: str, success: bool = True, 
                     error_message: str = None) -> bool:
        """儲存命令執行記錄"""
        try:
            with self.lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO commands 
                        (node_id, target_plugin, command, params, rule_name, priority, timestamp, success, error_message)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        node_id,
                        command.get('target_plugin', 'unknown'),
                        command.get('command', 'unknown'),
                        json.dumps(command.get('params', {})),
                        command.get('rule_name', 'unknown'),
                        command.get('priority', 999),
                        datetime.utcnow().isoformat(),
                        success,
                        error_message
                    ))
                    
                    conn.commit()
            return True
            
        except Exception as e:
            print(f"[DataPersistence] Error storing command: {e}")
            return False
    
    def store_event(self, node_id: str, event_type: str, severity: str, 
                   message: str, details: Dict[str, Any] = None) -> bool:
        """儲存系統事件"""
        try:
            with self.lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO events 
                        (node_id, event_type, severity, message, details, timestamp)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        node_id,
                        event_type,
                        severity,
                        message,
                        json.dumps(details or {}),
                        datetime.utcnow().isoformat()
                    ))
                    
                    conn.commit()
            return True
            
        except Exception as e:
            print(f"[DataPersistence] Error storing event: {e}")
            return False
    
    def query_observations(self, node_id: Optional[str] = None, 
                          capability: Optional[str] = None,
                          start_time: Optional[datetime] = None,
                          end_time: Optional[datetime] = None,
                          limit: int = 1000) -> List[Dict[str, Any]]:
        """
        查詢觀測數據
        
        Args:
            node_id: 節點 ID（可選）
            capability: 能力類型（可選）
            start_time: 開始時間（可選）
            end_time: 結束時間（可選）
            limit: 返回數量限制
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = "SELECT * FROM observations WHERE 1=1"
                params = []
                
                if node_id:
                    query += " AND node_id = ?"
                    params.append(node_id)
                
                if capability:
                    query += " AND capability = ?"
                    params.append(capability)
                
                if start_time:
                    query += " AND timestamp >= ?"
                    params.append(start_time.isoformat())
                
                if end_time:
                    query += " AND timestamp <= ?"
                    params.append(end_time.isoformat())
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
                
        except Exception as e:
            print(f"[DataPersistence] Error querying observations: {e}")
            return []
    
    def get_statistics(self, node_id: str, capability: str, hours: int = 24) -> Dict[str, Any]:
        """
        取得統計資訊
        
        Args:
            node_id: 節點 ID
            capability: 能力類型
            hours: 統計過去幾小時
        """
        try:
            start_time = datetime.utcnow() - timedelta(hours=hours)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT 
                        COUNT(*) as count,
                        AVG(value) as avg_value,
                        MIN(value) as min_value,
                        MAX(value) as max_value,
                        MIN(timestamp) as first_timestamp,
                        MAX(timestamp) as last_timestamp
                    FROM observations
                    WHERE node_id = ? 
                        AND capability = ? 
                        AND timestamp >= ?
                        AND value IS NOT NULL
                ''', (node_id, capability, start_time.isoformat()))
                
                row = cursor.fetchone()
                
                if row:
                    return {
                        'count': row[0],
                        'average': round(row[1], 2) if row[1] else None,
                        'minimum': row[2],
                        'maximum': row[3],
                        'first_timestamp': row[4],
                        'last_timestamp': row[5],
                        'time_range_hours': hours
                    }
                
                return {}
                
        except Exception as e:
            print(f"[DataPersistence] Error getting statistics: {e}")
            return {}
    
    def cleanup_old_data(self, days: int = 30) -> int:
        """
        清理舊資料
        
        Args:
            days: 保留最近幾天的資料
            
        Returns:
            刪除的記錄數
        """
        try:
            cutoff_time = datetime.utcnow() - timedelta(days=days)
            
            with self.lock:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    # 刪除舊觀測資料
                    cursor.execute('''
                        DELETE FROM observations 
                        WHERE timestamp < ?
                    ''', (cutoff_time.isoformat(),))
                    
                    deleted_obs = cursor.rowcount
                    
                    # 刪除舊命令記錄
                    cursor.execute('''
                        DELETE FROM commands 
                        WHERE timestamp < ?
                    ''', (cutoff_time.isoformat(),))
                    
                    deleted_cmd = cursor.rowcount
                    
                    # 刪除舊事件（但保留 ERROR 等級）
                    cursor.execute('''
                        DELETE FROM events 
                        WHERE timestamp < ? AND severity NOT IN ('ERROR', 'CRITICAL')
                    ''', (cutoff_time.isoformat(),))
                    
                    deleted_evt = cursor.rowcount
                    
                    conn.commit()
                    
                    total_deleted = deleted_obs + deleted_cmd + deleted_evt
                    print(f"[DataPersistence] Cleaned up {total_deleted} old records (>{days} days)")
                    
                    return total_deleted
                    
        except Exception as e:
            print(f"[DataPersistence] Error cleaning up data: {e}")
            return 0
    
    def get_database_size(self) -> Dict[str, Any]:
        """取得資料庫大小資訊"""
        try:
            db_file = Path(self.db_path)
            size_bytes = db_file.stat().st_size
            size_mb = size_bytes / (1024 * 1024)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("SELECT COUNT(*) FROM observations")
                obs_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM commands")
                cmd_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM events")
                evt_count = cursor.fetchone()[0]
            
            return {
                'size_bytes': size_bytes,
                'size_mb': round(size_mb, 2),
                'observations_count': obs_count,
                'commands_count': cmd_count,
                'events_count': evt_count
            }
            
        except Exception as e:
            print(f"[DataPersistence] Error getting database size: {e}")
            return {}
