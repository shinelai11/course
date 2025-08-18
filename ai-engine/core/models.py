"""
AI引擎核心数据模型
定义用户档案、学习会话、内容项等核心数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class LearningStyle(Enum):
    """学习风格枚举"""
    VISUAL = "visual"
    AUDITORY = "auditory"
    KINESTHETIC = "kinesthetic"
    MIXED = "mixed"


class ContentType(Enum):
    """内容类型枚举"""
    VOCABULARY = "vocabulary"
    GRAMMAR = "grammar"
    READING = "reading"
    LISTENING = "listening"
    SPEAKING = "speaking"
    WRITING = "writing"
    QUIZ = "quiz"
    EXERCISE = "exercise"
    GAME = "game"


class DifficultyLevel(Enum):
    """难度级别枚举"""
    BEGINNER = "beginner"
    ELEMENTARY = "elementary"
    INTERMEDIATE = "intermediate"
    UPPER_INTERMEDIATE = "upper_intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class UserProfile:
    """用户学习档案"""
    user_id: str
    current_level: float  # 0.0-1.0
    learning_goals: List[str]
    preferred_style: str
    created_at: datetime
    updated_at: datetime = field(default_factory=datetime.now)
    
    # 扩展信息
    age_group: Optional[str] = None
    education_level: Optional[str] = None
    native_language: Optional[str] = None
    target_language: str = "English"
    
    # 学习偏好
    preferred_content_types: List[str] = field(default_factory=list)
    preferred_difficulty: Optional[str] = None
    study_time_preference: Optional[str] = None  # "morning", "afternoon", "evening"
    
    # 学习统计
    total_study_time: int = 0  # 分钟
    total_sessions: int = 0
    current_streak: int = 0
    longest_streak: int = 0


@dataclass
class LearningSession:
    """学习会话"""
    session_id: str
    user_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[int] = None  # 分钟
    
    # 会话内容
    content_items: List[str] = field(default_factory=list)  # 内容项ID列表
    learning_path: List[str] = field(default_factory=list)
    
    # 学习效果
    completion_rate: float = 0.0  # 0.0-1.0
    accuracy_rate: float = 0.0    # 0.0-1.0
    engagement_score: float = 0.0 # 0.0-1.0
    
    # 用户反馈
    difficulty_perception: Optional[float] = None  # 0.0-1.0
    satisfaction_score: Optional[float] = None     # 0.0-1.0
    feedback_notes: Optional[str] = None
    
    # 学习成果
    learned_concepts: List[str] = field(default_factory=list)
    mastered_skills: List[str] = field(default_factory=list)
    areas_for_improvement: List[str] = field(default_factory=list)


@dataclass
class ContentItem:
    """学习内容项"""
    content_id: str
    content_type: ContentType
    title: str
    description: str
    difficulty_level: DifficultyLevel
    
    # 内容数据
    content_data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # 学习目标
    learning_objectives: List[str] = field(default_factory=list)
    target_skills: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    
    # 统计信息
    estimated_duration: int = 5  # 分钟
    popularity_score: float = 0.0
    effectiveness_score: float = 0.0
    
    # 生成信息
    is_ai_generated: bool = False
    generation_prompt: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class KnowledgeNode:
    """知识图谱节点"""
    concept_id: str
    concept_name: str
    concept_type: str  # "vocabulary", "grammar", "skill", etc.
    
    # 知识属性
    difficulty_level: float = 0.5
    importance_score: float = 0.5
    mastery_threshold: float = 0.8
    
    # 关联信息
    related_concepts: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    next_concepts: List[str] = field(default_factory=list)
    
    # 学习数据
    learning_materials: List[str] = field(default_factory=list)
    practice_exercises: List[str] = field(default_factory=list)
    assessment_items: List[str] = field(default_factory=list)


@dataclass
class UserKnowledgeState:
    """用户知识状态"""
    user_id: str
    concept_id: str
    
    # 掌握程度
    mastery_level: float = 0.0  # 0.0-1.0
    confidence_level: float = 0.0  # 0.0-1.0
    
    # 学习历史
    first_encountered: Optional[datetime] = None
    last_practiced: Optional[datetime] = None
    practice_count: int = 0
    
    # 学习轨迹
    learning_sessions: List[str] = field(default_factory=list)
    correct_attempts: int = 0
    total_attempts: int = 0
    
    # 遗忘曲线
    forgetting_curve_data: List[Dict[str, Any]] = field(default_factory=list)
    next_review_time: Optional[datetime] = None


@dataclass
class LearningPattern:
    """学习模式分析结果"""
    user_id: str
    
    # 学习行为模式
    preferred_learning_time: Optional[str] = None
    average_session_duration: float = 0.0
    session_frequency: float = 0.0  # 每周会话数
    
    # 学习偏好
    preferred_content_types: List[str] = field(default_factory=list)
    preferred_difficulty_range: tuple = (0.3, 0.7)
    engagement_factors: List[str] = field(default_factory=list)
    
    # 学习效果模式
    learning_speed: float = 1.0  # 相对于平均水平的倍数
    retention_rate: float = 0.0
    error_patterns: Dict[str, int] = field(default_factory=dict)
    
    # 动机和坚持性
    motivation_level: float = 0.5
    consistency_score: float = 0.0
    challenge_preference: float = 0.5  # 0.0=喜欢简单, 1.0=喜欢挑战
    
    # 社交学习偏好
    prefers_collaboration: bool = False
    enjoys_competition: bool = False
    needs_social_validation: bool = False


@dataclass
class AssessmentResult:
    """评估结果"""
    assessment_id: str
    user_id: str
    assessment_type: str
    timestamp: datetime
    
    # 评估分数
    overall_score: float = 0.0
    skill_scores: Dict[str, float] = field(default_factory=dict)
    confidence_intervals: Dict[str, tuple] = field(default_factory=dict)
    
    # 详细分析
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # 自适应信息
    next_difficulty_level: Optional[float] = None
    suggested_focus_areas: List[str] = field(default_factory=list)
    estimated_improvement_time: Optional[int] = None  # 天


@dataclass
class AdaptiveLearningPath:
    """自适应学习路径"""
    path_id: str
    user_id: str
    created_at: datetime
    
    # 路径信息
    target_goals: List[str] = field(default_factory=list)
    estimated_duration: int = 0  # 天
    current_progress: float = 0.0
    
    # 路径节点
    path_nodes: List[Dict[str, Any]] = field(default_factory=list)
    current_node_index: int = 0
    
    # 自适应调整
    difficulty_adjustments: List[Dict[str, Any]] = field(default_factory=list)
    content_adaptations: List[Dict[str, Any]] = field(default_factory=list)
    
    # 完成状态
    is_completed: bool = False
    completion_date: Optional[datetime] = None
    final_assessment: Optional[AssessmentResult] = None


@dataclass
class LearningAnalytics:
    """学习分析数据"""
    user_id: str
    time_period: str  # "daily", "weekly", "monthly"
    start_date: datetime
    end_date: datetime
    
    # 学习活动统计
    total_sessions: int = 0
    total_study_time: int = 0  # 分钟
    average_session_duration: float = 0.0
    session_frequency: float = 0.0
    
    # 学习效果统计
    average_accuracy: float = 0.0
    average_engagement: float = 0.0
    completion_rate: float = 0.0
    
    # 技能进步
    skill_progress: Dict[str, float] = field(default_factory=dict)
    knowledge_gaps: List[str] = field(default_factory=list)
    mastered_concepts: List[str] = field(default_factory=list)
    
    # 学习模式
    peak_learning_hours: List[int] = field(default_factory=list)
    preferred_content_distribution: Dict[str, float] = field(default_factory=dict)
    difficulty_preference_trend: List[float] = field(default_factory=list)
    
    # 预测分析
    predicted_next_level: Optional[float] = None
    estimated_goal_achievement_date: Optional[datetime] = None
    risk_factors: List[str] = field(default_factory=list)