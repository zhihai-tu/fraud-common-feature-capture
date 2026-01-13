"""
数据预处理和特征工程模块
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from datetime import datetime
import re


class DataPreprocessor:
    """数据预处理器"""
    
    def __init__(self):
        self.df = None
        
    def load_data(self, applications: List[Dict[str, Any]]) -> pd.DataFrame:
        """加载并预处理数据"""
        self.df = pd.DataFrame(applications)
        
        # 标准化处理
        self._standardize_phone()
        self._standardize_time()
        self._extract_location_features()
        
        return self.df
    
    def _standardize_phone(self):
        """标准化电话号码"""
        if 'phone' in self.df.columns:
            self.df['phone_clean'] = self.df['phone'].apply(self._clean_phone)
        
        if 'company_phone' in self.df.columns:
            self.df['company_phone_clean'] = self.df['company_phone'].apply(self._clean_phone)
    
    @staticmethod
    def _clean_phone(phone: str) -> str:
        """清洗电话号码，只保留数字"""
        if pd.isna(phone) or phone is None:
            return ""
        return re.sub(r'\D', '', str(phone))
    
    def _standardize_time(self):
        """标准化时间格式"""
        for col in ['apply_time', 'activate_time']:
            if col in self.df.columns:
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
        
        # 计算时间差（开卡速度）
        if 'apply_time' in self.df.columns and 'activate_time' in self.df.columns:
            self.df['activation_duration'] = (
                self.df['activate_time'] - self.df['apply_time']
            ).dt.total_seconds() / 60  # 转为分钟
    
    def _extract_location_features(self):
        """提取位置特征"""
        if 'location' in self.df.columns:
            # 提取省份
            self.df['province'] = self.df['location'].apply(self._extract_province)
            
            # 提取城市
            self.df['city'] = self.df['location'].apply(self._extract_city)
    
    @staticmethod
    def _extract_province(location: str) -> str:
        """从地址中提取省份"""
        if pd.isna(location) or not location:
            return ""
        
        # 常见省份模式
        province_pattern = r'(北京|天津|上海|重庆|河北|山西|辽宁|吉林|黑龙江|江苏|浙江|安徽|福建|江西|山东|河南|湖北|湖南|广东|海南|四川|贵州|云南|陕西|甘肃|青海|台湾|内蒙古|广西|西藏|宁夏|新疆|香港|澳门)'
        match = re.search(province_pattern, location)
        return match.group(1) if match else ""
    
    @staticmethod
    def _extract_city(location: str) -> str:
        """从地址中提取城市"""
        if pd.isna(location) or not location:
            return ""
        
        # 提取市级单位
        city_pattern = r'([\u4e00-\u9fa5]+市)'
        match = re.search(city_pattern, location)
        return match.group(1) if match else ""
    
    def get_feature_columns(self) -> Dict[str, List[str]]:
        """获取可用于分析的特征列"""
        return {
            'identity': ['customer_id', 'name', 'phone_clean', 'id_card'],
            'contact': ['phone_clean', 'company_phone_clean', 'email', 'company_name'],
            'device': ['device_id', 'ip_address'],
            'location': ['location', 'province', 'city', 'latitude', 'longitude'],
            'time': ['apply_time', 'activate_time', 'activation_duration'],
            'address': ['address']
        }


class FeatureExtractor:
    """特征提取器"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
    
    def extract_time_features(self) -> Dict[str, Any]:
        """提取时间相关特征"""
        features = {}
        
        if 'apply_time' in self.df.columns:
            # 申请时间分布
            self.df['apply_hour'] = pd.to_datetime(self.df['apply_time']).dt.hour
            self.df['apply_weekday'] = pd.to_datetime(self.df['apply_time']).dt.weekday
            
            # 统计特征
            features['hour_distribution'] = self.df['apply_hour'].value_counts().to_dict()
            features['weekday_distribution'] = self.df['apply_weekday'].value_counts().to_dict()
        
        if 'activation_duration' in self.df.columns:
            # 开卡速度统计
            features['avg_activation_minutes'] = float(self.df['activation_duration'].mean())
            features['min_activation_minutes'] = float(self.df['activation_duration'].min())
            features['max_activation_minutes'] = float(self.df['activation_duration'].max())
            
            # 识别异常快速开卡（小于5分钟）
            features['fast_activation_count'] = int((self.df['activation_duration'] < 5).sum())
        
        return features
    
    def extract_location_features(self) -> Dict[str, Any]:
        """提取位置相关特征"""
        features = {}
        
        if 'province' in self.df.columns:
            features['province_distribution'] = self.df['province'].value_counts().to_dict()
        
        if 'city' in self.df.columns:
            features['city_distribution'] = self.df['city'].value_counts().to_dict()
        
        # 地理位置聚集度
        if 'latitude' in self.df.columns and 'longitude' in self.df.columns:
            valid_coords = self.df[['latitude', 'longitude']].dropna()
            if len(valid_coords) > 0:
                features['location_variance'] = {
                    'lat_variance': float(valid_coords['latitude'].var()),
                    'lng_variance': float(valid_coords['longitude'].var())
                }
        
        return features
    
    def extract_device_features(self) -> Dict[str, Any]:
        """提取设备相关特征"""
        features = {}
        
        if 'device_id' in self.df.columns:
            # 设备重复使用情况
            device_counts = self.df['device_id'].value_counts()
            features['unique_devices'] = len(device_counts)
            features['reused_devices'] = int((device_counts > 1).sum())
            features['max_device_usage'] = int(device_counts.max())
        
        if 'ip_address' in self.df.columns:
            # IP地址重复情况
            ip_counts = self.df['ip_address'].value_counts()
            features['unique_ips'] = len(ip_counts)
            features['reused_ips'] = int((ip_counts > 1).sum())
        
        return features
    
    def extract_all_features(self) -> Dict[str, Any]:
        """提取所有特征"""
        return {
            'time_features': self.extract_time_features(),
            'location_features': self.extract_location_features(),
            'device_features': self.extract_device_features()
        }
