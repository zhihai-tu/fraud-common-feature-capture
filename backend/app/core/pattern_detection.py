"""
欺诈共性特征识别模块
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Set
from collections import defaultdict
import Levenshtein
from sklearn.cluster import DBSCAN
from app.models import CommonPattern, FraudGroup


class PatternDetector:
    """共性模式检测器"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.patterns: List[CommonPattern] = []
    
    def detect_identical_features(self, columns: List[str]) -> List[CommonPattern]:
        """检测完全相同的特征"""
        patterns = []
        
        for col in columns:
            if col not in self.df.columns:
                continue
            
            # 过滤空值
            valid_data = self.df[self.df[col].notna() & (self.df[col] != '')]
            
            if len(valid_data) == 0:
                continue
            
            # 统计每个值出现的次数
            value_counts = valid_data[col].value_counts()
            
            # 找出出现2次及以上的值（可能的共性）
            duplicates = value_counts[value_counts >= 2]
            
            for value, count in duplicates.items():
                customer_ids = valid_data[valid_data[col] == value]['customer_id'].tolist()
                
                # 根据重复次数判断风险等级
                if count >= 5:
                    risk_level = 'high'
                elif count >= 3:
                    risk_level = 'medium'
                else:
                    risk_level = 'low'
                
                pattern = CommonPattern(
                    feature_name=col,
                    feature_type='identical',
                    values=[value],
                    customer_ids=customer_ids,
                    similarity_score=1.0,
                    count=int(count),
                    risk_level=risk_level,
                    description=f"{count}个客户使用完全相同的{col}: {value}"
                )
                patterns.append(pattern)
        
        return patterns
    
    def detect_similar_features(self, columns: List[str], 
                                threshold: float = 0.9) -> List[CommonPattern]:
        """检测高相似度特征（如电话号码仅相差一位）"""
        patterns = []
        
        for col in columns:
            if col not in self.df.columns:
                continue
            
            # 只对字符串类型的列进行相似度检测
            valid_data = self.df[self.df[col].notna() & (self.df[col] != '')]
            
            if len(valid_data) < 2:
                continue
            
            # 获取所有唯一值
            unique_values = valid_data[col].unique()
            
            # 两两比较找出相似值
            similar_groups = self._find_similar_groups(
                unique_values, valid_data, col, threshold
            )
            
            for group_values, customer_ids, avg_similarity in similar_groups:
                count = len(customer_ids)
                
                # 根据相似度和数量判断风险等级
                if avg_similarity > 0.95 and count >= 3:
                    risk_level = 'high'
                elif avg_similarity > 0.9 and count >= 2:
                    risk_level = 'medium'
                else:
                    risk_level = 'low'
                
                pattern = CommonPattern(
                    feature_name=col,
                    feature_type='similar',
                    values=group_values,
                    customer_ids=customer_ids,
                    similarity_score=avg_similarity,
                    count=count,
                    risk_level=risk_level,
                    description=f"{count}个客户的{col}高度相似（相似度{avg_similarity:.2%}）: {', '.join(map(str, group_values[:3]))}..."
                )
                patterns.append(pattern)
        
        return patterns
    
    def _find_similar_groups(self, unique_values: np.ndarray, 
                            valid_data: pd.DataFrame, 
                            col: str, 
                            threshold: float) -> List[Tuple[List[str], List[str], float]]:
        """找出相似值组"""
        groups = []
        processed = set()
        
        for i, val1 in enumerate(unique_values):
            if val1 in processed:
                continue
            
            similar_values = [val1]
            similarities = []
            
            for val2 in unique_values[i+1:]:
                if val2 in processed:
                    continue
                
                # 计算相似度
                similarity = self._calculate_similarity(str(val1), str(val2))
                
                if similarity >= threshold:
                    similar_values.append(val2)
                    similarities.append(similarity)
                    processed.add(val2)
            
            if len(similar_values) >= 2:
                # 获取所有相关的customer_ids
                customer_ids = valid_data[
                    valid_data[col].isin(similar_values)
                ]['customer_id'].tolist()
                
                avg_similarity = np.mean([1.0] + similarities) if similarities else 1.0
                
                groups.append((similar_values, customer_ids, avg_similarity))
                processed.add(val1)
        
        return groups
    
    @staticmethod
    def _calculate_similarity(str1: str, str2: str) -> float:
        """计算两个字符串的相似度"""
        if str1 == str2:
            return 1.0
        
        # 使用编辑距离计算相似度
        max_len = max(len(str1), len(str2))
        if max_len == 0:
            return 1.0
        
        distance = Levenshtein.distance(str1, str2)
        similarity = 1 - (distance / max_len)
        
        return similarity
    
    def detect_location_clusters(self, eps: float = 0.01, 
                                 min_samples: int = 2) -> List[CommonPattern]:
        """检测地理位置聚类"""
        patterns = []
        
        # 检查是否有经纬度数据
        if 'latitude' not in self.df.columns or 'longitude' not in self.df.columns:
            return patterns
        
        # 获取有效的坐标数据
        valid_coords = self.df[
            self.df['latitude'].notna() & self.df['longitude'].notna()
        ][['customer_id', 'latitude', 'longitude', 'location']].copy()
        
        if len(valid_coords) < min_samples:
            return patterns
        
        # DBSCAN聚类
        coords = valid_coords[['latitude', 'longitude']].values
        clustering = DBSCAN(eps=eps, min_samples=min_samples).fit(coords)
        
        valid_coords['cluster'] = clustering.labels_
        
        # 分析每个聚类
        for cluster_id in set(clustering.labels_):
            if cluster_id == -1:  # 噪声点
                continue
            
            cluster_data = valid_coords[valid_coords['cluster'] == cluster_id]
            count = len(cluster_data)
            
            if count < 2:
                continue
            
            customer_ids = cluster_data['customer_id'].tolist()
            locations = cluster_data['location'].tolist()
            
            # 计算聚类中心
            center_lat = cluster_data['latitude'].mean()
            center_lng = cluster_data['longitude'].mean()
            
            # 根据聚类大小判断风险等级
            if count >= 5:
                risk_level = 'high'
            elif count >= 3:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            pattern = CommonPattern(
                feature_name='location_cluster',
                feature_type='cluster',
                values=[f"聚类中心: ({center_lat:.4f}, {center_lng:.4f})"],
                customer_ids=customer_ids,
                similarity_score=1.0,
                count=count,
                risk_level=risk_level,
                description=f"{count}个客户在地理位置上高度聚集"
            )
            patterns.append(pattern)
        
        return patterns
    
    def detect_time_patterns(self) -> List[CommonPattern]:
        """检测时间模式异常"""
        patterns = []
        
        if 'apply_time' not in self.df.columns:
            return patterns
        
        # 异常快速申请（短时间内大量申请）
        apply_times = pd.to_datetime(self.df['apply_time'].dropna())
        
        if len(apply_times) < 2:
            return patterns
        
        # 按时间排序
        sorted_times = apply_times.sort_values()
        time_diffs = sorted_times.diff().dt.total_seconds() / 60  # 转为分钟
        
        # 找出时间间隔小于5分钟的批次
        rapid_applications = []
        current_batch = []
        
        for idx, diff in enumerate(time_diffs):
            if pd.isna(diff):
                current_batch.append(idx)
            elif diff < 5:  # 5分钟内
                if not current_batch:
                    current_batch.append(idx - 1)
                current_batch.append(idx)
            else:
                if len(current_batch) >= 2:
                    rapid_applications.append(current_batch)
                current_batch = []
        
        # 添加最后一批
        if len(current_batch) >= 2:
            rapid_applications.append(current_batch)
        
        # 创建模式对象
        for batch in rapid_applications:
            customer_ids = self.df.iloc[batch]['customer_id'].tolist()
            count = len(customer_ids)
            
            if count >= 5:
                risk_level = 'high'
            elif count >= 3:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            pattern = CommonPattern(
                feature_name='rapid_application',
                feature_type='time_pattern',
                values=[f"短时间内{count}次申请"],
                customer_ids=customer_ids,
                similarity_score=1.0,
                count=count,
                risk_level=risk_level,
                description=f"{count}个客户在5分钟内连续申请"
            )
            patterns.append(pattern)
        
        # 检测异常快速开卡
        if 'activation_duration' in self.df.columns:
            fast_activation = self.df[self.df['activation_duration'] < 5]
            
            if len(fast_activation) >= 2:
                customer_ids = fast_activation['customer_id'].tolist()
                count = len(customer_ids)
                
                pattern = CommonPattern(
                    feature_name='fast_activation',
                    feature_type='time_pattern',
                    values=[f"平均{fast_activation['activation_duration'].mean():.1f}分钟开卡"],
                    customer_ids=customer_ids,
                    similarity_score=1.0,
                    count=count,
                    risk_level='medium',
                    description=f"{count}个客户异常快速开卡（<5分钟）"
                )
                patterns.append(pattern)
        
        return patterns
    
    def detect_all_patterns(self) -> List[CommonPattern]:
        """检测所有共性特征"""
        all_patterns = []
        
        # 1. 完全相同特征
        identical_cols = ['device_id', 'ip_address', 'company_phone_clean', 
                         'company_name', 'email']
        all_patterns.extend(self.detect_identical_features(identical_cols))
        
        # 2. 高相似度特征
        similar_cols = ['phone_clean', 'company_phone_clean', 'name', 'address']
        all_patterns.extend(self.detect_similar_features(similar_cols, threshold=0.85))
        
        # 3. 地理位置聚类
        all_patterns.extend(self.detect_location_clusters())
        
        # 4. 时间模式
        all_patterns.extend(self.detect_time_patterns())
        
        self.patterns = all_patterns
        return all_patterns


class FraudGroupAnalyzer:
    """欺诈团伙分析器"""
    
    def __init__(self, df: pd.DataFrame, patterns: List[CommonPattern]):
        self.df = df
        self.patterns = patterns
    
    def identify_fraud_groups(self) -> List[FraudGroup]:
        """识别欺诈团伙"""
        # 构建客户关联图
        customer_relations = defaultdict(set)
        pattern_map = defaultdict(list)
        
        # 根据共性特征建立客户关联
        for pattern in self.patterns:
            customer_ids = pattern.customer_ids
            
            # 记录每个客户相关的模式
            for cid in customer_ids:
                pattern_map[cid].append(pattern)
            
            # 建立客户之间的关联
            for i, cid1 in enumerate(customer_ids):
                for cid2 in customer_ids[i+1:]:
                    customer_relations[cid1].add(cid2)
                    customer_relations[cid2].add(cid1)
        
        # 使用并查集找出连通分量（团伙）
        groups = self._find_connected_components(customer_relations)
        
        # 为每个团伙计算风险分数和特征
        fraud_groups = []
        for group_id, customer_ids in enumerate(groups):
            if len(customer_ids) < 2:
                continue
            
            # 获取该团伙的所有共性特征
            group_patterns = self._get_group_patterns(customer_ids, pattern_map)
            
            # 计算风险分数
            risk_score = self._calculate_risk_score(group_patterns, len(customer_ids))
            
            # 确定风险等级
            if risk_score >= 80:
                risk_level = 'high'
            elif risk_score >= 50:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            # 提取特征描述
            characteristics = self._extract_characteristics(group_patterns)
            
            # 生成处置建议
            recommendation = self._generate_recommendation(risk_level, characteristics)
            
            fraud_group = FraudGroup(
                group_id=f"GROUP_{group_id + 1:03d}",
                customer_ids=list(customer_ids),
                common_patterns=group_patterns,
                risk_score=risk_score,
                risk_level=risk_level,
                characteristics=characteristics,
                recommendation=recommendation
            )
            fraud_groups.append(fraud_group)
        
        # 按风险分数排序
        fraud_groups.sort(key=lambda x: x.risk_score, reverse=True)
        
        return fraud_groups
    
    @staticmethod
    def _find_connected_components(relations: Dict[str, Set[str]]) -> List[Set[str]]:
        """找出所有连通分量（使用DFS）"""
        visited = set()
        components = []
        
        def dfs(node: str, component: Set[str]):
            visited.add(node)
            component.add(node)
            for neighbor in relations.get(node, set()):
                if neighbor not in visited:
                    dfs(neighbor, component)
        
        for node in relations.keys():
            if node not in visited:
                component = set()
                dfs(node, component)
                components.append(component)
        
        return components
    
    @staticmethod
    def _get_group_patterns(customer_ids: Set[str], 
                           pattern_map: Dict[str, List[CommonPattern]]) -> List[CommonPattern]:
        """获取团伙的共性特征"""
        pattern_set = set()
        patterns = []
        
        for cid in customer_ids:
            for pattern in pattern_map.get(cid, []):
                # 使用特征名称和类型作为唯一标识
                pattern_key = f"{pattern.feature_name}_{pattern.feature_type}_{hash(tuple(pattern.values))}"
                if pattern_key not in pattern_set:
                    pattern_set.add(pattern_key)
                    patterns.append(pattern)
        
        return patterns
    
    @staticmethod
    def _calculate_risk_score(patterns: List[CommonPattern], 
                             group_size: int) -> float:
        """计算风险分数"""
        score = 0.0
        
        # 基础分数（团伙规模）
        score += min(group_size * 10, 40)
        
        # 共性特征数量
        score += min(len(patterns) * 5, 30)
        
        # 高风险特征权重
        for pattern in patterns:
            if pattern.risk_level == 'high':
                score += 10
            elif pattern.risk_level == 'medium':
                score += 5
            
            # 特定特征加权
            if pattern.feature_name in ['device_id', 'ip_address']:
                score += 5
            
            if pattern.feature_type == 'identical':
                score += 3
        
        return min(score, 100)
    
    @staticmethod
    def _extract_characteristics(patterns: List[CommonPattern]) -> List[str]:
        """提取特征描述"""
        characteristics = []
        
        feature_types = defaultdict(int)
        for pattern in patterns:
            feature_types[pattern.feature_name] += 1
        
        # 生成特征描述
        if feature_types.get('device_id', 0) > 0:
            characteristics.append("共享设备ID")
        
        if feature_types.get('ip_address', 0) > 0:
            characteristics.append("相同IP地址")
        
        if feature_types.get('company_phone_clean', 0) > 0:
            characteristics.append("单位电话相同或相似")
        
        if feature_types.get('location_cluster', 0) > 0:
            characteristics.append("地理位置聚集")
        
        if any(p.feature_type == 'time_pattern' for p in patterns):
            characteristics.append("异常时间模式")
        
        if feature_types.get('phone_clean', 0) > 0:
            characteristics.append("手机号码高度相似")
        
        return characteristics if characteristics else ["存在多项共性特征"]
    
    @staticmethod
    def _generate_recommendation(risk_level: str, 
                                characteristics: List[str]) -> str:
        """生成处置建议"""
        if risk_level == 'high':
            return "建议立即人工核查，暂停审批流程，进行深度尽职调查"
        elif risk_level == 'medium':
            return "建议加强审核，重点关注共性特征，必要时进行电话回访"
        else:
            return "建议常规审核，关注后续用卡行为"
