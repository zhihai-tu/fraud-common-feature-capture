# 部署指南

## 环境要求

- Python 3.10+
- pip 或 conda
- (可选) Docker

## 本地部署

### 1. 克隆项目

```bash
cd /home/user/webapp
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

复制配置文件：
```bash
cp .env.example .env
```

编辑 `.env` 文件，配置必要参数：
```env
# OpenAI API配置（如需使用AI分析功能）
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1

# Flask配置
FLASK_ENV=development
PORT=5000
```

### 4. 运行测试

```bash
cd ..
python tests/test_fraud_detection.py
```

### 5. 启动服务

```bash
cd backend
python run.py
```

服务将在 `http://localhost:5000` 启动。

### 6. 验证服务

```bash
curl http://localhost:5000/api/health
```

预期响应：
```json
{
  "status": "healthy",
  "service": "慧眼智侦 - 申请欺诈AI筛查系统"
}
```

---

## Docker部署

### 1. 创建Dockerfile

在 `backend` 目录创建 `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 5000

# 启动命令
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120", "run:app"]
```

### 2. 构建镜像

```bash
cd backend
docker build -t fraud-detection-api .
```

### 3. 运行容器

```bash
docker run -d \
  -p 5000:5000 \
  -e OPENAI_API_KEY=your_api_key \
  -e OPENAI_BASE_URL=https://api.openai.com/v1 \
  --name fraud-detection \
  fraud-detection-api
```

### 4. 查看日志

```bash
docker logs -f fraud-detection
```

---

## 生产环境部署

### 使用Gunicorn

1. 安装Gunicorn（已包含在requirements.txt中）

2. 启动服务：
```bash
cd backend
gunicorn --bind 0.0.0.0:5000 \
         --workers 4 \
         --timeout 120 \
         --access-logfile access.log \
         --error-logfile error.log \
         run:app
```

### 使用Nginx反向代理

1. 安装Nginx：
```bash
sudo apt-get install nginx
```

2. 配置Nginx (`/etc/nginx/sites-available/fraud-detection`):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 增加超时时间（AI分析可能需要较长时间）
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }
}
```

3. 启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/fraud-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 使用Systemd管理服务

1. 创建服务文件 `/etc/systemd/system/fraud-detection.service`:
```ini
[Unit]
Description=Fraud Detection API Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/home/user/webapp/backend
Environment="PATH=/usr/local/bin"
Environment="OPENAI_API_KEY=your_api_key"
Environment="OPENAI_BASE_URL=https://api.openai.com/v1"
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 120 run:app
Restart=always

[Install]
WantedBy=multi-user.target
```

2. 启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl start fraud-detection
sudo systemctl enable fraud-detection
sudo systemctl status fraud-detection
```

---

## 云平台部署

### AWS EC2

1. 启动EC2实例（推荐t3.medium或更高）
2. 安装Python和依赖
3. 配置安全组开放端口5000
4. 按照本地部署步骤部署
5. 配置Nginx和SSL证书

### 阿里云ECS

1. 创建ECS实例
2. 安装运行环境
3. 配置安全组规则
4. 部署应用
5. 绑定域名和配置SSL

### Docker Compose部署

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_BASE_URL=${OPENAI_BASE_URL}
      - FLASK_ENV=production
    restart: always
    volumes:
      - ./data:/app/data
    
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - api
    restart: always
```

启动：
```bash
docker-compose up -d
```

---

## 性能优化

### 1. 增加Worker数量

根据CPU核心数调整Gunicorn workers：
```bash
gunicorn --workers $(( 2 * $(nproc) + 1 )) run:app
```

### 2. 启用缓存

对于重复的分析请求，可以使用Redis缓存结果：

```python
# 安装redis
pip install redis

# 在代码中使用
import redis
r = redis.Redis(host='localhost', port=6379, db=0)
```

### 3. 数据库持久化

对于大规模使用，建议将分析结果存储到数据库：
- PostgreSQL（推荐）
- MySQL
- MongoDB

### 4. 异步处理

对于大批量分析，使用Celery进行异步处理：

```bash
pip install celery redis

# 启动Celery worker
celery -A app.celery worker --loglevel=info
```

---

## 监控和日志

### 日志配置

在 `backend/app/__init__.py` 中配置日志：

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
if not app.debug:
    file_handler = RotatingFileHandler(
        'logs/fraud_detection.log',
        maxBytes=10240000,
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

### 性能监控

使用Prometheus + Grafana监控系统性能：

```bash
pip install prometheus-flask-exporter

# 在应用中添加
from prometheus_flask_exporter import PrometheusMetrics
metrics = PrometheusMetrics(app)
```

---

## 安全建议

1. **API Key保护**：使用环境变量，不要硬编码
2. **HTTPS**：生产环境必须使用SSL/TLS
3. **限流**：使用Flask-Limiter限制请求频率
4. **认证**：添加API认证机制（JWT、API Key等）
5. **数据加密**：敏感数据传输和存储加密
6. **输入验证**：严格验证所有输入数据
7. **防火墙**：配置防火墙规则

---

## 故障排查

### 服务无法启动

检查：
1. Python版本是否正确
2. 依赖是否安装完整
3. 端口是否被占用
4. 环境变量是否配置

### API响应慢

检查：
1. OpenAI API是否可访问
2. 数据量是否过大
3. 网络连接是否正常
4. Worker数量是否足够

### AI分析失败

检查：
1. OPENAI_API_KEY是否有效
2. API配额是否用完
3. 网络是否能访问OpenAI服务

---

## 备份和恢复

### 备份数据

```bash
# 备份分析报告
tar -czf reports_backup_$(date +%Y%m%d).tar.gz data/reports/

# 备份配置
cp backend/.env backend/.env.backup
```

### 恢复数据

```bash
# 恢复报告
tar -xzf reports_backup_20240110.tar.gz -C data/

# 恢复配置
cp backend/.env.backup backend/.env
```

---

## 技术支持

如有问题，请查看：
- [API文档](./API.md)
- [GitHub Issues](https://github.com/your-repo/issues)
- 联系开发团队
