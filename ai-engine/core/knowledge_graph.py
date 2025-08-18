"""
知识图谱模块
管理用户的知识状态、概念关联和学习路径
"""

import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from .models import KnowledgeNode, UserKnowledgeState, UserProfile

logger = logging.getLogger(__name__)


class KnowledgeGraph:
    """
    知识图谱管理器
    
    实现：
    1. 用户知识状态管理
    2. 概念关联和依赖关系
    3. 学习路径规划
    4. 知识掌握度评估
    """
    
    def __init__(self):
        # 知识节点缓存
        self.knowledge_nodes: Dict[str, KnowledgeNode] = {}
        
        # 用户知识状态缓存
        self.user_knowledge_states: Dict[str, Dict[str, UserKnowledgeState]] = {}
        
        # 概念关联图
        self.concept_relationships: Dict[str, List[str]] = {}
        
        # 初始化知识图谱
        self._initialize_knowledge_graph()
    
    def _initialize_knowledge_graph(self):
        """初始化知识图谱"""
        # 词汇知识节点
        vocabulary_concepts = [
            "basic_vocabulary",
            "intermediate_vocabulary", 
            "advanced_vocabulary",
            "business_vocabulary",
            "academic_vocabulary"
        ]
        
        # 语法知识节点
        grammar_concepts = [
            "basic_grammar",
            "intermediate_grammar",
            "advanced_grammar",
            "tenses",
            "conditionals",
            "passive_voice"
        ]
        
        # 技能知识节点
        skill_concepts = [
            "reading_comprehension",
            "listening_comprehension", 
            "speaking_fluency",
            "writing_skills",
            "pronunciation"
        ]
        
        # 创建知识节点
        all_concepts = vocabulary_concepts + grammar_concepts + skill_concepts
        
        for concept in all_concepts:
            self.knowledge_nodes[concept] = KnowledgeNode(
                concept_id=concept,
                concept_name=concept.replace('_', ' ').title(),
                concept_type=self._get_concept_type(concept),
                difficulty_level=self._get_concept_difficulty(concept),
                importance_score=self._get_concept_importance(concept)
            )
        
        # 建立概念关联
        self._build_concept_relationships()
    
    def _get_concept_type(self, concept: str) -> str:
        """获取概念类型"""
        if 'vocabulary' in concept:
            return 'vocabulary'
        elif 'grammar' in concept:
            return 'grammar'
        else:
            return 'skill'
    
    def _get_concept_difficulty(self, concept: str) -> float:
        """获取概念难度"""
        difficulty_map = {
            'basic_vocabulary': 0.2,
            'intermediate_vocabulary': 0.5,
            'advanced_vocabulary': 0.8,
            'business_vocabulary': 0.7,
            'academic_vocabulary': 0.9,
            'basic_grammar': 0.3,
            'intermediate_grammar': 0.6,
            'advanced_grammar': 0.8,
            'tenses': 0.5,
            'conditionals': 0.7,
            'passive_voice': 0.8,
            'reading_comprehension': 0.6,
            'listening_comprehension': 0.6,
            'speaking_fluency': 0.7,
            'writing_skills': 0.7,
            'pronunciation': 0.5
        }
        return difficulty_map.get(concept, 0.5)
    
    def _get_concept_importance(self, concept: str) -> float:
        """获取概念重要性"""
        importance_map = {
            'basic_vocabulary': 0.9,
            'intermediate_vocabulary': 0.8,
            'advanced_vocabulary': 0.7,
            'business_vocabulary': 0.6,
            'academic_vocabulary': 0.5,
            'basic_grammar': 0.9,
            'intermediate_grammar': 0.8,
            'advanced_grammar': 0.6,
            'tenses': 0.8,
            'conditionals': 0.7,
            'passive_voice': 0.6,
            'reading_comprehension': 0.8,
            'listening_comprehension': 0.8,
            'speaking_fluency': 0.7,
            'writing_skills': 0.7,
            'pronunciation': 0.6
        }
        return importance_map.get(concept, 0.5)
    
    def _build_concept_relationships(self):
        """建立概念关联关系"""
        # 词汇学习路径
        self.concept_relationships['basic_vocabulary'] = ['intermediate_vocabulary']
        self.concept_relationships['intermediate_vocabulary'] = ['advanced_vocabulary', 'business_vocabulary']
        self.concept_relationships['advanced_vocabulary'] = ['academic_vocabulary']
        
        # 语法学习路径
        self.concept_relationships['basic_grammar'] = ['intermediate_grammar', 'tenses']
        self.concept_relationships['intermediate_grammar'] = ['advanced_grammar', 'conditionals']
        self.concept_relationships['advanced_grammar'] = ['passive_voice']
        
        # 技能依赖关系
        self.concept_relationships['basic_vocabulary'] = ['reading_comprehension']
        self.concept_relationships['basic_grammar'] = ['writing_skills']
        self.concept_relationships['pronunciation'] = ['speaking_fluency']
    
    async def build_user_knowledge_base(self, user_id: str, profile: UserProfile):
        """构建用户知识基础"""
        if user_id not in self.user_knowledge_states:
            self.user_knowledge_states[user_id] = {}
        
        # 根据用户水平初始化知识状态
        for concept_id, node in self.knowledge_nodes.items():
            # 如果概念难度低于用户水平，设置为已掌握
            if node.difficulty_level <= profile.current_level:
                mastery_level = min(0.8, profile.current_level)
            else:
                mastery_level = 0.0
            
            self.user_knowledge_states[user_id][concept_id] = UserKnowledgeState(
                user_id=user_id,
                concept_id=concept_id,
                mastery_level=mastery_level,
                confidence_level=mastery_level * 0.8,
                first_encountered=datetime.now() if mastery_level > 0 else None,
                last_practiced=datetime.now() if mastery_level > 0 else None
            )
        
        logger.info(f"为用户 {user_id} 构建知识基础完成")
    
    async def get_user_knowledge_map(self, user_id: str) -> Dict[str, Any]:
        """获取用户知识图谱"""
        if user_id not in self.user_knowledge_states:
            return {}
        
        knowledge_map = {
            'vocabulary': {},
            'grammar': {},
            'skills': {}
        }
        
        for concept_id, state in self.user_knowledge_states[user_id].items():
            node = self.knowledge_nodes.get(concept_id)
            if node:
                concept_type = node.concept_type
                if concept_type == 'vocabulary':
                    knowledge_map['vocabulary'][concept_id] = {
                        'mastery': state.mastery_level,
                        'confidence': state.confidence_level,
                        'last_practiced': state.last_practiced
                    }
                elif concept_type == 'grammar':
                    knowledge_map['grammar'][concept_id] = {
                        'mastery': state.mastery_level,
                        'confidence': state.confidence_level,
                        'last_practiced': state.last_practiced
                    }
                else:
                    knowledge_map['skills'][concept_id] = {
                        'mastery': state.mastery_level,
                        'confidence': state.confidence_level,
                        'last_practiced': state.last_practiced
                    }
        
        return knowledge_map
    
    async def get_user_knowledge_graph(self, user_id: str) -> Dict[str, Any]:
        """获取用户知识图谱（包含关联关系）"""
        knowledge_map = await self.get_user_knowledge_map(user_id)
        
        # 添加概念关联信息
        knowledge_map['relationships'] = self.concept_relationships
        knowledge_map['nodes'] = {
            concept_id: {
                'name': node.concept_name,
                'type': node.concept_type,
                'difficulty': node.difficulty_level,
                'importance': node.importance_score
            }
            for concept_id, node in self.knowledge_nodes.items()
        }
        
        return knowledge_map
    
    async def update_user_knowledge(self, user_id: str, learned_concepts: List[str]):
        """更新用户知识状态"""
        if user_id not in self.user_knowledge_states:
            return
        
        current_time = datetime.now()
        
        for concept_id in learned_concepts:
            if concept_id in self.user_knowledge_states[user_id]:
                state = self.user_knowledge_states[user_id][concept_id]
                
                # 更新掌握度（简化实现）
                state.mastery_level = min(1.0, state.mastery_level + 0.1)
                state.confidence_level = min(1.0, state.confidence_level + 0.08)
                state.last_practiced = current_time
                state.practice_count += 1
                
                # 更新首次接触时间
                if not state.first_encountered:
                    state.first_encountered = current_time
        
        logger.info(f"更新用户 {user_id} 的知识状态")
    
    async def get_learning_gaps(self, user_id: str, target_level: float) -> Dict[str, List[str]]:
        """分析学习差距"""
        if user_id not in self.user_knowledge_states:
            return {}
        
        gaps = {
            'vocabulary': [],
            'grammar': [],
            'skills': []
        }
        
        for concept_id, state in self.user_knowledge_states[user_id].items():
            node = self.knowledge_nodes.get(concept_id)
            if node and node.difficulty_level <= target_level:
                # 如果掌握度低于阈值，加入差距列表
                if state.mastery_level < 0.7:
                    concept_type = node.concept_type
                    if concept_type == 'vocabulary':
                        gaps['vocabulary'].append(concept_id)
                    elif concept_type == 'grammar':
                        gaps['grammar'].append(concept_id)
                    else:
                        gaps['skills'].append(concept_id)
        
        return gaps
    
    async def get_next_learning_concepts(self, user_id: str, limit: int = 5) -> List[str]:
        """获取下一步学习概念"""
        if user_id not in self.user_knowledge_states:
            return []
        
        # 找到掌握度较低但难度适中的概念
        candidate_concepts = []
        
        for concept_id, state in self.user_knowledge_states[user_id].items():
            node = self.knowledge_nodes.get(concept_id)
            if node and state.mastery_level < 0.7:
                # 计算学习优先级（重要性 * (1 - 掌握度)）
                priority = node.importance_score * (1 - state.mastery_level)
                candidate_concepts.append((concept_id, priority))
        
        # 按优先级排序并返回前N个
        candidate_concepts.sort(key=lambda x: x[1], reverse=True)
        return [concept_id for concept_id, _ in candidate_concepts[:limit]]
    
    async def get_concept_prerequisites(self, concept_id: str) -> List[str]:
        """获取概念的前置要求"""
        return self.concept_relationships.get(concept_id, [])
    
    async def get_concept_dependents(self, concept_id: str) -> List[str]:
        """获取依赖该概念的其他概念"""
        dependents = []
        for concept, prerequisites in self.concept_relationships.items():
            if concept_id in prerequisites:
                dependents.append(concept)
        return dependents
    
    async def calculate_learning_path(self, user_id: str, target_concepts: List[str]) -> List[str]:
        """计算学习路径"""
        if user_id not in self.user_knowledge_states:
            return target_concepts
        
        path = []
        visited = set()
        
        def add_concept_with_prerequisites(concept_id: str):
            if concept_id in visited:
                return
            
            # 先添加前置概念
            prerequisites = self.concept_relationships.get(concept_id, [])
            for prereq in prerequisites:
                if prereq not in visited:
                    add_concept_with_prerequisites(prereq)
            
            # 检查是否已掌握
            state = self.user_knowledge_states[user_id].get(concept_id)
            if not state or state.mastery_level < 0.7:
                path.append(concept_id)
            
            visited.add(concept_id)
        
        # 为目标概念构建学习路径
        for concept_id in target_concepts:
            add_concept_with_prerequisites(concept_id)
        
        return path
    
    async def estimate_learning_time(self, user_id: str, concepts: List[str]) -> int:
        """估算学习时间（分钟）"""
        if user_id not in self.user_knowledge_states:
            return len(concepts) * 30  # 默认每个概念30分钟
        
        total_time = 0
        
        for concept_id in concepts:
            node = self.knowledge_nodes.get(concept_id)
            if node:
                # 基础时间
                base_time = 30
                
                # 根据难度调整
                difficulty_factor = 1 + node.difficulty_level
                
                # 根据当前掌握度调整
                state = self.user_knowledge_states[user_id].get(concept_id)
                if state:
                    mastery_factor = 1 - state.mastery_level
                else:
                    mastery_factor = 1.0
                
                concept_time = int(base_time * difficulty_factor * mastery_factor)
                total_time += concept_time
        
        return total_time