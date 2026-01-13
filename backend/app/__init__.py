"""
Flask应用初始化
"""
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
import os


def create_app():
    """创建Flask应用"""
    # 加载环境变量
    load_dotenv()
    
    app = Flask(__name__)
    
    # 配置CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 注册蓝图
    from app.api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # 根路由
    @app.route('/')
    def index():
        return {
            'service': '慧眼智侦 - 申请欺诈AI筛查系统',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'health': '/api/health',
                'analyze': '/api/analyze (POST)',
                'quick_check': '/api/quick-check (POST)',
                'batch_check': '/api/batch-check (POST)',
                'statistics': '/api/statistics (POST)'
            }
        }
    
    return app
