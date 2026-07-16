"""
风电综合智能体系统 - Streamlit前端
"""

import streamlit as st
import sys
import os
import base64  # 新增：用于处理本地图片
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from modules.base_utils import ConfigManager, LoggerManager
from modules.kb_manager import KnowledgeBaseManager
from modules.deepseek_client import DeepSeekClient
from modules.qwen_client import QwenClient
from modules.inspection_agent import InspectionAgent
from modules.master_agent import MasterAgent
from modules.safety_agent import SafetyAgent
from modules.knowledge_agent import KnowledgeAgent
from modules.trading_agent import TradingAgent


# --- 设置本地图片为 Favicon (图标) 的函数 ---
def set_local_favicon(image_path="logo.png"):
    """
    设置本地图片为网页图标
    注意：如果图片不存在，会使用默认图标
    """
    try:
        if os.path.exists(image_path):
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
            
            # 使用 HTML 注入来修改图标
            st.markdown(
                f"""
                <link rel="icon" href="data:image/png;base64,{encoded_string}" type="image/png">
                """,
                unsafe_allow_html=True
            )
        else:
            # 如果图片不存在，打印日志（不影响运行）
            pass
    except Exception as e:
        pass


@st.cache_resource
def initialize_components():
    """初始化组件"""
    config_manager = ConfigManager()
    kb_manager = KnowledgeBaseManager(config_manager)
    deepseek_client = DeepSeekClient(config_manager)
    qwen_client = QwenClient(config_manager)
    
    agents = {
        'inspection': InspectionAgent(config_manager, kb_manager, deepseek_client, qwen_client),
        'master': MasterAgent(config_manager, kb_manager, deepseek_client, qwen_client),
        'safety': SafetyAgent(config_manager, kb_manager, deepseek_client, qwen_client),
        'knowledge': KnowledgeAgent(config_manager, kb_manager, deepseek_client, qwen_client),
        'trading': TradingAgent(config_manager, kb_manager, deepseek_client, qwen_client)
    }
    
    return config_manager, kb_manager, deepseek_client, qwen_client, agents


# 页面配置":wind_power:
# page_icon 这里可以先放一个 Emoji 作为备用，真正的图标由下面的 HTML 代码替换
st.set_page_config(
    page_title="润宝风电综合智能体系统",
    page_icon="logo.png", 
    layout="wide"
)

# 应用本地图标 (关键步骤)
set_local_favicon("logo.png")

# 初始化
config_manager, kb_manager, deepseek_client, qwen_client, agents = initialize_components()

# 侧边栏
with st.sidebar:
   
    # --- 在侧边栏也显示一下Logo (可选，为了让Logo在页面里也看得到) ---
    logo_path = "logo.png"
    if os.path.exists(logo_path):
        st.image(logo_path, width=150)  # 宽度设为100-200像素
    else:
       st.info("💡 提示：如果您想显示自定义Logo，请将图片命名为 'logo.png' 并放在本程序同级目录下。")
    
    st.markdown("---")
     # API状态显示
    st.subheader("API 状态")
    if deepseek_client.is_configured():
        st.success("✅ DeepSeek API 已配置")
    else:
        st.warning("⚠️ DeepSeek API 未配置")
    
    if qwen_client.is_configured():
        st.success("✅ 通义千问 API 已配置")
    else:
        st.warning("⚠️ 通义千问 API 未配置")
    compute_mode = st.radio(
        "计算模式",
        ["本地模式", "AI 模式", "混合模式"],
        index=0
    )
    
    use_deepseek = compute_mode in ["AI 模式", "混合模式"]
    
    # 选择AI模型
    if use_deepseek:
        model_choice = st.radio(
            "选择 AI 模型",
            ["DeepSeek", "通义千问"],
            index=0,
            help="选择使用哪个AI模型进行计算"
        )
        
        # 更新配置
        config_manager.config['compute']['default_model'] = 'deepseek' if model_choice == "DeepSeek" else 'qwen'
    
    st.markdown("---")
    
   

# 主内容区
st.title("润宝风电综合智能体系统")

# 功能选择
function_tab = st.sidebar.radio(
    "功能选择",
    ["🔍 运行巡检", "👨‍🏫 老师傅口诀", "⚠️ 安全规程", "📚 专业知识", "💰 电力交易"],
    label_visibility="collapsed"
)

# ==================== 运行巡检 ====================
if function_tab == "🔍 运行巡检":
    st.header("🔍 运行巡检智能助手")
    
    device_name = st.text_input("设备名称", placeholder="例如：风力发电机组")
    
    if st.button("查询", type="primary") and device_name:
        result = agents['inspection'].query_device(device_name, use_deepseek=use_deepseek)
        
        if result['success']:
            data = result['data']
            source_name = {'local': '📖 本地知识库', 'deepseek': '🤖 DeepSeek AI', 'qwen': '🤖 通义千问 AI'}
            st.info(f"数据来源：{source_name.get(data.get('source'), data.get('source'))}")
            
            if 'normal_params' in data:
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("📊 正常参数")
                    for k, v in data['normal_params'].items():
                        st.text(f"• {k}: {v}")
                    st.subheader("⚠️ 故障征兆")
                    for fault, symptoms in data['fault_symptoms'].items():
                        with st.expander(fault):
                            for s in symptoms:
                                st.text(f"  - {s}")
                with col2:
                    st.subheader("📋 历史案例")
                    for case in data['historical_cases']:
                        with st.expander(case['case']):
                            st.text(f"现象：{case['symptom']}")
                            st.text(f"原因：{case['cause']}")
                            st.text(f"处理：{case['solution']}")
                    st.subheader("💡 处理建议")
                    for i, sugg in enumerate(data['handling_suggestions'], 1):
                        st.text(f"{i}. {sugg}")
            elif 'ai_response' in data:
                st.markdown(data['ai_response'])
        else:
            st.error(result['error'])

# ==================== 老师傅口诀 ====================
elif function_tab == "👨‍🏫 老师傅口诀":
    st.header("👨‍🏫 老师傅口诀智能问答")
    
    question = st.text_area("您的问题", placeholder="例如：启动前要注意什么？")
    
    if st.button("提问", type="primary") and question:
        result = agents['master'].ask(question, use_deepseek=use_deepseek)
        
        if result['success']:
            data = result['data']
            source_name = {'local': '📖 本地知识库', 'deepseek': '🤖 DeepSeek AI', 'qwen': '🤖 通义千问 AI'}
            st.info(f"数据来源：{source_name.get(data.get('source'), data.get('source'))}")
            
            if 'answers' in data:
                for ans in data['answers']:
                    st.markdown("---")
                    if ans['type'] == '操作口诀':
                        st.success(f"**🎯 {ans['rule']}**")
                        st.text(f"场景：{ans['scenario']}")
                        st.text(f"解释：{ans['explanation']}")
                    elif ans['type'] == '判断规则':
                        st.warning(f"**⚡ {ans['rule']}**")
                        st.text(f"条件：{ans['condition']}")
                        st.text(f"行动：{ans['action']}")
                    elif ans['type'] == '典型案例':
                        st.error(f"**📌 {ans['title']}**")
                        st.text(f"情况：{ans['situation']}")
                        st.text(f"现象：{ans['phenomenon']}")
                        st.text(f"师傅分析：{ans['analysis']}")
                        st.text(f"解决方案：{ans['solution']}")
                        st.text(f"经验教训：{ans['lesson']}")
            elif 'answer' in data:
                st.markdown(data['answer'])
        else:
            st.error(result['error'])

# ==================== 安全规程 ====================
elif function_tab == "⚠️ 安全规程":
    st.header("⚠️ 安全规程情景式查询助手")
    
    scenario = st.selectbox("选择工作场景", ["高处作业", "检修作业", "电气作业"])
    custom_scenario = st.text_input("或输入其他场景")
    query_scenario = custom_scenario if custom_scenario else scenario
    
    if st.button("查询安全规程", type="primary"):
        result = agents['safety'].query_scenario(query_scenario, use_deepseek=use_deepseek)
        
        if result['success']:
            data = result['data']
            source_name = {'local': '📖 本地知识库', 'local_fuzzy': '🔍 本地模糊匹配', 'deepseek': '🤖 DeepSeek AI', 'qwen': '🤖 通义千问 AI'}
            st.info(f"数据来源：{source_name.get(data.get('source'), data.get('source'))}")
            
            if 'regulations' in data:
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("📜 适用法规")
                    for reg in data['regulations']:
                        st.text(f"• {reg}")
                    st.subheader("📝 审批流程")
                    for step in data['approval_process']:
                        st.text(step)
                with col2:
                    st.subheader("✅ 注意事项")
                    for prec in data['precautions']:
                        st.text(prec)
                    st.subheader("🚨 应急响应")
                    for resp in data['emergency_response']:
                        st.text(resp)
            elif 'safety_info' in data:
                st.markdown(data['safety_info'])
        else:
            st.error(result['error'])

# ==================== 专业知识 ====================
elif function_tab == "📚 专业知识":
    st.header("📚 专业知识问答机器人")
    
    keyword = st.text_input("输入关键词", placeholder="例如：容量系数")
    
    if st.button("查询", type="primary") and keyword:
        result = agents['knowledge'].query(keyword, use_deepseek=use_deepseek)
        
        if result['success']:
            data = result['data']
            source_name = {'local': '📖 本地知识库', 'deepseek': '🤖 DeepSeek AI', 'qwen': '🤖 通义千问 AI'}
            st.info(f"数据来源：{source_name.get(data.get('source'), data.get('source'))}")
            
            if 'results' in data:
                for item in data['results']:
                    st.markdown("---")
                    if item['type'] == '概念':
                        st.success(f"**📘 概念：{item['name']}**")
                        st.text(f"定义：{item['definition']}")
                    elif item['type'] == '政策':
                        st.info(f"**📄 政策：{item['name']}**")
                        st.text(f"内容：{item['content']}")
            elif 'explanation' in data:
                st.markdown(data['explanation'])
        else:
            st.error(result['error'])

# ==================== 电力交易 ====================
elif function_tab == "💰 电力交易":
    st.header("💰 电力交易策略辅助智能体")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        wind_speed = st.number_input("平均风速", min_value=0.0, max_value=30.0, value=8.0, step=0.5)
    with col2:
        load = st.number_input("电网负荷 (%)", min_value=0, max_value=100, value=70, step=5)
    with col3:
        season = st.selectbox("季节", ["春季", "夏季", "秋季", "冬季"])
    
    if st.button("分析交易策略", type="primary"):
        result = agents['trading'].analyze(wind_speed, load, season, use_deepseek=use_deepseek)
        
        if result['success']:
            data = result['data']
            st.subheader("📊 输入数据")
            c1, c2, c3 = st.columns(3)
            c1.metric("风速", f"{data['input']['wind_speed']} m/s")
            c2.metric("负荷", f"{data['input']['load']}%")
            c3.metric("季节", data['input']['season'])
            
            st.subheader("📈 因素分析")
            c1, c2, c3 = st.columns(3)
            with c1:
                st.info("**天气因素**")
                st.text(f"条件：{data['analysis']['weather'].get('condition', '')}")
                st.text(f"价格趋势：{data['analysis']['weather'].get('price_trend', '')}")
            with c2:
                st.warning("**负荷因素**")
                st.text(f"条件：{data['analysis']['load'].get('condition', '')}")
                st.text(f"价格趋势：{data['analysis']['load'].get('price_trend', '')}")
            with c3:
                st.success("**季节因素**")
                st.text(f"特点：{data['analysis']['seasonal'].get('characteristics', '')}")
                st.text(f"价格趋势：{data['analysis']['seasonal'].get('price_trend', '')}")
            
            st.subheader("🎯 综合判断")
            price_trend = data['price_trend']
            trend_colors = {'价格上升': '🔴', '价格下降': '🟢', '价格波动剧烈': '🟡', '价格相对平稳': '🔵'}
            st.markdown(f"### {trend_colors.get(price_trend, '')} 价格趋势：{price_trend}")
            
            strategy = data['recommended_strategy']
            st.info(f"**推荐策略：{strategy['type']}**")
            st.success(f"**行动建议：{strategy['action']}**")
            
            if 'ai_enhancement' in data:
                st.subheader("🤖 AI 增强分析")
                st.markdown(data['ai_enhancement'])
        else:
            st.error(result['error'])

st.markdown("---")
st.markdown("<div style='text-align: center; color: gray;'><small>风电综合智能体系统 v2.0 | 支持 DeepSeek 与 通义千问</small></div>", unsafe_allow_html=True)
