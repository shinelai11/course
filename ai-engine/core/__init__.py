"""
AI引擎核心模块
提供智慧英语学习伙伴的核心AI功能
"""

from .tutor_engine import DynamicAITutorCore, LearningRecommendation, AdaptiveStrategy
from .models import (
    UserProfile, LearningSession, ContentItem, KnowledgeNode,
    UserKnowledgeState, LearningPattern, AssessmentResult,
    AdaptiveLearningPath, LearningAnalytics
)
from .content_generator import ContentGenerator

__all__ = [
    'DynamicAITutorCore',
    'LearningRecommendation', 
    'AdaptiveStrategy',
    'UserProfile',
    'LearningSession',
    'ContentItem',
    'KnowledgeNode',
    'UserKnowledgeState',
    'LearningPattern',
    'AssessmentResult',
    'AdaptiveLearningPath',
    'LearningAnalytics',
    'ContentGenerator'
]