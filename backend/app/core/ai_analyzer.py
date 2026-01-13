"""
AI智能分析模块 - 集成大模型进行深度分析
"""
import os
import json
from typing import List, Dict, Any
from openai import OpenAI
from app.models import CommonPattern, FraudGroup


class AIAnalyzer:
    """AI智能分析器"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        """
        初始化AI分析器
        
        Args:
            api_key: OpenAI API密钥
            base_url: API基础URL
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.base_url = base_url or os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        try:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        except TypeError:
            # Fallback for older OpenAI library versions
            self.client = OpenAI(api_key=self.api_key)
    
    def analyze_patterns(self, patterns: List[CommonPattern], 
                        fraud_groups: List[FraudGroup],
                        statistics: Dict[str, Any]) -> str:
        """
        使用AI大模型分析欺诈模式
        
        Args:
            patterns: 检测到的共性特征列表
            fraud_groups: 识别出的欺诈团伙列表
            statistics: 统计数据
            
        Returns:
            AI生成的分析报告
        """
        # 构建分析提示
        prompt = self._build_analysis_prompt(patterns, fraud_groups, statistics)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位资深的金融风控专家，擅长识别和分析申请欺诈行为。请基于提供的数据分析结果，给出专业的风险评估和建议。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"AI分析暂时不可用: {str(e)}"
    
    def _build_analysis_prompt(self, patterns: List[CommonPattern],
                              fraud_groups: List[FraudGroup],
                              statistics: Dict[str, Any]) -> str:
        """构建分析提示"""
        
        # 统计信息摘要
        stats_summary = self._format_statistics(statistics)
        
        # 共性特征摘要
        patterns_summary = self._format_patterns(patterns)
        
        # 团伙信息摘要
        groups_summary = self._format_fraud_groups(fraud_groups)
        
        prompt = f"""
请分析以下申请欺诈筛查数据，提供专业的风险评估报告：

## 数据统计概览
{stats_summary}

## 检测到的共性特征
{patterns_summary}

## 识别出的可疑团伙
{groups_summary}

请从以下几个方面进行分析：

1. **欺诈风险总体评估**：基于检测到的共性特征和团伙信息，评估整体欺诈风险等级

2. **关键风险点识别**：指出最值得关注的风险点和异常模式

3. **欺诈手法推断**：根据共性特征推断可能的欺诈手法和组织方式

4. **风控建议**：提供具体的风控措施和审核建议

5. **后续关注重点**：建议后续需要重点监控的指标和行为

请用专业、简洁的语言回答，突出重点，便于风控人员快速理解和采取行动。
"""
        return prompt
    
    @staticmethod
    def _format_statistics(statistics: Dict[str, Any]) -> str:
        """格式化统计信息"""
        lines = []
        
        if 'time_features' in statistics:
            time_stats = statistics['time_features']
            if 'fast_activation_count' in time_stats:
                lines.append(f"- 异常快速开卡数量: {time_stats['fast_activation_count']}")
            if 'avg_activation_minutes' in time_stats:
                lines.append(f"- 平均开卡时长: {time_stats['avg_activation_minutes']:.1f}分钟")
        
        if 'device_features' in statistics:
            device_stats = statistics['device_features']
            if 'reused_devices' in device_stats:
                lines.append(f"- 重复使用设备数: {device_stats['reused_devices']}")
            if 'reused_ips' in device_stats:
                lines.append(f"- 重复使用IP数: {device_stats['reused_ips']}")
        
        if 'location_features' in statistics:
            location_stats = statistics['location_features']
            if 'province_distribution' in location_stats:
                top_provinces = sorted(
                    location_stats['province_distribution'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:3]
                lines.append(f"- 主要申请地区: {', '.join([f'{p}({c})' for p, c in top_provinces])}")
        
        return "\n".join(lines) if lines else "无统计数据"
    
    @staticmethod
    def _format_patterns(patterns: List[CommonPattern]) -> str:
        """格式化共性特征"""
        if not patterns:
            return "未检测到明显共性特征"
        
        lines = []
        
        # 按风险等级分组
        high_risk = [p for p in patterns if p.risk_level == 'high']
        medium_risk = [p for p in patterns if p.risk_level == 'medium']
        
        if high_risk:
            lines.append("### 高风险特征：")
            for i, pattern in enumerate(high_risk[:5], 1):  # 最多显示5个
                lines.append(f"{i}. {pattern.description}")
        
        if medium_risk:
            lines.append("\n### 中风险特征：")
            for i, pattern in enumerate(medium_risk[:5], 1):
                lines.append(f"{i}. {pattern.description}")
        
        lines.append(f"\n共检测到 {len(patterns)} 项共性特征")
        
        return "\n".join(lines)
    
    @staticmethod
    def _format_fraud_groups(fraud_groups: List[FraudGroup]) -> str:
        """格式化团伙信息"""
        if not fraud_groups:
            return "未识别出明显的欺诈团伙"
        
        lines = []
        
        # 只显示高风险团伙
        high_risk_groups = [g for g in fraud_groups if g.risk_level == 'high']
        
        if high_risk_groups:
            lines.append(f"识别出 {len(high_risk_groups)} 个高风险团伙：\n")
            
            for i, group in enumerate(high_risk_groups[:3], 1):  # 最多显示3个
                lines.append(f"**团伙 {group.group_id}**")
                lines.append(f"- 成员数量: {len(group.customer_ids)}")
                lines.append(f"- 风险分数: {group.risk_score:.1f}")
                lines.append(f"- 主要特征: {', '.join(group.characteristics)}")
                lines.append(f"- 涉及客户: {', '.join(group.customer_ids[:5])}...")
                lines.append("")
        
        lines.append(f"共识别出 {len(fraud_groups)} 个可疑团伙")
        
        return "\n".join(lines)
    
    def generate_recommendations(self, fraud_groups: List[FraudGroup]) -> List[str]:
        """
        生成处置建议
        
        Args:
            fraud_groups: 欺诈团伙列表
            
        Returns:
            建议列表
        """
        recommendations = []
        
        high_risk_count = sum(1 for g in fraud_groups if g.risk_level == 'high')
        medium_risk_count = sum(1 for g in fraud_groups if g.risk_level == 'medium')
        
        if high_risk_count > 0:
            recommendations.append(
                f"🔴 紧急处理：发现{high_risk_count}个高风险团伙，建议立即人工核查相关申请"
            )
        
        if medium_risk_count > 0:
            recommendations.append(
                f"🟡 重点关注：发现{medium_risk_count}个中风险团伙，建议加强审核流程"
            )
        
        # 基于共性特征给出具体建议
        all_characteristics = set()
        for group in fraud_groups:
            all_characteristics.update(group.characteristics)
        
        if "共享设备ID" in all_characteristics:
            recommendations.append(
                "📱 建议强化设备指纹识别，限制单一设备多次申请"
            )
        
        if "相同IP地址" in all_characteristics:
            recommendations.append(
                "🌐 建议加强IP地址监控，识别集中式批量申请"
            )
        
        if "地理位置聚集" in all_characteristics:
            recommendations.append(
                "📍 建议关注地理位置异常聚集情况，可能存在线下组织"
            )
        
        if "异常时间模式" in all_characteristics:
            recommendations.append(
                "⏰ 建议设置申请频率限制，防止短时间批量操作"
            )
        
        if not recommendations:
            recommendations.append(
                "✅ 当前未发现高风险欺诈模式，建议继续监控"
            )
        
        return recommendations
    
    def quick_risk_assessment(self, application_data: Dict[str, Any],
                            historical_patterns: List[CommonPattern] = None) -> Dict[str, Any]:
        """
        单个申请的快速风险评估
        
        Args:
            application_data: 单个申请数据
            historical_patterns: 历史共性特征（可选）
            
        Returns:
            风险评估结果
        """
        risk_score = 0
        risk_factors = []
        
        # 基础风险检查
        if application_data.get('device_id'):
            # 这里可以查询历史数据库，检查设备是否重复使用
            pass
        
        if application_data.get('activation_duration'):
            duration = float(application_data['activation_duration'])
            if duration < 5:
                risk_score += 20
                risk_factors.append("异常快速开卡")
        
        # 如果提供了历史模式，检查是否匹配
        if historical_patterns:
            for pattern in historical_patterns:
                if pattern.risk_level == 'high':
                    # 检查当前申请是否匹配该模式
                    # 这里需要根据实际情况实现匹配逻辑
                    pass
        
        # 确定风险等级
        if risk_score >= 70:
            risk_level = 'high'
        elif risk_score >= 40:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'customer_id': application_data.get('customer_id'),
            'risk_score': risk_score,
            'risk_level': risk_level,
            'risk_factors': risk_factors,
            'recommendation': self._get_quick_recommendation(risk_level)
        }
    
    @staticmethod
    def _get_quick_recommendation(risk_level: str) -> str:
        """获取快速评估建议"""
        if risk_level == 'high':
            return "建议拒绝或人工复核"
        elif risk_level == 'medium':
            return "建议加强审核"
        else:
            return "可以正常审批"
