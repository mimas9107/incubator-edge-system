"""
Central System Server
中央監控系統 - Flask + WebSocket
"""
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from datetime import datetime
from typing import Dict, Any, List
import threading
import time


app = Flask(__name__)
app.config['SECRET_KEY'] = 'incubator-edge-system-2024'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# 全域狀態
nodes: Dict[str, Dict[str, Any]] = {}
observations_history: List[Dict[str, Any]] = []
events_history: List[Dict[str, Any]] = []


@app.route('/')
def index():
    """主頁面"""
    return render_template('dashboard.html')


@app.route('/api/nodes', methods=['GET'])
def get_nodes():
    """取得所有 Node 狀態"""
    return jsonify({
        'nodes': list(nodes.values()),
        'count': len(nodes)
    })


@app.route('/api/nodes/<node_id>', methods=['GET'])
def get_node(node_id):
    """取得指定 Node 狀態"""
    if node_id in nodes:
        return jsonify(nodes[node_id])
    return jsonify({'error': 'Node not found'}), 404


@app.route('/api/nodes/report', methods=['POST'])
def report_observation():
    """接收 Node 上報的觀測數據"""
    try:
        data = request.json
        node_id = data.get('node_id')
        
        if not node_id:
            return jsonify({'error': 'node_id required'}), 400
        
        # 更新 Node 狀態
        nodes[node_id] = {
            'node_id': node_id,
            'last_update': data.get('timestamp'),
            'observations': data.get('observations', []),
            'plugin_status': data.get('plugin_status', {}),
            'status': 'online'
        }
        
        # 記錄歷史
        for obs in data.get('observations', []):
            obs['node_id'] = node_id
            observations_history.append(obs)
        
        # 限制歷史記錄大小
        if len(observations_history) > 1000:
            observations_history[:] = observations_history[-1000:]
        
        # 即時推送到前端
        socketio.emit('node_update', {
            'node_id': node_id,
            'data': nodes[node_id]
        })
        
        return jsonify({'status': 'ok'})
        
    except Exception as e:
        print(f"[Central] Error processing report: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/observations', methods=['GET'])
def get_observations():
    """取得觀測歷史"""
    node_id = request.args.get('node_id')
    limit = int(request.args.get('limit', 100))
    
    if node_id:
        filtered = [obs for obs in observations_history if obs.get('node_id') == node_id]
        return jsonify({'observations': filtered[-limit:]})
    
    return jsonify({'observations': observations_history[-limit:]})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """取得統計資訊"""
    stats = {
        'total_nodes': len(nodes),
        'online_nodes': sum(1 for n in nodes.values() if n.get('status') == 'online'),
        'total_observations': len(observations_history),
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(stats)


@socketio.on('connect')
def handle_connect():
    """WebSocket 連接"""
    print('[Central] Client connected')
    emit('connected', {'status': 'ok'})


@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket 斷線"""
    print('[Central] Client disconnected')


@socketio.on('request_status')
def handle_status_request():
    """請求狀態更新"""
    emit('status_update', {
        'nodes': list(nodes.values()),
        'timestamp': datetime.utcnow().isoformat()
    })


def monitor_nodes():
    """監控 Node 狀態（背景執行緒）"""
    while True:
        current_time = datetime.utcnow()
        
        for node_id, node in nodes.items():
            # 檢查是否超過 30 秒沒更新
            last_update = node.get('last_update')
            if last_update:
                try:
                    last_time = datetime.fromisoformat(last_update.replace('Z', ''))
                    diff = (current_time - last_time).total_seconds()
                    
                    if diff > 30:
                        node['status'] = 'offline'
                        socketio.emit('node_offline', {'node_id': node_id})
                except:
                    pass
        
        time.sleep(10)


def main():
    """啟動 Central Server"""
    print("="*60)
    print("Incubator Edge System - Central Server")
    print("="*60)
    print("Dashboard: http://localhost:5000")
    print("API: http://localhost:5000/api")
    print("="*60)
    
    # 啟動監控執行緒
    monitor_thread = threading.Thread(target=monitor_nodes, daemon=True)
    monitor_thread.start()
    
    # 啟動 Flask
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)


if __name__ == '__main__':
    main()
