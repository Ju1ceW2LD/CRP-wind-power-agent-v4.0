"""
专业知识问答机器人
"""

from typing import Dict, Any
from .base_utils import ConfigManager, LoggerManager, format_response
from .kb_manager import KnowledgeBaseManager
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


class KnowledgeAgent:
    """专业知识智能体"""
    
    def __init__(self, config_manager: ConfigManager, 
                 kb_manager: KnowledgeBaseManager,
                 deepseek_client: DeepSeekClient,
                 qwen_client: QwenClient):
        self.config = config_manager
        self.kb_manager = kb_manager
        self.deepseek = deepseek_client
        self.qwen = qwen_client
        self.logger = LoggerManager.get_logger("KnowledgeAgent")
    
    def query(self, keyword: str, use_deepseek: bool = False) -> Dict[str, Any]:
        """查询专业知识"""
        kb = self.kb_manager.get_kb('knowledge')
        results = []
        
        for concept, info in kb.get('概念', {}).items():
            if keyword.lower() in concept.lower():
                results.append({
                    'type': '概念',
                    'name': concept,
                    'definition': info.get('definition', ''),
                    'details': info
                })
        
        for policy, info in kb.get('政策', {}).items():
            if keyword.lower() in policy.lower():
                results.append({
                    'type': '政策',
                    'name': policy,
                    'content': info.get('content', ''),
                    'details': info
                })
        
        if results:
            return format_response(success=True, data={'keyword': keyword, 'results': results, 'source': 'local'})
        
        if use_deepseek:
            model_type = self.config.get('compute.default_model', 'deepseek')
            api_client = self.deepseek if model_type == 'deepseek' else self.qwen
            
            if api_client.is_configured():
                result = api_client.chat([
                    {"role": "system", "content": "你是风电行业专家，请准确解释专业概念或政策。"},
                    {"role": "user", "content": f"请解释：{keyword}"}
                ])
                if result['success']:
                    return format_response(success=True, data={'keyword': keyword, 'explanation': result['data']['content'], 'source': model_type})
        
        return format_response(success=False, error=f"未找到相关知识：{keyword}")
