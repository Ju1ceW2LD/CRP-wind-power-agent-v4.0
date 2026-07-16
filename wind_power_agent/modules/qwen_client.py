"""
通义千问API客户端
提供与通义千问API的交互功能
"""

import requests
import logging
from typing import Dict, Any, List
from .base_utils import ConfigManager, LoggerManager, format_response


class QwenClient:
    """通义千问API客户端"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.logger = LoggerManager.get_logger("Qwen")
        self.api_config = config_manager.get_qwen_config()
        self.base_url = self.api_config.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        self.api_key = self.api_config.get('api_key', '')
        self.model = self.api_config.get('model', 'qwen-plus')
        self.timeout = self.api_config.get('timeout', 30)
    
    def is_configured(self) -> bool:
        """检查是否已配置API密钥"""
        return bool(self.api_key and self.api_key != 'YOUR_QWEN_API_KEY')
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: float = 0.7) -> Dict[str, Any]:
        """调用千问API"""
        if not self.is_configured():
            return format_response(success=False, error="通义千问API未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            return format_response(
                success=True,
                data={"content": result['choices'][0]['message']['content']}
            )
        except Exception as e:
            self.logger.error(f"千问API请求失败: {e}")
            return format_response(success=False, error=str(e))
