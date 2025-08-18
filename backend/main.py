"""
智慧英语学习伙伴后端API服务
提供AI驱动的学习推荐、内容生成、评估分析等核心功能
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, List, Optional, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import uvicorn

from ai_engine.core.tutor_engine import DynamicAITutorCore, LearningRecommendation, AdaptiveStrategy
from ai_engine.core.models import UserProfile, LearningSession, ContentItem, AssessmentResult

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 安全认证
security = HTTPBearer()

# 全局AI引擎实例
ai_tutor: Optional[DynamicAITutorCore] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global ai_tutor
    
    # 启动时初始化AI引擎
    logger.info("正在初始化AI学习引擎...")
    ai_tutor = DynamicAITutorCore()
    logger.info("AI学习引擎初始化完成")
    
    yield
    
    # 关闭时清理资源
    logger.info("正在关闭AI学习引擎...")
    ai_tutor = None
    logger.info("AI学习引擎已关闭")


# 创建FastAPI应用
app = FastAPI(
    title="智慧英语学习伙伴API",
    description="AI驱动的个性化英语学习系统",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic模型定义
class UserRegistrationRequest(BaseModel):
    """用户注册请求"""
    user_id: str = Field(..., description="用户ID")
    learning_goals: List[str] = Field(..., description="学习目标")
    learning_style: str = Field(default="mixed", description="学习风格")
    age_group: Optional[str] = Field(None, description="年龄组")
    education_level: Optional[str] = Field(None, description="教育水平")
    native_language: Optional[str] = Field(None, description="母语")
    interests: List[str] = Field(default_factory=list, description="兴趣领域")


class LearningRecommendationRequest(BaseModel):
    """学习推荐请求"""
    session_context: Dict = Field(default_factory=dict, description="会话上下文")
    preferred_duration: Optional[int] = Field(None, description="期望学习时长(分钟)")
    focus_areas: Optional[List[str]] = Field(None, description="重点学习领域")


class SessionFeedbackRequest(BaseModel):
    """会话反馈请求"""
    session_id: str = Field(..., description="会话ID")
    engagement: float = Field(..., ge=0.0, le=1.0, description="参与度评分")
    difficulty_perception: float = Field(..., ge=0.0, le=1.0, description="难度感知")
    effectiveness: float = Field(..., ge=0.0, le=1.0, description="学习效果")
    feedback_notes: Optional[str] = Field(None, description="反馈备注")


class AssessmentSubmissionRequest(BaseModel):
    """评估提交请求"""
    assessment_type: str = Field(..., description="评估类型")
    answers: Dict[str, Any] = Field(..., description="答案数据")
    time_taken: int = Field(..., description="用时(秒)")


class ContentInteractionRequest(BaseModel):
    """内容交互请求"""
    content_id: str = Field(..., description="内容ID")
    interaction_type: str = Field(..., description="交互类型")
    interaction_data: Dict[str, Any] = Field(..., description="交互数据")


# 依赖注入
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """获取当前用户ID"""
    # 简化实现，实际应该验证JWT token
    return credentials.credentials


async def get_ai_tutor() -> DynamicAITutorCore:
    """获取AI导师实例"""
    if ai_tutor is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI学习引擎未初始化"
        )
    return ai_tutor


# API路由
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "智慧英语学习伙伴API服务",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "ai_engine": "initialized" if ai_tutor is not None else "not_initialized"
    }


@app.post("/api/users/register", response_model=UserProfile)
async def register_user(
    request: UserRegistrationRequest,
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """用户注册和学习档案初始化"""
    try:
        initial_data = {
            "goals": request.learning_goals,
            "learning_style": request.learning_style,
            "background": {
                "age_group": request.age_group,
                "education_level": request.education_level,
                "native_language": request.native_language
            },
            "interests": request.interests
        }
        
        profile = await tutor.initialize_user_profile(request.user_id, initial_data)
        
        logger.info(f"用户 {request.user_id} 注册成功")
        return profile
        
    except Exception as e:
        logger.error(f"用户注册失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"用户注册失败: {str(e)}"
        )


@app.get("/api/users/{user_id}/profile", response_model=UserProfile)
async def get_user_profile(
    user_id: str,
    current_user: str = Depends(get_current_user),
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """获取用户学习档案"""
    try:
        # 这里应该从数据库获取用户档案
        # 简化实现，返回模拟数据
        profile = UserProfile(
            user_id=user_id,
            current_level=0.5,
            learning_goals=["improve_vocabulary", "enhance_grammar"],
            preferred_style="mixed",
            created_at=datetime.now()
        )
        
        return profile
        
    except Exception as e:
        logger.error(f"获取用户档案失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户档案失败: {str(e)}"
        )


@app.post("/api/learning/recommendations", response_model=LearningRecommendation)
async def get_learning_recommendations(
    request: LearningRecommendationRequest,
    current_user: str = Depends(get_current_user),
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """获取个性化学习推荐"""
    try:
        # 构建会话上下文
        session_context = {
            "user_id": current_user,
            "preferred_duration": request.preferred_duration,
            "focus_areas": request.focus_areas,
            **request.session_context
        }
        
        recommendation = await tutor.generate_learning_recommendation(
            current_user, session_context
        )
        
        logger.info(f"为用户 {current_user} 生成学习推荐")
        return recommendation
        
    except Exception as e:
        logger.error(f"生成学习推荐失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成学习推荐失败: {str(e)}"
        )


@app.post("/api/learning/adaptive-strategy", response_model=AdaptiveStrategy)
async def get_adaptive_strategy(
    request: SessionFeedbackRequest,
    current_user: str = Depends(get_current_user),
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """获取自适应教学策略"""
    try:
        session_feedback = {
            "engagement": request.engagement,
            "difficulty_perception": request.difficulty_perception,
            "effectiveness": request.effectiveness,
            "notes": request.feedback_notes
        }
        
        strategy = await tutor.generate_adaptive_strategy(
            current_user, session_feedback
        )
        
        logger.info(f"为用户 {current_user} 生成自适应策略")
        return strategy
        
    except Exception as e:
        logger.error(f"生成自适应策略失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成自适应策略失败: {str(e)}"
        )


@app.post("/api/assessment/submit", response_model=AssessmentResult)
async def submit_assessment(
    request: AssessmentSubmissionRequest,
    current_user: str = Depends(get_current_user),
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """提交评估结果"""
    try:
        # 这里应该调用评估引擎处理答案
        # 简化实现，返回模拟评估结果
        assessment_result = AssessmentResult(
            assessment_id=f"assessment_{datetime.now().timestamp()}",
            user_id=current_user,
            assessment_type=request.assessment_type,
            timestamp=datetime.now(),
            overall_score=0.75,
            skill_scores={
                "vocabulary": 0.8,
                "grammar": 0.7,
                "reading": 0.75
            },
            strengths=["词汇掌握良好", "语法基础扎实"],
            weaknesses=["阅读理解需要提高", "听力技能有待加强"],
            recommendations=["多进行阅读练习", "加强听力训练"]
        )
        
        # 更新用户学习状态
        await tutor.update_user_learning_state(current_user, {
            "assessment_result": assessment_result,
            "time_taken": request.time_taken
        })
        
        logger.info(f"用户 {current_user} 完成评估")
        return assessment_result
        
    except Exception as e:
        logger.error(f"提交评估失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"提交评估失败: {str(e)}"
        )


@app.post("/api/content/{content_id}/interact")
async def interact_with_content(
    content_id: str,
    request: ContentInteractionRequest,
    current_user: str = Depends(get_current_user),
    tutor: DynamicAITutorCore = Depends(get_ai_tutor)
):
    """与学习内容交互"""
    try:
        # 处理内容交互
        interaction_result = {
            "content_id": content_id,
            "user_id": current_user,
            "interaction_type": request.interaction_type,
            "timestamp": datetime.now(),
            "data": request.interaction_data
        }
        
        # 更新用户学习状态
        await tutor.update_user_learning_state(current_user, {
            "content_interaction": interaction_result
        })
        
        logger.info(f"用户 {current_user} 与内容 {content_id} 交互")
        return {
            "message": "交互记录成功",
            "interaction_id": f"interaction_{datetime.now().timestamp()}"
        }
        
    except Exception as e:
        logger.error(f"内容交互失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"内容交互失败: {str(e)}"
        )


@app.get("/api/analytics/{user_id}/progress")
async def get_learning_progress(
    user_id: str,
    time_period: str = "weekly",
    current_user: str = Depends(get_current_user)
):
    """获取学习进度分析"""
    try:
        # 这里应该从数据库获取学习分析数据
        # 简化实现，返回模拟数据
        progress_data = {
            "user_id": user_id,
            "time_period": time_period,
            "total_study_time": 120,  # 分钟
            "sessions_completed": 8,
            "average_accuracy": 0.75,
            "skill_progress": {
                "vocabulary": 0.8,
                "grammar": 0.7,
                "reading": 0.75,
                "listening": 0.6,
                "speaking": 0.65,
                "writing": 0.7
            },
            "recent_achievements": [
                "完成初级词汇学习",
                "掌握基础语法规则",
                "提高阅读理解能力"
            ],
            "next_goals": [
                "学习中级词汇",
                "练习复杂语法结构",
                "提高听力理解"
            ]
        }
        
        return progress_data
        
    except Exception as e:
        logger.error(f"获取学习进度失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取学习进度失败: {str(e)}"
        )


@app.get("/api/content/generated/{user_id}")
async def get_generated_content(
    user_id: str,
    content_type: Optional[str] = None,
    limit: int = 10,
    current_user: str = Depends(get_current_user)
):
    """获取AI生成的学习内容"""
    try:
        # 这里应该从数据库获取AI生成的内容
        # 简化实现，返回模拟数据
        generated_content = [
            {
                "content_id": f"generated_{i}",
                "title": f"AI生成内容 {i}",
                "content_type": content_type or "vocabulary",
                "difficulty": "intermediate",
                "estimated_duration": 10,
                "created_at": datetime.now().isoformat()
            }
            for i in range(1, min(limit + 1, 6))
        ]
        
        return {
            "user_id": user_id,
            "content": generated_content,
            "total_count": len(generated_content)
        }
        
    except Exception as e:
        logger.error(f"获取生成内容失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取生成内容失败: {str(e)}"
        )


# 错误处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    logger.error(f"未处理的异常: {str(exc)}")
    return {
        "error": "服务器内部错误",
        "detail": str(exc),
        "status_code": 500
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )