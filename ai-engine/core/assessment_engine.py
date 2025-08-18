"""
评估引擎
实现智能评估、诊断分析和自适应测试功能
"""

import asyncio
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import logging
import random

from .models import AssessmentResult, UserProfile, ContentItem

logger = logging.getLogger(__name__)


class AssessmentEngine:
    """
    评估引擎
    
    实现：
    1. 微瑕诊断：精确定位知识盲点
    2. 自适应测试：动态调整难度和内容
    3. 技能评估：多维度能力分析
    4. 学习建议：个性化改进方案
    """
    
    def __init__(self):
        # 评估题库
        self.assessment_bank = self._initialize_assessment_bank()
        
        # 错误模式库
        self.error_patterns = self._initialize_error_patterns()
        
        # 技能权重配置
        self.skill_weights = {
            'vocabulary': 0.25,
            'grammar': 0.25,
            'reading': 0.20,
            'listening': 0.15,
            'speaking': 0.10,
            'writing': 0.05
        }
    
    def _initialize_assessment_bank(self) -> Dict[str, List[Dict]]:
        """初始化评估题库"""
        return {
            'vocabulary': [
                {
                    'id': 'vocab_001',
                    'type': 'multiple_choice',
                    'question': 'Choose the correct meaning of "endeavor":',
                    'options': ['to try hard', 'to give up', 'to sleep', 'to eat'],
                    'correct_answer': 'to try hard',
                    'difficulty': 0.6,
                    'skill_tags': ['vocabulary', 'intermediate'],
                    'explanation': 'Endeavor means to try hard to achieve something.'
                },
                {
                    'id': 'vocab_002',
                    'type': 'fill_blank',
                    'question': 'The weather was _____ yesterday, so we stayed indoors.',
                    'options': ['sunny', 'rainy', 'cold', 'warm'],
                    'correct_answer': 'rainy',
                    'difficulty': 0.4,
                    'skill_tags': ['vocabulary', 'basic'],
                    'explanation': 'Rainy weather would make people stay indoors.'
                }
            ],
            'grammar': [
                {
                    'id': 'grammar_001',
                    'type': 'sentence_correction',
                    'question': 'Correct the sentence: "I am work every day."',
                    'options': [
                        'I am work every day.',
                        'I work every day.',
                        'I am working every day.',
                        'I works every day.'
                    ],
                    'correct_answer': 'I work every day.',
                    'difficulty': 0.5,
                    'skill_tags': ['grammar', 'present_simple'],
                    'explanation': 'Use present simple for habitual actions.'
                },
                {
                    'id': 'grammar_002',
                    'type': 'multiple_choice',
                    'question': 'Choose the correct form: "She _____ to Paris twice."',
                    'options': ['go', 'goes', 'has been', 'is going'],
                    'correct_answer': 'has been',
                    'difficulty': 0.7,
                    'skill_tags': ['grammar', 'present_perfect'],
                    'explanation': 'Use present perfect for past experiences.'
                }
            ],
            'reading': [
                {
                    'id': 'reading_001',
                    'type': 'comprehension',
                    'passage': 'Artificial Intelligence (AI) is transforming the way we live and work. From smartphones to self-driving cars, AI technology is becoming increasingly common in our daily lives.',
                    'question': 'What is the main idea of this passage?',
                    'options': [
                        'AI is expensive',
                        'AI is transforming our lives',
                        'AI is dangerous',
                        'AI is difficult to understand'
                    ],
                    'correct_answer': 'AI is transforming our lives',
                    'difficulty': 0.6,
                    'skill_tags': ['reading', 'main_idea'],
                    'explanation': 'The passage focuses on how AI is changing our lives.'
                }
            ]
        }
    
    def _initialize_error_patterns(self) -> Dict[str, Dict]:
        """初始化错误模式库"""
        return {
            'grammar': {
                'present_simple_errors': {
                    'pattern': 'am/is/are + base_verb',
                    'correct_form': 'base_verb',
                    'explanation': 'Use base form of verb for present simple',
                    'examples': ['I am work', 'She is like', 'They are live'],
                    'remediation': 'Practice present simple forms'
                },
                'article_errors': {
                    'pattern': 'wrong_article_usage',
                    'correct_form': 'appropriate_article',
                    'explanation': 'Use "a" before consonant sounds, "an" before vowel sounds',
                    'examples': ['an book', 'a apple', 'a university'],
                    'remediation': 'Study article rules and practice'
                }
            },
            'vocabulary': {
                'word_choice_errors': {
                    'pattern': 'similar_word_confusion',
                    'explanation': 'Confusing words with similar meanings',
                    'examples': ['make vs do', 'say vs tell', 'look vs see'],
                    'remediation': 'Study word collocations and usage'
                },
                'spelling_errors': {
                    'pattern': 'common_spelling_mistakes',
                    'explanation': 'Frequent spelling errors',
                    'examples': ['recieve', 'occured', 'seperate'],
                    'remediation': 'Practice spelling rules and patterns'
                }
            }
        }
    
    async def create_adaptive_assessment(
        self,
        user_id: str,
        assessment_type: str,
        user_level: float,
        focus_areas: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """创建自适应评估"""
        
        # 根据用户水平和重点领域选择题目
        questions = await self._select_adaptive_questions(
            assessment_type, user_level, focus_areas
        )
        
        # 生成评估配置
        assessment_config = {
            'assessment_id': f"assessment_{user_id}_{datetime.now().timestamp()}",
            'user_id': user_id,
            'type': assessment_type,
            'difficulty_level': user_level,
            'total_questions': len(questions),
            'estimated_duration': len(questions) * 2,  # 每题2分钟
            'questions': questions,
            'adaptive_rules': {
                'difficulty_adjustment': True,
                'question_selection': 'adaptive',
                'scoring_method': 'weighted'
            }
        }
        
        return assessment_config
    
    async def _select_adaptive_questions(
        self,
        assessment_type: str,
        user_level: float,
        focus_areas: Optional[List[str]] = None
    ) -> List[Dict]:
        """选择自适应题目"""
        
        questions = []
        
        # 确定题目类型分布
        if assessment_type == 'comprehensive':
            # 综合评估，包含所有技能
            skill_distribution = {
                'vocabulary': 0.3,
                'grammar': 0.3,
                'reading': 0.2,
                'listening': 0.1,
                'speaking': 0.05,
                'writing': 0.05
            }
        else:
            # 专项评估
            skill_distribution = {assessment_type: 1.0}
        
        # 根据重点领域调整分布
        if focus_areas:
            for skill in focus_areas:
                if skill in skill_distribution:
                    skill_distribution[skill] *= 1.5
        
        # 选择题目
        for skill, weight in skill_distribution.items():
            if skill in self.assessment_bank:
                skill_questions = self.assessment_bank[skill]
                
                # 根据用户水平筛选合适难度的题目
                suitable_questions = [
                    q for q in skill_questions
                    if abs(q['difficulty'] - user_level) <= 0.2
                ]
                
                # 如果合适题目不够，扩大范围
                if len(suitable_questions) < 3:
                    suitable_questions = skill_questions
                
                # 随机选择题目
                num_questions = max(1, int(weight * 10))
                selected_questions = random.sample(
                    suitable_questions,
                    min(num_questions, len(suitable_questions))
                )
                
                questions.extend(selected_questions)
        
        return questions
    
    async def evaluate_assessment(
        self,
        assessment_id: str,
        user_answers: Dict[str, Any],
        assessment_config: Dict[str, Any]
    ) -> AssessmentResult:
        """评估测试结果"""
        
        questions = assessment_config.get('questions', [])
        total_score = 0
        skill_scores = {}
        error_analysis = []
        
        # 计算各技能得分
        for question in questions:
            question_id = question['id']
            user_answer = user_answers.get(question_id)
            correct_answer = question['correct_answer']
            
            # 判断答案正确性
            is_correct = self._check_answer(user_answer, correct_answer)
            
            # 计算得分
            question_score = 1.0 if is_correct else 0.0
            total_score += question_score
            
            # 分析错误
            if not is_correct:
                error_info = await self._analyze_error(
                    question, user_answer, correct_answer
                )
                error_analysis.append(error_info)
            
            # 累计技能得分
            skill_tags = question.get('skill_tags', [])
            for tag in skill_tags:
                if tag not in skill_scores:
                    skill_scores[tag] = {'correct': 0, 'total': 0}
                skill_scores[tag]['total'] += 1
                if is_correct:
                    skill_scores[tag]['correct'] += 1
        
        # 计算总体得分
        overall_score = total_score / len(questions) if questions else 0
        
        # 计算技能得分
        final_skill_scores = {}
        for skill, scores in skill_scores.items():
            final_skill_scores[skill] = scores['correct'] / scores['total']
        
        # 生成诊断分析
        diagnosis = await self._generate_diagnosis(error_analysis, final_skill_scores)
        
        # 生成改进建议
        recommendations = await self._generate_recommendations(
            diagnosis, final_skill_scores, overall_score
        )
        
        return AssessmentResult(
            assessment_id=assessment_id,
            user_id=user_answers.get('user_id', ''),
            assessment_type=assessment_config.get('type', ''),
            timestamp=datetime.now(),
            overall_score=overall_score,
            skill_scores=final_skill_scores,
            strengths=diagnosis['strengths'],
            weaknesses=diagnosis['weaknesses'],
            recommendations=recommendations
        )
    
    def _check_answer(self, user_answer: Any, correct_answer: Any) -> bool:
        """检查答案正确性"""
        if isinstance(correct_answer, list):
            return user_answer in correct_answer
        else:
            return user_answer == correct_answer
    
    async def _analyze_error(
        self,
        question: Dict,
        user_answer: Any,
        correct_answer: Any
    ) -> Dict[str, Any]:
        """分析错误模式"""
        
        error_info = {
            'question_id': question['id'],
            'question_type': question['type'],
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'skill_tags': question.get('skill_tags', []),
            'difficulty': question.get('difficulty', 0.5),
            'explanation': question.get('explanation', ''),
            'error_pattern': None,
            'remediation': None
        }
        
        # 识别错误模式
        error_pattern = await self._identify_error_pattern(
            question, user_answer, correct_answer
        )
        
        if error_pattern:
            error_info['error_pattern'] = error_pattern['pattern']
            error_info['remediation'] = error_pattern['remediation']
        
        return error_info
    
    async def _identify_error_pattern(
        self,
        question: Dict,
        user_answer: Any,
        correct_answer: Any
    ) -> Optional[Dict]:
        """识别错误模式"""
        
        skill_tags = question.get('skill_tags', [])
        
        # 检查语法错误模式
        if 'grammar' in skill_tags:
            for pattern_name, pattern_info in self.error_patterns['grammar'].items():
                if self._matches_error_pattern(user_answer, pattern_info):
                    return pattern_info
        
        # 检查词汇错误模式
        if 'vocabulary' in skill_tags:
            for pattern_name, pattern_info in self.error_patterns['vocabulary'].items():
                if self._matches_error_pattern(user_answer, pattern_info):
                    return pattern_info
        
        return None
    
    def _matches_error_pattern(self, user_answer: Any, pattern_info: Dict) -> bool:
        """检查是否匹配错误模式"""
        # 简化实现，实际应该使用更复杂的模式匹配
        examples = pattern_info.get('examples', [])
        return str(user_answer).lower() in [ex.lower() for ex in examples]
    
    async def _generate_diagnosis(
        self,
        error_analysis: List[Dict],
        skill_scores: Dict[str, float]
    ) -> Dict[str, List[str]]:
        """生成诊断分析"""
        
        strengths = []
        weaknesses = []
        
        # 分析技能得分
        for skill, score in skill_scores.items():
            if score >= 0.8:
                strengths.append(f"{skill} 掌握良好")
            elif score <= 0.5:
                weaknesses.append(f"{skill} 需要加强")
        
        # 分析错误模式
        error_patterns = {}
        for error in error_analysis:
            pattern = error.get('error_pattern')
            if pattern:
                if pattern not in error_patterns:
                    error_patterns[pattern] = 0
                error_patterns[pattern] += 1
        
        # 添加错误模式到弱点
        for pattern, count in error_patterns.items():
            if count >= 2:  # 如果同一错误模式出现2次以上
                weaknesses.append(f"经常出现 {pattern} 错误")
        
        return {
            'strengths': strengths,
            'weaknesses': weaknesses
        }
    
    async def _generate_recommendations(
        self,
        diagnosis: Dict[str, List[str]],
        skill_scores: Dict[str, float],
        overall_score: float
    ) -> List[str]:
        """生成改进建议"""
        
        recommendations = []
        
        # 基于总体得分给出建议
        if overall_score < 0.6:
            recommendations.append("建议从基础内容开始复习")
        elif overall_score < 0.8:
            recommendations.append("继续练习以巩固知识")
        else:
            recommendations.append("可以尝试更高难度的内容")
        
        # 基于弱点给出具体建议
        for weakness in diagnosis['weaknesses']:
            if 'vocabulary' in weakness.lower():
                recommendations.append("多进行词汇练习和记忆")
            elif 'grammar' in weakness.lower():
                recommendations.append("重点学习语法规则和用法")
            elif 'reading' in weakness.lower():
                recommendations.append("增加阅读练习，提高理解能力")
            elif 'listening' in weakness.lower():
                recommendations.append("多听英语材料，提高听力")
            elif 'speaking' in weakness.lower():
                recommendations.append("多进行口语练习")
            elif 'writing' in weakness.lower():
                recommendations.append("多写英语文章，提高写作能力")
        
        # 基于错误模式给出建议
        if any('present_simple' in weakness for weakness in diagnosis['weaknesses']):
            recommendations.append("重点练习一般现在时的用法")
        
        if any('article' in weakness for weakness in diagnosis['weaknesses']):
            recommendations.append("学习冠词的使用规则")
        
        return recommendations[:5]  # 限制建议数量
    
    async def calculate_next_difficulty(
        self,
        current_score: float,
        current_difficulty: float,
        performance_trend: List[float]
    ) -> float:
        """计算下次评估的难度"""
        
        # 基于当前表现调整难度
        if current_score >= 0.8:
            # 表现很好，提高难度
            difficulty_adjustment = 0.1
        elif current_score >= 0.6:
            # 表现一般，小幅调整
            difficulty_adjustment = 0.05
        else:
            # 表现较差，降低难度
            difficulty_adjustment = -0.1
        
        # 考虑表现趋势
        if len(performance_trend) >= 3:
            recent_trend = sum(performance_trend[-3:]) / 3
            if recent_trend > current_score:
                # 趋势向上，可以适当提高难度
                difficulty_adjustment += 0.05
            elif recent_trend < current_score:
                # 趋势向下，降低难度
                difficulty_adjustment -= 0.05
        
        # 计算新难度
        new_difficulty = current_difficulty + difficulty_adjustment
        
        # 确保难度在合理范围内
        return max(0.1, min(1.0, new_difficulty))
    
    async def generate_practice_questions(
        self,
        weak_areas: List[str],
        user_level: float,
        num_questions: int = 10
    ) -> List[Dict]:
        """生成练习题目"""
        
        practice_questions = []
        
        for area in weak_areas:
            if area in self.assessment_bank:
                questions = self.assessment_bank[area]
                
                # 选择适合的题目
                suitable_questions = [
                    q for q in questions
                    if abs(q['difficulty'] - user_level) <= 0.3
                ]
                
                # 随机选择
                selected = random.sample(
                    suitable_questions,
                    min(num_questions // len(weak_areas), len(suitable_questions))
                )
                
                practice_questions.extend(selected)
        
        return practice_questions