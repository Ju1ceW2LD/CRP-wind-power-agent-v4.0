"""
知识库管理模块
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List
from .base_utils import ConfigManager, LoggerManager


class KnowledgeBaseManager:
    """知识库管理器"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config = config_manager
        self.logger = LoggerManager.get_logger("KnowledgeBase")
        self.knowledge_bases = {}
        self._load_all_knowledge_bases()
    
    def _load_all_knowledge_bases(self):
        """加载所有知识库"""
        kb_files = {
            'inspection': 'knowledge_base/inspection_data.json',
            'master_rules': 'knowledge_base/master_rules.json',
            'safety': 'knowledge_base/safety_rules.json',
            'knowledge': 'knowledge_base/professional_knowledge.json',
            'trading': 'data/trading_rules.json'
        }
        
        for kb_name, kb_path in kb_files.items():
            try:
                self.knowledge_bases[kb_name] = self._load_knowledge_base(kb_path)
                self.logger.info(f"成功加载知识库: {kb_name}")
            except Exception as e:
                self.logger.error(f"加载知识库失败 {kb_name}: {e}")
                self.knowledge_bases[kb_name] = {}
    
    def _load_knowledge_base(self, file_path: str) -> Dict[str, Any]:
        """加载知识库文件"""
        path = Path(file_path)
        if not path.exists():
            return {}
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_kb(self, kb_name: str) -> Dict[str, Any]:
        """获取知识库"""
        return self.knowledge_bases.get(kb_name, {})
