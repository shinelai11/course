"""
AI内容生成器
实现个性化学习内容的动态生成，包括词汇、语法、阅读、听力等各类内容
"""

import asyncio
import json
import random
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import logging

from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
from sentence_transformers import SentenceTransformer
import numpy as np

from .models import ContentItem, ContentType, DifficultyLevel, UserProfile

logger = logging.getLogger(__name__)


class ContentGenerator:
    """
    AI内容生成器
    
    实现：
    1. 个性化内容生成：根据用户水平和学习目标生成定制化内容
    2. 多模态内容：词汇、语法、阅读、听力、口语、写作
    3. 动态难度调整：根据用户表现实时调整内容难度
    4. 兴趣匹配：结合用户兴趣生成相关内容
    """
    
    def __init__(self):
        # 初始化AI模型
        self.text_generator = pipeline('text-generation', model='gpt2')
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # 内容模板库
        self.content_templates = self._load_content_templates()
        
        # 词汇库和语法规则库
        self.vocabulary_database = self._load_vocabulary_database()
        self.grammar_rules = self._load_grammar_rules()
        
        # 兴趣主题库
        self.interest_topics = self._load_interest_topics()
        
    def _load_content_templates(self) -> Dict[str, List[str]]:
        """加载内容生成模板"""
        return {
            'vocabulary': [
                "学习词汇 '{word}' 及其用法",
                "通过例句掌握 '{word}' 的含义",
                "词汇练习：{word} 的同义词和反义词",
                "情境对话中的 '{word}' 使用"
            ],
            'grammar': [
                "掌握 {grammar_point} 的用法",
                "通过练习巩固 {grammar_point}",
                "常见错误：{grammar_point} 的正确使用",
                "语法应用：{grammar_point} 在实际对话中的运用"
            ],
            'reading': [
                "阅读文章：{topic}",
                "理解文章主旨和细节",
                "阅读技巧：{skill}",
                "文章分析和讨论"
            ],
            'listening': [
                "听力练习：{topic}",
                "听懂对话中的关键信息",
                "听力技巧：{skill}",
                "语音识别和发音练习"
            ],
            'speaking': [
                "口语练习：{topic}",
                "发音和语调训练",
                "对话练习：{scenario}",
                "演讲和表达技巧"
            ],
            'writing': [
                "写作练习：{topic}",
                "文章结构和组织",
                "写作技巧：{skill}",
                "创意写作和表达"
            ]
        }
    
    def _load_vocabulary_database(self) -> Dict[str, Dict]:
        """加载词汇数据库"""
        return {
            'beginner': {
                'family': {
                    'words': ['mother', 'father', 'sister', 'brother', 'grandmother'],
                    'difficulty': 0.2,
                    'frequency': 'high',
                    'contexts': ['family', 'relationships', 'daily_life']
                },
                'colors': {
                    'words': ['red', 'blue', 'green', 'yellow', 'black', 'white'],
                    'difficulty': 0.1,
                    'frequency': 'high',
                    'contexts': ['descriptions', 'objects', 'art']
                }
            },
            'intermediate': {
                'business': {
                    'words': ['meeting', 'presentation', 'strategy', 'negotiation'],
                    'difficulty': 0.6,
                    'frequency': 'medium',
                    'contexts': ['work', 'business', 'professional']
                },
                'technology': {
                    'words': ['software', 'hardware', 'algorithm', 'database'],
                    'difficulty': 0.7,
                    'frequency': 'medium',
                    'contexts': ['technology', 'computers', 'innovation']
                }
            },
            'advanced': {
                'academic': {
                    'words': ['hypothesis', 'methodology', 'analysis', 'conclusion'],
                    'difficulty': 0.9,
                    'frequency': 'low',
                    'contexts': ['research', 'academic', 'scientific']
                },
                'literature': {
                    'words': ['metaphor', 'symbolism', 'narrative', 'protagonist'],
                    'difficulty': 0.8,
                    'frequency': 'low',
                    'contexts': ['literature', 'writing', 'arts']
                }
            }
        }
    
    def _load_grammar_rules(self) -> Dict[str, Dict]:
        """加载语法规则库"""
        return {
            'beginner': {
                'present_simple': {
                    'rule': 'Use present simple for habits and general truths',
                    'examples': ['I work every day.', 'She likes coffee.'],
                    'difficulty': 0.3,
                    'common_errors': ['I am work', 'She like coffee']
                },
                'articles': {
                    'rule': 'Use "a" before consonant sounds, "an" before vowel sounds',
                    'examples': ['a book', 'an apple', 'a university'],
                    'difficulty': 0.4,
                    'common_errors': ['an book', 'a apple']
                }
            },
            'intermediate': {
                'present_perfect': {
                    'rule': 'Use present perfect for past actions with present relevance',
                    'examples': ['I have finished my homework.', 'She has been to Paris.'],
                    'difficulty': 0.6,
                    'common_errors': ['I finished my homework', 'She has been in Paris']
                },
                'conditionals': {
                    'rule': 'Use first conditional for real future possibilities',
                    'examples': ['If it rains, I will stay home.', 'If you study, you will pass.'],
                    'difficulty': 0.7,
                    'common_errors': ['If it will rain', 'If you will study']
                }
            },
            'advanced': {
                'subjunctive': {
                    'rule': 'Use subjunctive for hypothetical or contrary-to-fact situations',
                    'examples': ['If I were rich, I would travel.', 'I suggest that he go.'],
                    'difficulty': 0.9,
                    'common_errors': ['If I was rich', 'I suggest that he goes']
                },
                'passive_voice': {
                    'rule': 'Use passive voice when the focus is on the action, not the doer',
                    'examples': ['The book was written by Shakespeare.', 'The house was built in 1990.'],
                    'difficulty': 0.8,
                    'common_errors': ['The book wrote by Shakespeare']
                }
            }
        }
    
    def _load_interest_topics(self) -> Dict[str, List[str]]:
        """加载兴趣主题库"""
        return {
            'technology': ['artificial intelligence', 'mobile apps', 'social media', 'gaming'],
            'sports': ['football', 'basketball', 'tennis', 'swimming', 'running'],
            'music': ['pop music', 'classical music', 'jazz', 'rock', 'hip-hop'],
            'travel': ['tourism', 'adventure', 'culture', 'food', 'photography'],
            'business': ['entrepreneurship', 'marketing', 'finance', 'leadership'],
            'science': ['physics', 'chemistry', 'biology', 'astronomy', 'medicine'],
            'arts': ['painting', 'sculpture', 'photography', 'design', 'architecture'],
            'lifestyle': ['fitness', 'cooking', 'fashion', 'health', 'wellness']
        }
    
    async def generate_personalized_content(
        self,
        user_id: str,
        gaps: Dict[str, List],
        context: Dict
    ) -> List[ContentItem]:
        """生成个性化学习内容"""
        
        content_items = []
        
        # 根据学习差距生成内容
        for skill_type, gap_items in gaps.items():
            if gap_items:
                items = await self._generate_skill_content(
                    skill_type, gap_items, context
                )
                content_items.extend(items)
        
        # 根据用户兴趣生成补充内容
        interest_items = await self._generate_interest_based_content(context)
        content_items.extend(interest_items)
        
        # 按难度排序
        content_items.sort(key=lambda x: x.difficulty_level.value)
        
        return content_items
    
    async def _generate_skill_content(
        self,
        skill_type: str,
        gap_items: List[str],
        context: Dict
    ) -> List[ContentItem]:
        """根据技能类型生成内容"""
        
        if skill_type == 'vocabulary':
            return await self._generate_vocabulary_content(gap_items, context)
        elif skill_type == 'grammar':
            return await self._generate_grammar_content(gap_items, context)
        elif skill_type == 'reading':
            return await self._generate_reading_content(gap_items, context)
        elif skill_type == 'listening':
            return await self._generate_listening_content(gap_items, context)
        elif skill_type == 'speaking':
            return await self._generate_speaking_content(gap_items, context)
        elif skill_type == 'writing':
            return await self._generate_writing_content(gap_items, context)
        else:
            return []
    
    async def _generate_vocabulary_content(
        self,
        words: List[str],
        context: Dict
    ) -> List[ContentItem]:
        """生成词汇学习内容"""
        
        content_items = []
        user_level = context.get('user_level', 0.5)
        
        for word in words[:5]:  # 限制每次生成的内容数量
            # 确定难度级别
            difficulty = self._determine_vocabulary_difficulty(word, user_level)
            
            # 生成词汇练习
            vocab_content = await self._create_vocabulary_exercise(word, difficulty)
            
            content_item = ContentItem(
                content_id=f"vocab_{word}_{datetime.now().timestamp()}",
                content_type=ContentType.VOCABULARY,
                title=f"学习词汇: {word}",
                description=f"通过多种练习掌握词汇 '{word}' 的用法",
                difficulty_level=difficulty,
                content_data=vocab_content,
                learning_objectives=[f"掌握词汇 {word} 的含义和用法"],
                target_skills=['vocabulary', 'comprehension'],
                estimated_duration=8,
                is_ai_generated=True
            )
            
            content_items.append(content_item)
        
        return content_items
    
    async def _create_vocabulary_exercise(self, word: str, difficulty: DifficultyLevel) -> Dict:
        """创建词汇练习内容"""
        
        # 生成例句
        examples = await self._generate_word_examples(word, difficulty)
        
        # 生成同义词和反义词
        synonyms = await self._generate_synonyms(word)
        antonyms = await self._generate_antonyms(word)
        
        # 生成填空练习
        fill_blank_exercises = await self._generate_fill_blank_exercises(word, examples)
        
        # 生成选择题
        multiple_choice = await self._generate_multiple_choice(word, synonyms, antonyms)
        
        return {
            'word': word,
            'definition': await self._generate_word_definition(word),
            'examples': examples,
            'synonyms': synonyms,
            'antonyms': antonyms,
            'exercises': {
                'fill_blank': fill_blank_exercises,
                'multiple_choice': multiple_choice,
                'matching': await self._generate_matching_exercise(word, synonyms)
            },
            'pronunciation': await self._generate_pronunciation_guide(word),
            'usage_notes': await self._generate_usage_notes(word)
        }
    
    async def _generate_word_examples(self, word: str, difficulty: DifficultyLevel) -> List[str]:
        """生成词汇例句"""
        # 这里应该调用AI模型生成例句
        # 简化实现，返回预设例句
        example_templates = [
            f"The word '{word}' is commonly used in everyday conversation.",
            f"Students often find '{word}' difficult to understand.",
            f"In this context, '{word}' means something specific.",
            f"Let's practice using '{word}' in different situations."
        ]
        
        return random.sample(example_templates, min(3, len(example_templates)))
    
    async def _generate_synonyms(self, word: str) -> List[str]:
        """生成同义词"""
        # 简化实现，实际应该调用词典API或AI模型
        synonym_dict = {
            'happy': ['joyful', 'cheerful', 'pleased', 'content'],
            'big': ['large', 'huge', 'enormous', 'massive'],
            'good': ['excellent', 'great', 'wonderful', 'fantastic'],
            'bad': ['terrible', 'awful', 'horrible', 'dreadful']
        }
        
        return synonym_dict.get(word, [])
    
    async def _generate_antonyms(self, word: str) -> List[str]:
        """生成反义词"""
        # 简化实现
        antonym_dict = {
            'happy': ['sad', 'unhappy', 'miserable'],
            'big': ['small', 'tiny', 'little'],
            'good': ['bad', 'poor', 'terrible'],
            'bad': ['good', 'excellent', 'wonderful']
        }
        
        return antonym_dict.get(word, [])
    
    async def _generate_fill_blank_exercises(self, word: str, examples: List[str]) -> List[Dict]:
        """生成填空练习"""
        exercises = []
        
        for example in examples:
            # 将词汇替换为空白
            blank_example = example.replace(word, '_____')
            
            exercises.append({
                'sentence': blank_example,
                'answer': word,
                'hint': f"Think about the meaning of '{word}'",
                'explanation': f"The word '{word}' fits perfectly in this context."
            })
        
        return exercises
    
    async def _generate_multiple_choice(self, word: str, synonyms: List[str], antonyms: List[str]) -> List[Dict]:
        """生成选择题"""
        questions = []
        
        # 同义词选择题
        if synonyms:
            options = synonyms[:3] + [word]
            random.shuffle(options)
            
            questions.append({
                'question': f"Which word is a synonym of '{word}'?",
                'options': options,
                'correct_answer': random.choice(synonyms),
                'explanation': f"'{random.choice(synonyms)}' has a similar meaning to '{word}'."
            })
        
        # 反义词选择题
        if antonyms:
            options = antonyms[:3] + [word]
            random.shuffle(options)
            
            questions.append({
                'question': f"Which word is an antonym of '{word}'?",
                'options': options,
                'correct_answer': random.choice(antonyms),
                'explanation': f"'{random.choice(antonyms)}' has the opposite meaning of '{word}'."
            })
        
        return questions
    
    async def _generate_matching_exercise(self, word: str, synonyms: List[str]) -> Dict:
        """生成匹配练习"""
        return {
            'word': word,
            'matches': synonyms,
            'instructions': f"Match '{word}' with its synonyms"
        }
    
    async def _generate_grammar_content(
        self,
        grammar_points: List[str],
        context: Dict
    ) -> List[ContentItem]:
        """生成语法学习内容"""
        
        content_items = []
        user_level = context.get('user_level', 0.5)
        
        for grammar_point in grammar_points[:3]:
            difficulty = self._determine_grammar_difficulty(grammar_point, user_level)
            
            grammar_content = await self._create_grammar_exercise(grammar_point, difficulty)
            
            content_item = ContentItem(
                content_id=f"grammar_{grammar_point}_{datetime.now().timestamp()}",
                content_type=ContentType.GRAMMAR,
                title=f"语法练习: {grammar_point}",
                description=f"通过练习掌握 {grammar_point} 的用法",
                difficulty_level=difficulty,
                content_data=grammar_content,
                learning_objectives=[f"掌握 {grammar_point} 的语法规则"],
                target_skills=['grammar', 'writing'],
                estimated_duration=10,
                is_ai_generated=True
            )
            
            content_items.append(content_item)
        
        return content_items
    
    async def _create_grammar_exercise(self, grammar_point: str, difficulty: DifficultyLevel) -> Dict:
        """创建语法练习内容"""
        
        # 获取语法规则
        rule_info = self._get_grammar_rule(grammar_point)
        
        # 生成练习句子
        practice_sentences = await self._generate_grammar_sentences(grammar_point, rule_info)
        
        # 生成错误识别练习
        error_identification = await self._generate_error_identification(grammar_point, rule_info)
        
        # 生成句子改写练习
        sentence_transformation = await self._generate_sentence_transformation(grammar_point)
        
        return {
            'grammar_point': grammar_point,
            'rule': rule_info.get('rule', ''),
            'examples': rule_info.get('examples', []),
            'common_errors': rule_info.get('common_errors', []),
            'exercises': {
                'practice_sentences': practice_sentences,
                'error_identification': error_identification,
                'sentence_transformation': sentence_transformation
            },
            'explanation': await self._generate_grammar_explanation(grammar_point)
        }
    
    def _get_grammar_rule(self, grammar_point: str) -> Dict:
        """获取语法规则信息"""
        # 简化实现，实际应该从数据库或配置中获取
        grammar_rules = {
            'present_simple': {
                'rule': 'Use present simple for habits and general truths',
                'examples': ['I work every day.', 'She likes coffee.'],
                'common_errors': ['I am work', 'She like coffee']
            },
            'present_perfect': {
                'rule': 'Use present perfect for past actions with present relevance',
                'examples': ['I have finished my homework.', 'She has been to Paris.'],
                'common_errors': ['I finished my homework', 'She has been in Paris']
            }
        }
        
        return grammar_rules.get(grammar_point, {})
    
    async def _generate_grammar_sentences(self, grammar_point: str, rule_info: Dict) -> List[Dict]:
        """生成语法练习句子"""
        # 简化实现
        sentence_templates = {
            'present_simple': [
                'I _____ (work) in a company.',
                'She _____ (like) reading books.',
                'They _____ (live) in London.'
            ],
            'present_perfect': [
                'I _____ (finish) my homework.',
                'She _____ (be) to Paris twice.',
                'We _____ (not see) that movie yet.'
            ]
        }
        
        templates = sentence_templates.get(grammar_point, [])
        sentences = []
        
        for template in templates:
            sentences.append({
                'sentence': template,
                'answer': 'have finished',  # 简化，实际应该根据模板生成
                'explanation': f'This sentence requires {grammar_point} form.'
            })
        
        return sentences
    
    async def _generate_reading_content(
        self,
        topics: List[str],
        context: Dict
    ) -> List[ContentItem]:
        """生成阅读内容"""
        
        content_items = []
        
        for topic in topics[:2]:
            reading_content = await self._create_reading_passage(topic, context)
            
            content_item = ContentItem(
                content_id=f"reading_{topic}_{datetime.now().timestamp()}",
                content_type=ContentType.READING,
                title=f"阅读练习: {topic}",
                description=f"阅读关于 {topic} 的文章并回答问题",
                difficulty_level=self._determine_reading_difficulty(topic, context),
                content_data=reading_content,
                learning_objectives=[f"提高阅读理解能力", f"学习关于 {topic} 的词汇"],
                target_skills=['reading', 'comprehension', 'vocabulary'],
                estimated_duration=15,
                is_ai_generated=True
            )
            
            content_items.append(content_item)
        
        return content_items
    
    async def _create_reading_passage(self, topic: str, context: Dict) -> Dict:
        """创建阅读文章"""
        
        # 生成文章内容
        passage = await self._generate_reading_text(topic)
        
        # 生成理解问题
        comprehension_questions = await self._generate_comprehension_questions(passage)
        
        # 生成词汇练习
        vocabulary_exercises = await self._generate_reading_vocabulary(passage)
        
        return {
            'topic': topic,
            'passage': passage,
            'word_count': len(passage.split()),
            'comprehension_questions': comprehension_questions,
            'vocabulary_exercises': vocabulary_exercises,
            'reading_strategies': await self._generate_reading_strategies(topic)
        }
    
    async def _generate_reading_text(self, topic: str) -> str:
        """生成阅读文章文本"""
        # 简化实现，实际应该调用AI模型生成
        topic_texts = {
            'technology': """
            Artificial Intelligence (AI) is transforming the way we live and work. 
            From smartphones to self-driving cars, AI technology is becoming increasingly 
            common in our daily lives. Machine learning, a subset of AI, allows computers 
            to learn and improve from experience without being explicitly programmed.
            """,
            'environment': """
            Climate change is one of the most pressing issues facing our planet today. 
            Rising global temperatures, melting ice caps, and extreme weather events 
            are all signs of a changing climate. Scientists agree that human activities, 
            particularly the burning of fossil fuels, are the primary cause.
            """
        }
        
        return topic_texts.get(topic, f"This is a reading passage about {topic}.")
    
    async def _generate_interest_based_content(self, context: Dict) -> List[ContentItem]:
        """根据用户兴趣生成内容"""
        
        user_interests = context.get('interests', [])
        content_items = []
        
        for interest in user_interests[:2]:
            # 根据兴趣生成相关内容
            if interest in self.interest_topics:
                topics = self.interest_topics[interest]
                
                for topic in topics[:1]:
                    content_item = await self._create_interest_content(interest, topic, context)
                    content_items.append(content_item)
        
        return content_items
    
    async def _create_interest_content(self, interest: str, topic: str, context: Dict) -> ContentItem:
        """创建兴趣相关内容"""
        
        # 随机选择内容类型
        content_type = random.choice(list(ContentType))
        
        return ContentItem(
            content_id=f"interest_{interest}_{topic}_{datetime.now().timestamp()}",
            content_type=content_type,
            title=f"{interest.title()}: {topic}",
            description=f"基于您对 {interest} 的兴趣，学习关于 {topic} 的内容",
            difficulty_level=self._determine_content_difficulty(context),
            content_data={'interest': interest, 'topic': topic},
            learning_objectives=[f"学习关于 {topic} 的英语表达"],
            target_skills=['vocabulary', 'comprehension'],
            estimated_duration=10,
            is_ai_generated=True
        )
    
    def _determine_vocabulary_difficulty(self, word: str, user_level: float) -> DifficultyLevel:
        """确定词汇难度级别"""
        # 简化实现，实际应该基于词汇频率和复杂度
        if user_level < 0.3:
            return DifficultyLevel.BEGINNER
        elif user_level < 0.7:
            return DifficultyLevel.INTERMEDIATE
        else:
            return DifficultyLevel.ADVANCED
    
    def _determine_grammar_difficulty(self, grammar_point: str, user_level: float) -> DifficultyLevel:
        """确定语法难度级别"""
        # 简化实现
        if user_level < 0.3:
            return DifficultyLevel.BEGINNER
        elif user_level < 0.7:
            return DifficultyLevel.INTERMEDIATE
        else:
            return DifficultyLevel.ADVANCED
    
    def _determine_reading_difficulty(self, topic: str, context: Dict) -> DifficultyLevel:
        """确定阅读难度级别"""
        user_level = context.get('user_level', 0.5)
        
        if user_level < 0.3:
            return DifficultyLevel.BEGINNER
        elif user_level < 0.7:
            return DifficultyLevel.INTERMEDIATE
        else:
            return DifficultyLevel.ADVANCED
    
    def _determine_content_difficulty(self, context: Dict) -> DifficultyLevel:
        """确定内容难度级别"""
        user_level = context.get('user_level', 0.5)
        
        if user_level < 0.3:
            return DifficultyLevel.BEGINNER
        elif user_level < 0.7:
            return DifficultyLevel.INTERMEDIATE
        else:
            return DifficultyLevel.ADVANCED
    
    # 其他辅助方法的简化实现
    async def _generate_word_definition(self, word: str) -> str:
        return f"The definition of '{word}'"
    
    async def _generate_pronunciation_guide(self, word: str) -> str:
        return f"Pronunciation guide for '{word}'"
    
    async def _generate_usage_notes(self, word: str) -> str:
        return f"Usage notes for '{word}'"
    
    async def _generate_error_identification(self, grammar_point: str, rule_info: Dict) -> List[Dict]:
        return []
    
    async def _generate_sentence_transformation(self, grammar_point: str) -> List[Dict]:
        return []
    
    async def _generate_grammar_explanation(self, grammar_point: str) -> str:
        return f"Explanation of {grammar_point}"
    
    async def _generate_comprehension_questions(self, passage: str) -> List[Dict]:
        return []
    
    async def _generate_reading_vocabulary(self, passage: str) -> List[Dict]:
        return []
    
    async def _generate_reading_strategies(self, topic: str) -> List[str]:
        return ["Skimming", "Scanning", "Detailed reading"]
    
    async def _generate_listening_content(self, topics: List[str], context: Dict) -> List[ContentItem]:
        return []
    
    async def _generate_speaking_content(self, topics: List[str], context: Dict) -> List[ContentItem]:
        return []
    
    async def _generate_writing_content(self, topics: List[str], context: Dict) -> List[ContentItem]:
        return []