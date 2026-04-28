import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify
from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG
from graph.query_engine import QueryEngine
from graph.graph_manager import GraphManager

app = Flask(__name__)

query_engine = None
graph_manager = None

def initialize_system():
    global query_engine, graph_manager
    try:
        graph_manager = GraphManager()
        query_engine = QueryEngine()
        print("系统初始化成功！")
    except Exception as e:
        print(f"系统初始化失败: {e}")
        raise

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({
                'success': False,
                'error': '请提供问题内容'
            }), 400
        
        question = data['question'].strip()
        if not question:
            return jsonify({
                'success': False,
                'error': '问题不能为空'
            }), 400
        
        if not query_engine:
            return jsonify({
                'success': False,
                'error': '系统未初始化，请联系管理员'
            }), 500
        
        result = query_engine.process_question(question)
        
        return jsonify({
            'success': result['success'],
            'answer': result['answer'],
            'data': result['data'],
            'parsed': result.get('parsed', {})
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/init', methods=['POST'])
def init_database():
    try:
        data = request.get_json()
        clear_first = data.get('clear_first', True) if data else True
        
        if not graph_manager:
            return jsonify({
                'success': False,
                'error': '系统未初始化，请联系管理员'
            }), 500
        
        graph_manager.initialize_database(clear_first=clear_first)
        
        return jsonify({
            'success': True,
            'message': '知识图谱初始化成功'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'message': '系统运行正常',
        'query_engine_initialized': query_engine is not None,
        'graph_manager_initialized': graph_manager is not None
    })

if __name__ == '__main__':
    initialize_system()
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
