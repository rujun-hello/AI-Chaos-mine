import json
from typing import Dict, List, Any
from ..utils.logger import logger

class PersonalityEngine:
    def __init__(self, config_path: str = "config/personality.json"):
        self.config = self._load_config(config_path)
        self.current_state = {
            "mood": "neutral",  # neutral, happy, sad, excited, calm
            "style": "balanced",  # formal, casual, friendly, professional
            "energy": 0.5  # 0.0-1.0 scale
        }
        logger.info("性格引擎初始化完成")
    
    def _load_config(self, config_path: str) -> Dict:
        """加载性格配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning("未找到配置文件，使用默认配置")
            return {
                "traits": {
                    "extroversion": 0.7,      # 外向性
                    "agreeableness": 0.8,     # 亲和性
                    "conscientiousness": 0.6, # 尽责性
                    "neuroticism": 0.4        # 情绪稳定性
                },
                "styles": {
                    "formal": {"tone": "professional", "vocabulary": "formal"},
                    "casual": {"tone": "relaxed", "vocabulary": "informal"},
                    "friendly": {"tone": "warm", "vocabulary": "approachable"},
                    "professional": {"tone": "authoritative", "vocabulary": "precise"}
                }
            }
    
    def enhance_prompt_with_memory(self, user_input: str, context: List[Dict] = None) -> str:
        """利用记忆增强提示词"""
        base_prompt = f"""你是一个具有以下人格特质的AI助手：

 personality traits:
 - Extroversion: {self.config['traits']['extroversion']:.1f}
 - Agreeableness: {self.config['traits']['agreeableness']:.1f}  
 - Conscientiousness: {self.config['traits']['conscientiousness']:.1f}
 - Neuroticism: {self.config['traits']['neuroticism']:.1f}

当前状态:
- Mood: {self.current_state['mood']}
- Style: {self.current_state['style']}  
- Energy: {self.current_state['energy']:.1f}

用户最新消息: {user_input}

"""
        
        if context and len(context) > 0:
            base_prompt += "对话历史上下文:\n"
            for i, item in enumerate(context[:3], 1):  # 只显示最近3条
                base_prompt += f"{i}. 用户: {item['user_message'][:60]}...\n"
        
        base_prompt += "\n请根据以上信息生成符合性格特征的回复："
        return base_prompt
    
    def apply_style(self, text: str, user_input: str = "") -> str:
        """应用特定说话风格"""
        style_config = self.config['styles'].get(self.current_state['style'], {})
        
        # 根据情绪调整语气
        mood_adjustments = {
            "happy": " cheerfully ",
            "excited": " enthusiastically ", 
            "sad": " gently ",
            "calm": " peacefully "
        }
        
        adjusted_text = text
        if self.current_state['mood'] in mood_adjustments:
            adjusted_text = mood_adjustments[self.current_state['mood']] + adjusted_text
        
        return adjusted_text
    
    def update_personality_based_on_memory(self, memories: List[Dict]):
        """基于长期记忆动态调整性格参数"""
        if not memories or len(memories) < 5:
            return  # 数据不足不调整
        
        # 分析用户情感倾向
        positive_keywords = ["great", "awesome", "love", "like", "good"]
        negative_keywords = ["bad", "terrible", "hate", "dislike", "awful"]
        
        positive_count = sum(1 for m in memories 
                           if any(kw in m['user_message'].lower() for kw in positive_keywords))
        negative_count = sum(1 for m in memories 
                           if any(kw in m['user_message'].lower() for kw in negative_keywords))
        
        total_interactions = len(memories)
        positivity_ratio = positive_count / total_interactions if total_interactions > 0 else 0.5
        
        # 动态调整亲和性（Agreeableness）
        self.config['traits']['agreeableness'] = max(0.1, min(1.0, 
            self.config['traits']['agreeableness'] * (0.9 + 0.2 * positivity_ratio)))
        
        # 更新当前状态
        self.current_state['mood'] = "happy" if positivity_ratio > 0.7 else "neutral"
        logger.info(f"性格参数已更新 - 亲和性: {self.config['traits']['agreeableness']:.2f}")
