import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any
from .logger import logger

class MemoryDB:
    def __init__(self, db_path: str = "data/memories.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """初始化数据库表结构（修复版本）"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建主记忆表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                emotion TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                embedding BLOB
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_session ON memories(session_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON memories(timestamp DESC)')
        
        # 创建全文搜索表（单行语句避免语法错误）
        cursor.execute('''
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts 
            USING fts5(session_id, user_message, ai_response, content='memories', content_rowid='id')
        ''')
        
        conn.commit()
        conn.close()
        logger.info("数据库初始化完成")
    
    def save_memory(self, session_id: str, user_message: str, 
                   ai_response: str, emotion: str = None, 
                   embedding: List[float] = None) -> int:
        """保存对话记忆"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # 插入主表
            cursor.execute('''
                INSERT INTO memories (session_id, user_message, ai_response, emotion, embedding)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, user_message, ai_response, emotion, 
                 json.dumps(embedding) if embedding else None))
            
            # 同步到全文搜索表
            memory_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO memories_fts (rowid, session_id, user_message, ai_response)
                VALUES (?, ?, ?, ?)
            ''', (memory_id, session_id, user_message, ai_response))
            
            conn.commit()
            return memory_id
        finally:
            conn.close()
    
    def search_memories(self, query: str, session_id: str, limit: int = 3) -> List[Dict]:
        """基于语义搜索相关记忆"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT m.* 
                FROM memories m
                JOIN memories_fts fts ON m.id = fts.rowid
                WHERE fts.user_message MATCH ? AND m.session_id = ?
                ORDER BY bm25(fts) 
                LIMIT ?
            ''', (query, session_id, limit))
            
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
