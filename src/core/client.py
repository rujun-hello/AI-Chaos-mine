import httpx
import time
from typing import Optional, List, Dict, Any
import logging
from pathlib import Path
import json

class AdvancedOllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip('/')
        self.is_available = False
        self.max_retries = 5
        self.retry_delay = 2
        self.logger = self._setup_logger()
        self._verify_connection()

    def _setup_logger(self):
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        
        logger = logging.getLogger(__name__)
        handler = logging.FileHandler('logs/ollama_client.log')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        return logger

    def _verify_connection(self) -> bool:
        """验证连接可用性"""
        for attempt in range(self.max_retries + 1):
            try:
                response = httpx.get(f"{self.base_url}/api/tags", timeout=5)
                if response.status_code == 200:
                    self.is_available = True
                    self.logger.info("&#9989; Ollama服务连接成功")
                    return True
            except Exception as e:
                self.logger.warning(f"&#9888;️ 第{attempt+1}次尝试连接失败: {str(e)}")
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay * (2 ** attempt))
                else:
                    self.logger.critical("&#10060; 无法连接到Ollama服务")
                    raise RuntimeError("Ollama服务不可用") from e
        return False

    def list_models(self) -> List[str]:
        """获取模型列表"""
        try:
            response = httpx.get(f"{self.base_url}/api/tags")
            return [model['name'] for model in response.json().get('model', [])]
        except Exception as e:
            self.logger.error(f"获取模型列表失败: {str(e)}")
            return []

    def generate_response(self, prompt: str, system_msg: Optional[str] = None) -> str:
        """生成回答（带自动重试）"""
        if not self.is_available:
            raise RuntimeError("服务未准备好")

        payload = {
            "model": "deepseek-r1:7b",
            "prompt": prompt,
            "system": system_msg or "You are a helpful assistant."
        }

        for attempt in range(self.max_retries + 1):
            try:
                self.logger.info(f"生成回答: 用户={prompt[:50]}...")
                with httpx.stream('POST', f'{self.base_url}/api/generate', json=payload) as stream:
                    full_response = ""
                    for chunk in stream.iter_lines():
                        if chunk:
                            data = json.loads(chunk)
                            full_response += data.get('response', '')
                            if data.get('done', False):
                                break
                    self.logger.info(f"生成完成: {len(full_response)}字符")
                    return full_response.strip()
            except Exception as e:
                self.logger.warning(f"第{attempt+1}次尝试失败: {str(e)}")
                if attempt >= self.max_retries:
                    raise
                time.sleep(self.retry_delay * (2 ** attempt))
