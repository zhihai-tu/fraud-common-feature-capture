"""
数据模型定义
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List, Dict, Any


@dataclass
class Application:
    """申请信息模型"""
    customer_id: str
    name: str
    phone: str
    id_card: Optional[str] = None
    company_phone: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    device_id: Optional[str] = None
    ip_address: Optional[str] = None
    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    apply_time: Optional[str] = None
    activate_time: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CommonPattern:
    """共性特征模型"""
    feature_name: str
    feature_type: str  # 'identical', 'similar', 'cluster'
    values: List[Any]
    customer_ids: List[str]
    similarity_score: float
    count: int
    risk_level: str  # 'high', 'medium', 'low'
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class FraudGroup:
    """欺诈团伙模型"""
    group_id: str
    customer_ids: List[str]
    common_patterns: List[CommonPattern]
    risk_score: float
    risk_level: str
    characteristics: List[str]
    recommendation: str
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['common_patterns'] = [p.to_dict() if hasattr(p, 'to_dict') else p 
                                   for p in self.common_patterns]
        return data


@dataclass
class AnalysisReport:
    """分析报告模型"""
    report_id: str
    analyze_time: str
    total_applications: int
    fraud_groups: List[FraudGroup]
    common_patterns: List[CommonPattern]
    statistics: Dict[str, Any]
    ai_insights: str
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['fraud_groups'] = [g.to_dict() if hasattr(g, 'to_dict') else g 
                               for g in self.fraud_groups]
        data['common_patterns'] = [p.to_dict() if hasattr(p, 'to_dict') else p 
                                  for p in self.common_patterns]
        return data
