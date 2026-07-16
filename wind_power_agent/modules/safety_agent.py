"""
安全规程情景式查询助手
"""

from typing import Dict, Any
from .base_utils import ConfigManager, LoggerManager, format_response
from .kb_manager import KnowledgeBaseManager
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


class SafetyAgent:
    """安全规程智能体"""
    
    def __init__(self, config_manager: ConfigManager, 
                 kb_manager: KnowledgeBaseManager,
                 deepseek_client: DeepSeekClient,
                 qwen_client: QwenClient):
        self.config = config_manager
        self.kb_manager = kb_manager
        self.deepseek = deepseek_client
        self.qwen = qwen_client
        self.logger = LoggerManager.get_logger("SafetyAgent")
    
    def query_scenario(self, scenario: str, use_deepseek: bool = False) -> Dict[str, Any]:
        """查询安全规程"""
        kb = self.kb_manager.get_kb('safety')
        
        if scenario in kb:
            info = kb[scenario]
            return format_response(
                success=True,
                data={
                    'scenario': scenario,
                    'regulations': info.get('regulations', []),
                    'approval_process': info.get('approval_process', []),
                    'precautions': info.get('precautions', []),
                    'emergency_response': info.get('emergency_response', []),
                    'source': 'local'
                }
            )
        
        for key, value in kb.items():
            if scenario in key or key in scenario:
                return format_response(
                    success=True,
                    data={
                        'scenario': key,
                        'regulations': value.get('regulations', []),
                        'approval_process': value.get('approval_process', []),
                        'precautions': value.get('precautions', []),
                        'emergency_response': value.get('emergency_response', []),
                        'source': 'local_fuzzy'
                    }
                )
        
        if use_deepseek:
            model_type = self.config.get('compute.default_model', 'deepseek')
            api_client = self.deepseek if model_type == 'deepseek' else self.qwen
            
            if api_client.is_configured():
                result = api_client.chat([
                    {"role": "system", "content": "你是电力安全专家，请提供工作场景的安全规程和注意事项。"},
                    {"role": "user", "content": f"请介绍{scenario}的安全规程"}
                ])
                if result['success']:
                    return format_response(success=True, data={'scenario': scenario, 'safety_info': result['data']['content'], 'source': model_type})
        
        return format_response(success=False, error=f"未找到安全规程：{scenario}")
