"""
老师傅口诀智能问答
"""

from typing import Dict, Any, List
from .base_utils import ConfigManager, LoggerManager, format_response
from .kb_manager import KnowledgeBaseManager
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


class MasterAgent:
    """老师傅口诀智能体"""
    
    def __init__(self, config_manager: ConfigManager, 
                 kb_manager: KnowledgeBaseManager,
                 deepseek_client: DeepSeekClient,
                 qwen_client: QwenClient):
        self.config = config_manager
        self.kb_manager = kb_manager
        self.deepseek = deepseek_client
        self.qwen = qwen_client
        self.logger = LoggerManager.get_logger("MasterAgent")
    
    def ask(self, question: str, use_deepseek: bool = False) -> Dict[str, Any]:
        """回答问题"""
        kb = self.kb_manager.get_kb('master_rules')
        results = []
        
        for rule in kb.get('操作口诀', []):
            if self._match(question, rule):
                results.append({
                    'type': '操作口诀',
                    'rule': rule['rule'],
                    'scenario': rule['scenario'],
                    'explanation': rule['explanation']
                })
        
        for rule in kb.get('判断规则', []):
            if self._match(question, rule):
                results.append({
                    'type': '判断规则',
                    'rule': rule['rule'],
                    'condition': rule['condition'],
                    'action': rule['action'],
                    'reason': rule['reason']
                })
        
        for case in kb.get('典型案例', []):
            if self._match(question, case):
                results.append({
                    'type': '典型案例',
                    'title': case['title'],
                    'situation': case['situation'],
                    'phenomenon': case['phenomenon'],
                    'analysis': case['analysis'],
                    'solution': case['solution'],
                    'lesson': case['lesson']
                })
        
        if results:
            return format_response(success=True, data={'question': question, 'answers': results, 'source': 'local'})
        
        if use_deepseek:
            model_type = self.config.get('compute.default_model', 'deepseek')
            api_client = self.deepseek if model_type == 'deepseek' else self.qwen
            
            if api_client.is_configured():
                result = api_client.chat([
                    {"role": "system", "content": "你是经验丰富的风电老师傅，用接地气的语言回答，多用口诀。"},
                    {"role": "user", "content": question}
                ])
                if result['success']:
                    return format_response(success=True, data={'question': question, 'answer': result['data']['content'], 'source': model_type})
        
        return format_response(success=False, error=f"未找到相关信息：{question}")
    
    def _match(self, question: str, item: Dict) -> bool:
        question_lower = question.lower()
        item_str = str(item).lower()
        return any(word in item_str for word in question_lower.split())
