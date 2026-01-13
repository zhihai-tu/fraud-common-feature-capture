"""
应用启动脚本
"""
from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    print(f"""
    ╔════════════════════════════════════════════════════════════╗
    ║                                                            ║
    ║        慧眼智侦 - 申请欺诈 AI 筛查系统                    ║
    ║        Fraud Detection AI System                           ║
    ║                                                            ║
    ║        服务运行在: http://localhost:{port}                 ║
    ║        API文档: http://localhost:{port}/api/health         ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)
