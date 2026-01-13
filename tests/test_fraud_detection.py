"""
测试脚本 - 测试欺诈检测系统
"""
import json
import sys
import os

# 添加backend到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.engine import FraudAnalysisEngine


def load_sample_data():
    """加载示例数据"""
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample', 'fraud_applications.json')
    with open(data_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_without_ai():
    """测试不使用AI的分析"""
    print("=" * 80)
    print("测试1: 基于规则的欺诈检测（不使用AI）")
    print("=" * 80)
    
    # 加载数据
    applications = load_sample_data()
    print(f"\n加载了 {len(applications)} 条申请数据\n")
    
    # 创建分析引擎（不需要API key）
    engine = FraudAnalysisEngine()
    
    # 执行分析（不使用AI）
    print("开始分析...")
    report = engine.analyze(applications, use_ai=False)
    
    # 输出结果
    print(f"\n分析完成！报告ID: {report.report_id}")
    print(f"分析时间: {report.analyze_time}")
    print(f"总申请数: {report.total_applications}")
    
    print(f"\n检测到 {len(report.common_patterns)} 项共性特征:")
    for i, pattern in enumerate(report.common_patterns[:10], 1):
        print(f"{i}. [{pattern.risk_level.upper()}] {pattern.description}")
    
    print(f"\n识别出 {len(report.fraud_groups)} 个可疑团伙:")
    for group in report.fraud_groups[:5]:
        print(f"\n团伙 {group.group_id}:")
        print(f"  - 成员数量: {len(group.customer_ids)}")
        print(f"  - 风险等级: {group.risk_level}")
        print(f"  - 风险分数: {group.risk_score:.1f}")
        print(f"  - 主要特征: {', '.join(group.characteristics)}")
        print(f"  - 涉及客户: {', '.join(group.customer_ids)}")
        print(f"  - 处置建议: {group.recommendation}")
    
    print(f"\n系统建议:")
    for i, rec in enumerate(report.recommendations, 1):
        print(f"{i}. {rec}")
    
    # 统计信息
    print(f"\n数据统计:")
    if 'device_features' in report.statistics:
        device_stats = report.statistics['device_features']
        print(f"  - 设备重复使用: {device_stats.get('reused_devices', 0)} 个")
        print(f"  - IP地址重复: {device_stats.get('reused_ips', 0)} 个")
    
    if 'time_features' in report.statistics:
        time_stats = report.statistics['time_features']
        print(f"  - 异常快速开卡: {time_stats.get('fast_activation_count', 0)} 个")
        print(f"  - 平均开卡时长: {time_stats.get('avg_activation_minutes', 0):.1f} 分钟")
    
    return report


def test_with_ai():
    """测试使用AI的分析"""
    print("\n" + "=" * 80)
    print("测试2: AI增强的欺诈检测")
    print("=" * 80)
    
    # 检查是否配置了API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your_openai_api_key_here':
        print("\n⚠️  未配置OpenAI API Key，跳过AI测试")
        print("如需测试AI功能，请在backend/.env文件中配置OPENAI_API_KEY")
        return None
    
    # 加载数据
    applications = load_sample_data()
    
    # 创建分析引擎
    engine = FraudAnalysisEngine(api_key)
    
    # 执行分析（使用AI）
    print("\n开始AI分析（这可能需要几秒钟）...")
    report = engine.analyze(applications, use_ai=True)
    
    print(f"\nAI深度分析结果:")
    print("-" * 80)
    print(report.ai_insights)
    print("-" * 80)
    
    return report


def test_quick_check():
    """测试快速检查功能"""
    print("\n" + "=" * 80)
    print("测试3: 单个申请快速检查")
    print("=" * 80)
    
    engine = FraudAnalysisEngine()
    
    # 测试一个可疑申请
    suspicious_app = {
        "customer_id": "TEST001",
        "name": "测试用户",
        "phone": "13800000000",
        "activation_duration": 2  # 异常快速开卡
    }
    
    print("\n检查申请:", suspicious_app)
    result = engine.quick_check(suspicious_app)
    
    print(f"\n快速检查结果:")
    print(f"  - 客户ID: {result['customer_id']}")
    print(f"  - 风险分数: {result['risk_score']}")
    print(f"  - 风险等级: {result['risk_level']}")
    print(f"  - 风险因素: {result['risk_factors']}")
    print(f"  - 处置建议: {result['recommendation']}")


def save_report(report, filename='analysis_report.json'):
    """保存报告到文件"""
    output_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'reports', filename)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report.to_dict(), f, ensure_ascii=False, indent=2)
    
    print(f"\n报告已保存到: {output_path}")


if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║                                                            ║
    ║        慧眼智侦 - 申请欺诈 AI 筛查系统                    ║
    ║        测试程序                                            ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # 测试1: 基于规则的分析
        report1 = test_without_ai()
        if report1:
            save_report(report1, 'rule_based_report.json')
        
        # 测试2: AI增强分析
        report2 = test_with_ai()
        if report2:
            save_report(report2, 'ai_enhanced_report.json')
        
        # 测试3: 快速检查
        test_quick_check()
        
        print("\n" + "=" * 80)
        print("所有测试完成！")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
