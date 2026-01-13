"""
主分析引擎 - 整合所有分析模块
"""
from typing import List, Dict, Any
from datetime import datetime
import uuid

from app.core.preprocessing import DataPreprocessor, FeatureExtractor
from app.core.pattern_detection import PatternDetector, FraudGroupAnalyzer
from app.core.ai_analyzer import AIAnalyzer
from app.models import Application, AnalysisReport


class FraudAnalysisEngine:
    """欺诈分析引擎"""
    
    def __init__(self, openai_api_key: str = None, openai_base_url: str = None):
        """
        初始化分析引擎
        
        Args:
            openai_api_key: OpenAI API密钥
            openai_base_url: OpenAI API基础URL
        """
        self.preprocessor = DataPreprocessor()
        self.ai_analyzer = None
        
        # 只有在提供了API key时才初始化AI分析器
        if openai_api_key and openai_api_key != 'your_openai_api_key_here':
            try:
                self.ai_analyzer = AIAnalyzer(openai_api_key, openai_base_url)
            except Exception as e:
                print(f"Warning: AI analyzer initialization failed: {e}")
                self.ai_analyzer = None
    
    def analyze(self, applications: List[Dict[str, Any]], 
                use_ai: bool = True) -> AnalysisReport:
        """
        执行完整的欺诈分析流程
        
        Args:
            applications: 申请数据列表
            use_ai: 是否使用AI进行深度分析
            
        Returns:
            分析报告
        """
        # 1. 数据预处理
        df = self.preprocessor.load_data(applications)
        
        # 2. 特征提取
        feature_extractor = FeatureExtractor(df)
        statistics = feature_extractor.extract_all_features()
        
        # 3. 共性特征检测
        pattern_detector = PatternDetector(df)
        common_patterns = pattern_detector.detect_all_patterns()
        
        # 4. 团伙识别
        fraud_analyzer = FraudGroupAnalyzer(df, common_patterns)
        fraud_groups = fraud_analyzer.identify_fraud_groups()
        
        # 5. AI深度分析
        ai_insights = ""
        if use_ai and self.ai_analyzer:
            try:
                ai_insights = self.ai_analyzer.analyze_patterns(
                    common_patterns,
                    fraud_groups,
                    statistics
                )
            except Exception as e:
                ai_insights = f"AI分析遇到错误: {str(e)}\n\n基于规则的分析已完成。"
        elif use_ai and not self.ai_analyzer:
            ai_insights = "AI分析功能未启用（未配置API key）。基于规则的分析已完成。"
        
        # 6. 生成建议
        recommendations = []
        if self.ai_analyzer:
            recommendations = self.ai_analyzer.generate_recommendations(fraud_groups)
        else:
            # 简单的基于规则的建议
            high_risk_count = sum(1 for g in fraud_groups if g.risk_level == 'high')
            medium_risk_count = sum(1 for g in fraud_groups if g.risk_level == 'medium')
            
            if high_risk_count > 0:
                recommendations.append(f"🔴 紧急处理：发现{high_risk_count}个高风险团伙，建议立即人工核查")
            if medium_risk_count > 0:
                recommendations.append(f"🟡 重点关注：发现{medium_risk_count}个中风险团伙，建议加强审核")
            if not recommendations:
                recommendations.append("✅ 当前未发现高风险欺诈模式，建议继续监控")
        
        # 7. 生成报告
        report = AnalysisReport(
            report_id=str(uuid.uuid4()),
            analyze_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_applications=len(applications),
            fraud_groups=fraud_groups,
            common_patterns=common_patterns,
            statistics=statistics,
            ai_insights=ai_insights,
            recommendations=recommendations
        )
        
        return report
    
    def quick_check(self, application: Dict[str, Any]) -> Dict[str, Any]:
        """
        快速检查单个申请
        
        Args:
            application: 单个申请数据
            
        Returns:
            风险评估结果
        """
        if self.ai_analyzer:
            return self.ai_analyzer.quick_risk_assessment(application)
        else:
            # 简单的基于规则的快速检查
            risk_score = 0
            risk_factors = []
            
            if application.get('activation_duration'):
                duration = float(application['activation_duration'])
                if duration < 5:
                    risk_score += 20
                    risk_factors.append("异常快速开卡")
            
            if risk_score >= 70:
                risk_level = 'high'
                recommendation = "建议拒绝或人工复核"
            elif risk_score >= 40:
                risk_level = 'medium'
                recommendation = "建议加强审核"
            else:
                risk_level = 'low'
                recommendation = "可以正常审批"
            
            return {
                'customer_id': application.get('customer_id'),
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'recommendation': recommendation
            }
    
    def batch_check(self, applications: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量快速检查
        
        Args:
            applications: 申请数据列表
            
        Returns:
            风险评估结果列表
        """
        results = []
        for app in applications:
            result = self.quick_check(app)
            results.append(result)
        
        return results
