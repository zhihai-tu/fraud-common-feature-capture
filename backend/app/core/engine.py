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
        self.ai_analyzer = AIAnalyzer(openai_api_key, openai_base_url)
    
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
        if use_ai:
            try:
                ai_insights = self.ai_analyzer.analyze_patterns(
                    common_patterns,
                    fraud_groups,
                    statistics
                )
            except Exception as e:
                ai_insights = f"AI分析遇到错误: {str(e)}\n\n基于规则的分析已完成。"
        
        # 6. 生成建议
        recommendations = self.ai_analyzer.generate_recommendations(fraud_groups)
        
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
        return self.ai_analyzer.quick_risk_assessment(application)
    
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
