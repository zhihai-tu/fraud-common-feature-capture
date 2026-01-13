# API使用文档

## 基础信息

- **基础URL**: `http://localhost:5000/api`
- **数据格式**: JSON
- **编码**: UTF-8

## API端点

### 1. 健康检查

**端点**: `GET /api/health`

**描述**: 检查服务是否正常运行

**请求示例**:
```bash
curl http://localhost:5000/api/health
```

**响应示例**:
```json
{
  "status": "healthy",
  "service": "慧眼智侦 - 申请欺诈AI筛查系统"
}
```

---

### 2. 完整欺诈分析

**端点**: `POST /api/analyze`

**描述**: 对一批申请数据进行完整的欺诈分析，包括共性特征检测、团伙识别和AI深度分析

**请求体**:
```json
{
  "applications": [
    {
      "customer_id": "C001",
      "name": "张三",
      "phone": "13812345678",
      "id_card": "310101199001011234",
      "company_phone": "021-12345678",
      "company_name": "上海XX科技有限公司",
      "email": "zhangsan@example.com",
      "address": "上海市浦东新区张江高科技园区",
      "device_id": "DEVICE001",
      "ip_address": "192.168.1.100",
      "location": "上海市浦东新区",
      "latitude": 31.2047,
      "longitude": 121.5937,
      "apply_time": "2024-01-10 10:30:00",
      "activate_time": "2024-01-10 11:00:00"
    }
  ],
  "use_ai": true
}
```

**字段说明**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| customer_id | string | 是 | 客户唯一标识 |
| name | string | 是 | 客户姓名 |
| phone | string | 是 | 手机号码 |
| id_card | string | 否 | 身份证号 |
| company_phone | string | 否 | 单位电话 |
| company_name | string | 否 | 单位名称 |
| email | string | 否 | 电子邮箱 |
| address | string | 否 | 地址 |
| device_id | string | 否 | 设备ID |
| ip_address | string | 否 | IP地址 |
| location | string | 否 | 位置描述 |
| latitude | number | 否 | 纬度 |
| longitude | number | 否 | 经度 |
| apply_time | string | 否 | 申请时间 (格式: YYYY-MM-DD HH:mm:ss) |
| activate_time | string | 否 | 开卡时间 (格式: YYYY-MM-DD HH:mm:ss) |
| use_ai | boolean | 否 | 是否使用AI分析（默认true） |

**响应示例**:
```json
{
  "success": true,
  "report": {
    "report_id": "uuid-string",
    "analyze_time": "2024-01-10 12:00:00",
    "total_applications": 10,
    "fraud_groups": [
      {
        "group_id": "GROUP_001",
        "customer_ids": ["C001", "C002", "C003"],
        "risk_score": 85.5,
        "risk_level": "high",
        "characteristics": [
          "共享设备ID",
          "相同IP地址",
          "单位电话相同或相似"
        ],
        "recommendation": "建议立即人工核查，暂停审批流程",
        "common_patterns": [...]
      }
    ],
    "common_patterns": [...],
    "statistics": {...},
    "ai_insights": "AI生成的深度分析报告...",
    "recommendations": [
      "🔴 紧急处理：发现2个高风险团伙",
      "📱 建议强化设备指纹识别"
    ]
  }
}
```

**cURL示例**:
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d @data/sample/fraud_applications.json
```

---

### 3. 快速检查

**端点**: `POST /api/quick-check`

**描述**: 对单个申请进行快速风险评估

**请求体**:
```json
{
  "customer_id": "C001",
  "name": "张三",
  "phone": "13812345678",
  "device_id": "DEVICE001",
  "activation_duration": 3
}
```

**响应示例**:
```json
{
  "success": true,
  "result": {
    "customer_id": "C001",
    "risk_score": 20,
    "risk_level": "low",
    "risk_factors": ["异常快速开卡"],
    "recommendation": "建议加强审核"
  }
}
```

---

### 4. 批量快速检查

**端点**: `POST /api/batch-check`

**描述**: 批量快速检查多个申请

**请求体**:
```json
{
  "applications": [
    {
      "customer_id": "C001",
      "name": "张三",
      "phone": "13812345678"
    },
    {
      "customer_id": "C002",
      "name": "李四",
      "phone": "13812345679"
    }
  ]
}
```

**响应示例**:
```json
{
  "success": true,
  "results": [
    {
      "customer_id": "C001",
      "risk_score": 20,
      "risk_level": "low",
      "risk_factors": [],
      "recommendation": "可以正常审批"
    },
    {
      "customer_id": "C002",
      "risk_score": 45,
      "risk_level": "medium",
      "risk_factors": ["异常快速开卡"],
      "recommendation": "建议加强审核"
    }
  ]
}
```

---

### 5. 获取统计信息

**端点**: `POST /api/statistics`

**描述**: 获取申请数据的统计分析

**请求体**:
```json
{
  "applications": [...]
}
```

**响应示例**:
```json
{
  "success": true,
  "statistics": {
    "time_features": {
      "avg_activation_minutes": 25.5,
      "fast_activation_count": 3,
      "hour_distribution": {...}
    },
    "location_features": {
      "province_distribution": {
        "上海市": 5,
        "江苏省": 3
      }
    },
    "device_features": {
      "unique_devices": 7,
      "reused_devices": 2
    }
  }
}
```

---

## 错误响应

所有API在出错时返回以下格式：

```json
{
  "success": false,
  "error": "错误描述信息"
}
```

HTTP状态码：
- `400`: 请求参数错误
- `500`: 服务器内部错误

---

## Python调用示例

```python
import requests
import json

# 1. 完整分析
with open('data/sample/fraud_applications.json', 'r') as f:
    applications = json.load(f)

response = requests.post(
    'http://localhost:5000/api/analyze',
    json={
        'applications': applications,
        'use_ai': True
    }
)

report = response.json()
print(f"检测到 {len(report['report']['fraud_groups'])} 个可疑团伙")

# 2. 快速检查
response = requests.post(
    'http://localhost:5000/api/quick-check',
    json={
        'customer_id': 'TEST001',
        'name': '测试用户',
        'activation_duration': 2
    }
)

result = response.json()
print(f"风险等级: {result['result']['risk_level']}")
```

---

## JavaScript调用示例

```javascript
// 1. 完整分析
fetch('http://localhost:5000/api/analyze', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    applications: [...],
    use_ai: true
  })
})
.then(response => response.json())
.then(data => {
  console.log('分析完成:', data.report);
});

// 2. 快速检查
fetch('http://localhost:5000/api/quick-check', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    customer_id: 'TEST001',
    name: '测试用户',
    activation_duration: 2
  })
})
.then(response => response.json())
.then(data => {
  console.log('风险等级:', data.result.risk_level);
});
```

---

## 注意事项

1. **API Key配置**: 使用AI分析功能需要在后端配置OpenAI API Key
2. **数据量**: 建议单次分析的申请数量不超过1000条
3. **响应时间**: 使用AI分析时响应时间会较长（5-15秒）
4. **数据隐私**: 请确保传输的数据符合隐私保护要求
5. **并发限制**: 建议控制并发请求数量，避免超过API配额
