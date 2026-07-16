"""
运行巡检智能助手
"""

from typing import Dict, Any
from .base_utils import ConfigManager, LoggerManager, format_response
from .kb_manager import KnowledgeBaseManager
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


class InspectionAgent:
    """巡检智能体"""
    
    def __init__(self, config_manager: ConfigManager, 
                 kb_manager: KnowledgeBaseManager,
                 deepseek_client: DeepSeekClient,
                 qwen_client: QwenClient):
        self.config = config_manager
        self.kb_manager = kb_manager
        self.deepseek = deepseek_client
        self.qwen = qwen_client
        self.logger = LoggerManager.get_logger("InspectionAgent")
    
    def query_device(self, device_name: str, use_deepseek: bool = False) -> Dict[str, Any]:
        """查询设备信息"""
        kb = self.kb_manager.get_kb('inspection')
        device_info = kb.get(device_name)
        
        if device_info:
            return format_response(
                success=True,
                data={
                    "device": device_name,
                    "normal_params": device_info.get('normal_params', {}),
                    "fault_symptoms": device_info.get('fault_symptoms', {}),
                    "historical_cases": device_info.get('historical_cases', []),
                    "handling_suggestions": device_info.get('handling_suggestions', []),
                    "source": "local"
                }
            )
        
        if use_deepseek:
            # 根据配置选择使用哪个API
            model_type = self.config.get('compute.default_model', 'deepseek')
            api_client = self.deepseek if model_type == 'deepseek' else self.qwen
            
            if api_client.is_configured():
                system_prompt = "你是风电设备巡检专家，请介绍设备的正常参数、故障征兆和处理建议。"
                result = api_client.chat([
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"请介绍设备：{device_name} 的巡检要点"}
                ])
                if result['success']:
                    return format_response(
                        success=True,
                        data={
                            "device": device_name,
                            "ai_response": result['data']['content'],
                            "source": "deepseek" if model_type == 'deepseek' else 'qwen'
                        }
                    )
        
        return format_response(success=False, error=f"未找到设备：{device_name}")
