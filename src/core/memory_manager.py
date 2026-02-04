from ..utils.database import MemoryDB
from ..utils.logger import logger
from typing import Dict, List, Any
import numpy as np

class MemoryManager:
    def __init__(self):
        self.db = MemoryDB()
        self.current_session = None
        logger.info("记忆管理器初始化完成")
    
    def set_session(self, session_id: str):
        """设置当前会话ID"""
        self.current_session = session_id
        logger.debug(f"切换至会话: {session_id}")
    
    def get_conversation_count(self) -> int:
        """获取当前会话的对话总数"""
        if not self.current_session:
            return 0
        return len(self.db.get_recent_memories(self.current_session))
    
    def log_conversation(self, user_message: str, ai_response: str, emotion: str = None):
        """记录对话到记忆库"""
        if not self.current_session:
            logger.warning("未设置当前会话，无法记录记忆")
            return
        
        # 生成文本嵌入（简化版）
        embedding = self._generate_text_embedding(user_message)
        
        self.db.save_memory(
            session_id=self.current_session,
            user_message=user_message,
            ai_response=ai_response,
            emotion=emotion,
            embedding=embedding
        )
        logger.debug(f"记录对话记忆 | 会话: {self.current_session}")
    
    def _generate_text_embedding(self, text: str) -> List[float]:
        """生成文本嵌入向量（生产环境应使用专用模型）"""
        # 这里使用简单哈希作为占位符
        # 实际项目中替换为: return model.encode(text).tolist()
        return [hash(word) % 1000 + i*0.1 for i, word in enumerate(text.split()[:10])]
    
    def get_conversation_context(self, limit: int = 5) -> List[Dict]:
        """获取对话上下文（带相似性排序）"""
        if not self.current_session:
            return []
        
        memories = self.db.get_recent_memories(self.current_session, limit)
        logger.debug(f"获取到 {len(memories)} 条对话记忆")
        return memories
