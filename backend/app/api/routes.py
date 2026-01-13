"""
Flask API路由
"""
from flask import Blueprint, request, jsonify
from app.core.engine import FraudAnalysisEngine
from typing import Dict, Any
import os

api_bp = Blueprint('api', __name__)

# 初始化分析引擎
engine = None


def get_engine() -> FraudAnalysisEngine:
    """获取或创建分析引擎实例"""
    global engine
    if engine is None:
        api_key = os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('OPENAI_BASE_URL')
        engine = FraudAnalysisEngine(api_key, base_url)
    return engine


@api_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'service': '慧眼智侦 - 申请欺诈AI筛查系统'
    })


@api_bp.route('/analyze', methods=['POST'])
def analyze_applications():
    """
    分析申请数据
    
    请求体示例:
    {
        "applications": [
            {
                "customer_id": "C001",
                "name": "张三",
                "phone": "13812345678",
                "company_phone": "021-12345678",
                "device_id": "DEVICE001",
                "location": "上海市浦东新区",
                "apply_time": "2024-01-10 10:30:00",
                "activate_time": "2024-01-10 11:00:00"
            }
        ],
        "use_ai": true
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'applications' not in data:
            return jsonify({
                'error': '请提供applications数据'
            }), 400
        
        applications = data['applications']
        use_ai = data.get('use_ai', True)
        
        if not isinstance(applications, list) or len(applications) == 0:
            return jsonify({
                'error': 'applications必须是非空列表'
            }), 400
        
        # 执行分析
        analysis_engine = get_engine()
        report = analysis_engine.analyze(applications, use_ai=use_ai)
        
        return jsonify({
            'success': True,
            'report': report.to_dict()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/quick-check', methods=['POST'])
def quick_check():
    """
    快速检查单个申请
    
    请求体示例:
    {
        "customer_id": "C001",
        "name": "张三",
        "phone": "13812345678",
        "device_id": "DEVICE001",
        "activation_duration": 3
    }
    """
    try:
        application = request.get_json()
        
        if not application:
            return jsonify({
                'error': '请提供申请数据'
            }), 400
        
        # 执行快速检查
        analysis_engine = get_engine()
        result = analysis_engine.quick_check(application)
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/batch-check', methods=['POST'])
def batch_check():
    """
    批量快速检查
    
    请求体示例:
    {
        "applications": [
            {
                "customer_id": "C001",
                "name": "张三",
                ...
            }
        ]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'applications' not in data:
            return jsonify({
                'error': '请提供applications数据'
            }), 400
        
        applications = data['applications']
        
        if not isinstance(applications, list):
            return jsonify({
                'error': 'applications必须是列表'
            }), 400
        
        # 执行批量检查
        analysis_engine = get_engine()
        results = analysis_engine.batch_check(applications)
        
        return jsonify({
            'success': True,
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/statistics', methods=['POST'])
def get_statistics():
    """
    获取数据统计信息
    
    请求体示例:
    {
        "applications": [...]
    }
    """
    try:
        from app.core.preprocessing import DataPreprocessor, FeatureExtractor
        
        data = request.get_json()
        
        if not data or 'applications' not in data:
            return jsonify({
                'error': '请提供applications数据'
            }), 400
        
        applications = data['applications']
        
        # 数据预处理和特征提取
        preprocessor = DataPreprocessor()
        df = preprocessor.load_data(applications)
        
        feature_extractor = FeatureExtractor(df)
        statistics = feature_extractor.extract_all_features()
        
        return jsonify({
            'success': True,
            'statistics': statistics
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
