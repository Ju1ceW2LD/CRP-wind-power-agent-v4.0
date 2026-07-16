"""
电力交易策略辅助智能体
"""

from typing import Dict, Any, List
from .base_utils import ConfigManager, LoggerManager, format_response
from .kb_manager import KnowledgeBaseManager
from .deepseek_client import DeepSeekClient
from .qwen_client import QwenClient


class TradingAgent:
    """电力交易智能体"""
    
    def __init__(self, config_manager: ConfigManager, 
                 kb_manager: KnowledgeBaseManager,
                 deepseek_client: DeepSeekClient,
                 qwen_client: QwenClient):
        self.config = config_manager
        self.kb_manager = kb_manager
        self.deepseek = deepseek_client
        self.qwen = qwen_client
        self.logger = LoggerManager.get_logger("TradingAgent")
    
    def analyze(self, wind_speed: float, load: float, season: str, use_deepseek: bool = False) -> Dict[str, Any]:
        """分析交易策略"""
        kb = self.kb_manager.get_kb('trading')
        price_factors = kb.get('price_factors', {})
        
        # 分析各因素
        weather_analysis = self._analyze_weather(wind_speed, price_factors.get('weather', {}))
        load_analysis = self._analyze_load(load, price_factors.get('load', {}))
        seasonal_analysis = self._analyze_season(season, price_factors.get('seasonal', {}))
        
        # 综合判断
        price_trend = self._determine_price_trend([weather_analysis, load_analysis, seasonal_analysis])
        strategies = kb.get('trading_strategies', {})
        recommended_strategy = self._recommend_strategy(price_trend, strategies)
        
        result_data = {
            'input': {'wind_speed': wind_speed, 'load': load, 'season': season},
            'analysis': {'weather': weather_analysis, 'load': load_analysis, 'seasonal': seasonal_analysis},
            'price_trend': price_trend,
            'recommended_strategy': recommended_strategy,
            'source': 'local'
        }
        
        if use_deepseek:
            model_type = self.config.get('compute.default_model', 'deepseek')
            api_client = self.deepseek if model_type == 'deepseek' else self.qwen
            
            if api_client.is_configured():
                ai_result = self._get_ai_enhancement(result_data, strategies, api_client)
                if ai_result['success']:
                    result_data['ai_enhancement'] = ai_result['data']['content']
                    result_data['source'] = f'hybrid_{model_type}'
        
        return format_response(success=True, data=result_data)
    
    def _analyze_weather(self, wind_speed: float, weather_rules: Dict) -> Dict:
        if wind_speed > 12:
            return weather_rules.get('high_wind', {})
        elif wind_speed < 5:
            return weather_rules.get('low_wind', {})
        return {'condition': f'风速正常 ({wind_speed} m/s)', 'price_trend': '价格平稳', 'strategy': '正常交易'}
    
    def _analyze_load(self, load: float, load_rules: Dict) -> Dict:
        if load > 85:
            return load_rules.get('high_load', {})
        elif load < 50:
            return load_rules.get('low_load', {})
        return {'condition': f'负荷正常 ({load}%)', 'price_trend': '价格平稳', 'strategy': '正常交易'}
    
    def _analyze_season(self, season: str, seasonal_rules: Dict) -> Dict:
        for key, value in seasonal_rules.items():
            if key in season or season in key:
                return value
        return {'condition': '一般季节', 'price_trend': '价格平稳', 'strategy': '按常规策略操作'}
    
    def _determine_price_trend(self, analyses: List[Dict]) -> str:
        trends = [a.get('price_trend', '') for a in analyses]
        if '价格上升' in trends and '价格下降' not in trends:
            return '价格上升'
        elif '价格下降' in trends and '价格上升' not in trends:
            return '价格下降'
        elif '价格波动剧烈' in trends:
            return '价格波动剧烈'
        return '价格相对平稳'
    
    def _recommend_strategy(self, price_trend: str, strategies: Dict) -> Dict:
        if price_trend == '价格上升':
            return {'type': '现货市场', 'description': strategies.get('spot_market', {}).get('description', ''), 'action': '建议增加出力，参与现货市场获取高价收益'}
        elif price_trend == '价格下降':
            return {'type': '中长期合同', 'description': strategies.get('long_term', {}).get('description', ''), 'action': '建议签订中长期合同，锁定基础收益'}
        return {'type': '多元化策略', 'description': '结合中长期和现货市场', 'action': '建议采用多元化交易策略'}
    
    def _get_ai_enhancement(self, analysis_data: Dict, strategies: Dict, api_client) -> Dict:
        return api_client.chat([
            {"role": "system", "content": "你是电力交易专家，请根据分析结果提供详细建议。"},
            {"role": "user", "content": f"当前分析：{analysis_data}，请给出详细交易建议。"}
        ])
