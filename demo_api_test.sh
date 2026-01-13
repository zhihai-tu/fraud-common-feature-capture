#!/bin/bash

API_BASE="https://5000-ircdkc0kwvd7knbrxm24d-b32ec7bb.sandbox.novita.ai"

echo "======================================================================"
echo "慧眼智侦 - API 演示测试"
echo "======================================================================"
echo ""

echo "1️⃣  健康检查..."
curl -s "$API_BASE/api/health" | python -m json.tool
echo ""
echo ""

echo "2️⃣  快速风险检查（单个申请）..."
curl -s -X POST "$API_BASE/api/quick-check" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "TEST001",
    "name": "测试用户",
    "phone": "13800000000",
    "activation_duration": 2
  }' | python -m json.tool
echo ""
echo ""

echo "3️⃣  完整欺诈分析（检测共性特征和团伙）..."
curl -s -X POST "$API_BASE/api/analyze" \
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
      },
      {
        "customer_id": "C003",
        "name": "王五",
        "phone": "13812345680",
        "company_phone": "021-12345679",
        "device_id": "DEVICE001",
        "ip_address": "192.168.1.101",
        "location": "上海市浦东新区",
        "latitude": 31.2045,
        "longitude": 121.5935,
        "apply_time": "2024-01-10 10:34:00",
        "activate_time": "2024-01-10 10:37:00"
      }
    ],
    "use_ai": false
  }' | python -c "
import json, sys
data = json.load(sys.stdin)
report = data['report']
print(f'✅ 分析完成')
print(f'📊 总申请数: {report[\"total_applications\"]}')
print(f'🔍 检测到共性特征: {len(report[\"common_patterns\"])} 项')
print(f'⚠️  识别出可疑团伙: {len(report[\"fraud_groups\"])} 个')
if report['fraud_groups']:
    group = report['fraud_groups'][0]
    print(f'\\n团伙详情:')
    print(f'  - 团伙ID: {group[\"group_id\"]}')
    print(f'  - 成员数量: {len(group[\"customer_ids\"])}')
    print(f'  - 风险等级: {group[\"risk_level\"]}')
    print(f'  - 风险分数: {group[\"risk_score\"]:.1f}/100')
    print(f'  - 主要特征: {\", \".join(group[\"characteristics\"])}')
print(f'\\n💡 处置建议:')
for rec in report['recommendations']:
    print(f'  {rec}')
"

echo ""
echo "======================================================================"
echo "演示完成！"
echo "======================================================================"
