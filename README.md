# 慧眼智侦 — 申请欺诈 AI 筛查系统

## 项目简介

基于AI大模型的申请欺诈智能筛查系统，通过多维度特征分析和共性模式识别，快速发现潜在的欺诈申请行为。

## 核心功能

1. **多维度数据分析**
   - 客户基本信息分析
   - 设备ID关联分析
   - 地理位置聚类分析
   - 时间模式分析

2. **共性特征提取**
   - 完全相同特征识别
   - 高相似度特征发现（如电话号码仅相差一位）
   - 异常模式聚类
   - 关联关系挖掘

3. **AI智能分析**
   - 基于GPT-4的异常模式识别
   - 自动生成风险报告
   - 欺诈团伙识别
   - 风险评分

## 技术栈

### 后端
- Python 3.10+
- Flask (Web框架)
- Pandas, NumPy (数据处理)
- Scikit-learn (机器学习)
- OpenAI GPT-4 (智能分析)

### 前端
- React 18
- Ant Design
- ECharts (可视化)

## 快速开始

### 环境准备

```bash
# 安装后端依赖
cd backend
pip install -r requirements.txt

# 安装前端依赖
cd frontend
npm install
```

### 配置

创建 `backend/.env` 文件：

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
FLASK_ENV=development
```

### 运行

```bash
# 启动后端服务
cd backend
python run.py

# 启动前端开发服务器
cd frontend
npm start
```

## 系统架构

```
慧眼智侦系统
├── 数据输入层
│   ├── 客户信息
│   ├── 设备信息
│   ├── 位置信息
│   └── 时间信息
├── 特征工程层
│   ├── 数据清洗
│   ├── 特征提取
│   └── 特征标准化
├── 分析引擎层
│   ├── 相似度计算
│   ├── 聚类分析
│   ├── 关联分析
│   └── AI智能识别
└── 输出展示层
    ├── 风险评分
    ├── 共性报告
    ├── 可视化图表
    └── 决策建议
```

## 使用示例

### API调用示例

```python
import requests

# 分析申请数据
response = requests.post('http://localhost:5000/api/analyze', json={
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
        },
        # ... 更多申请数据
    ]
})

print(response.json())
```

## 主要算法

1. **编辑距离算法**: 识别相似文本（如电话号码仅相差一位）
2. **Jaccard相似度**: 计算集合相似度
3. **DBSCAN聚类**: 发现地理位置聚集模式
4. **时间序列分析**: 识别异常时间模式
5. **GPT-4分析**: 深度模式识别和风险评估

## 输出报告示例

系统会生成包含以下内容的分析报告：

- 🔍 **共性特征摘要**: 发现的主要共性模式
- ⚠️ **高风险群体**: 识别出的可疑申请群组
- 📊 **统计分析**: 各维度数据统计
- 💡 **AI洞察**: GPT-4生成的深度分析
- 🎯 **处置建议**: 针对性的风控建议

## 项目结构

```
.
├── backend/                # 后端服务
│   ├── app/
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心算法
│   │   ├── models/        # 数据模型
│   │   └── utils/         # 工具函数
│   ├── requirements.txt
│   └── run.py
├── frontend/              # 前端应用
│   ├── src/
│   │   ├── components/    # React组件
│   │   ├── pages/         # 页面
│   │   └── services/      # API服务
│   └── package.json
├── data/                  # 数据目录
│   ├── sample/           # 示例数据
│   └── reports/          # 生成报告
└── tests/                # 测试用例
```

## 开发团队

GenSpark AI Developer

## 许可证

MIT License
