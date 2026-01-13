# 慧眼智侦 - 快速开始指南

## 🚀 系统已部署并运行

**API服务地址**: https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai

**健康检查**: https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/health

## 📋 功能演示

### 1. 测试API健康状态

```bash
curl https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/health
```

**响应**:
```json
{
  "status": "healthy",
  "service": "慧眼智侦 - 申请欺诈AI筛查系统"
}
```

### 2. 完整欺诈分析示例

```bash
curl -X POST https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "applications": [
      {
        "customer_id": "C001",
        "name": "张三",
        "phone": "13812345678",
        "company_phone": "021-12345678",
        "device_id": "DEVICE001",
        "ip_address": "192.168.1.100",
        "location": "上海市浦东新区",
        "latitude": 31.2047,
        "longitude": 121.5937,
        "apply_time": "2024-01-10 10:30:00",
        "activate_time": "2024-01-10 10:33:00"
      },
      {
        "customer_id": "C002",
        "name": "李四",
        "phone": "13812345679",
        "company_phone": "021-12345678",
        "device_id": "DEVICE001",
        "ip_address": "192.168.1.100",
        "location": "上海市浦东新区",
        "latitude": 31.2050,
        "longitude": 121.5940,
        "apply_time": "2024-01-10 10:32:00",
        "activate_time": "2024-01-10 10:35:00"
      }
    ],
    "use_ai": false
  }'
```

### 3. 快速风险检查

```bash
curl -X POST https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/quick-check \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "TEST001",
    "name": "测试用户",
    "phone": "13800000000",
    "activation_duration": 2
  }'
```

**响应**:
```json
{
  "success": true,
  "result": {
    "customer_id": "TEST001",
    "risk_score": 20,
    "risk_level": "low",
    "risk_factors": ["异常快速开卡"],
    "recommendation": "可以正常审批"
  }
}
```

### 4. Python调用示例

```python
import requests

# 分析多个申请
response = requests.post(
    'https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/analyze',
    json={
        'applications': [
            {
                'customer_id': 'C001',
                'name': '张三',
                'phone': '13812345678',
                'device_id': 'DEVICE001',
                'apply_time': '2024-01-10 10:30:00',
                'activate_time': '2024-01-10 10:33:00'
            },
            # ... 更多申请
        ],
        'use_ai': False
    }
)

result = response.json()
print(f"检测到 {len(result['report']['fraud_groups'])} 个可疑团伙")
print(f"共性特征: {len(result['report']['common_patterns'])} 项")

# 查看风险建议
for rec in result['report']['recommendations']:
    print(rec)
```

### 5. JavaScript调用示例

```javascript
// 使用fetch API
fetch('https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai/api/analyze', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    applications: [
      {
        customer_id: 'C001',
        name: '张三',
        phone: '13812345678',
        device_id: 'DEVICE001'
      }
    ],
    use_ai: false
  })
})
.then(response => response.json())
.then(data => {
  console.log('分析结果:', data.report);
  console.log('风险等级:', data.report.fraud_groups[0]?.risk_level);
});
```

## 🎯 核心检测能力

### 1. 完全相同特征检测
- **设备ID重复**: 识别使用相同设备申请的情况
- **IP地址重复**: 发现来自相同IP的批量申请
- **单位电话相同**: 检测单位信息完全一致的申请
- **公司名称相同**: 识别企业信息重复使用

### 2. 高相似度特征检测
- **电话号码相似**: 识别仅相差1-2位的电话号码（如13812345678和13812345679）
- **姓名相似**: 发现高度相似的姓名模式
- **地址相似**: 检测地址信息的相似性

### 3. 地理位置聚类分析
- **DBSCAN聚类**: 自动识别地理位置上的聚集模式
- **异常聚集告警**: 发现短时间内同一地点的大量申请

### 4. 时间模式分析
- **快速批量申请**: 识别5分钟内的连续申请
- **异常快速开卡**: 检测开卡时长<5分钟的情况
- **申请时间分布**: 分析申请时段的异常模式

### 5. 团伙识别
- **关联分析**: 基于多个共性特征自动识别欺诈团伙
- **风险评分**: 0-100分的风险量化评估
- **风险等级**: high/medium/low三级风险分类

## 📊 真实数据测试结果

运行测试程序，使用包含10个申请的示例数据：

```bash
python tests/test_fraud_detection.py
```

**检测结果**:
- ✅ 检测到 **16项** 共性特征
- ✅ 识别出 **1个** 高风险欺诈团伙
- ✅ 团伙特征: 共享设备ID、相同IP地址、单位电话相似、地理位置聚集、异常时间模式
- ✅ 风险分数: **100.0**（最高风险）
- ✅ 处置建议: 建议立即人工核查，暂停审批流程

## 🔧 本地开发运行

### 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

### 运行测试
```bash
python tests/test_fraud_detection.py
```

### 启动服务
```bash
cd backend
python run.py
```

服务将在 http://localhost:5000 启动

## 📖 文档链接

- **API文档**: [docs/API.md](docs/API.md)
- **部署指南**: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- **项目README**: [README.md](README.md)

## 🎨 核心算法

1. **Levenshtein编辑距离**: 计算字符串相似度
2. **DBSCAN聚类**: 地理位置聚类分析
3. **图连通分量**: 团伙关联识别
4. **时间序列分析**: 异常时间模式检测
5. **风险评分模型**: 多因素加权评分

## 💡 使用建议

### 风险等级说明

**High（高风险）**:
- 建议立即人工核查
- 暂停审批流程
- 进行深度尽职调查

**Medium（中风险）**:
- 建议加强审核
- 重点关注共性特征
- 必要时进行电话回访

**Low（低风险）**:
- 建议常规审核
- 关注后续用卡行为

### 批量处理建议

- 单次分析建议不超过1000条申请
- 对于大规模数据，建议分批处理
- 使用`use_ai: false`可加快处理速度

### 数据质量要求

必填字段：
- `customer_id`: 客户唯一标识
- `name`: 客户姓名
- `phone`: 手机号码

推荐字段（提高检测准确度）：
- `device_id`: 设备ID
- `ip_address`: IP地址
- `company_phone`: 单位电话
- `location`: 地理位置
- `apply_time`: 申请时间
- `activate_time`: 开卡时间

## 🚀 下一步扩展

1. **前端可视化界面**: React + Ant Design展示分析结果
2. **数据库持久化**: PostgreSQL存储历史分析记录
3. **实时监控**: 接入实时数据流进行即时风险预警
4. **模型优化**: 基于历史数据训练专属风险模型
5. **多维度扩展**: 增加更多业务特征维度

## 📞 技术支持

如有问题或建议，请查看：
- 项目文档
- API文档
- 测试用例

---

**系统已就绪，可以开始使用！** 🎉
