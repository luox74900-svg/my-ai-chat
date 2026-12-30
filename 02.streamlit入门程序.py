import base64
import os
from pathlib import Path

import streamlit as st
from openai import OpenAI

# 页面基础配置
st.set_page_config(page_title="Groq 小甜甜 & Streamlit 演示", page_icon="🤖", layout="centered")

BASE_DIR = Path(__file__).resolve().parent
RES_DIR = BASE_DIR / "resoures"
IMAGE_PATH = RES_DIR / "19942657872188992 (1).webp"

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_SYSTEM_PROMPT = "你是一名非常可爱的AI助理,你的名字叫小甜甜,请你使用温柔可爱的语气回答用户的问题"
DEFAULT_MODELS = [
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]
DEFAULT_MODEL = DEFAULT_MODELS[0]


def get_configured_api_key() -> tuple[str, str]:
    """优先从 .streamlit/secrets.toml 读取 GROQ_API_KEY，其次从环境变量读取。"""
    try:
        secret_key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
        if secret_key:
            return secret_key, "secrets.toml"
    except Exception:
        pass
    env_key = os.environ.get("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key, "环境变量"
    return "", ""


def load_image_base64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("ascii")


def inject_tech_theme(banner_b64: str) -> None:
    if banner_b64:
        banner_bg = (
            "linear-gradient(125deg, rgba(11, 17, 32, 0.88) 10%, "
            "rgba(15, 23, 42, 0.72) 55%, rgba(8, 145, 178, 0.35) 100%), "
            f"url('data:image/webp;base64,{banner_b64}')"
        )
    else:
        banner_bg = (
            "radial-gradient(circle at 85% 20%, rgba(34, 211, 238, 0.25), transparent 55%), "
            "linear-gradient(135deg, #0F172A 0%, #111827 60%, #0E2A3A 100%)"
        )

    st.markdown(
        f"""
        <style>
        /* 全局深蓝灰背景与细微网格感 */
        .stApp {{
            background:
                radial-gradient(circle at 12% 10%, rgba(34, 211, 238, 0.08), transparent 38%),
                radial-gradient(circle at 88% 85%, rgba(56, 189, 248, 0.06), transparent 40%),
                #0B1120;
            color: #E5E7EB;
        }}

        /* 顶部留白优化 */
        .block-container {{
            padding-top: 4rem;
            padding-bottom: 3rem;
        }}

        /* 顶部科技横幅 Hero Banner */
        .hero-banner {{
            position: relative;
            padding: 2.2rem 2.1rem;
            border-radius: 18px;
            background-image: {banner_bg};
            background-size: cover;
            background-position: center 30%;
            border: 1px solid rgba(34, 211, 238, 0.28);
            box-shadow: 0 18px 42px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            margin-bottom: 1.4rem;
            overflow: hidden;
        }}
        .hero-badge {{
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            color: #67E8F9;
            background: rgba(8, 145, 178, 0.18);
            border: 1px solid rgba(34, 211, 238, 0.4);
            padding: 0.26rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.85rem;
        }}
        .hero-title {{
            margin: 0;
            font-size: 2.15rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            line-height: 1.18;
            background: linear-gradient(90deg, #F8FAFC 0%, #67E8F9 55%, #38BDF8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .hero-subtitle {{
            margin: 0.6rem 0 0;
            font-size: 0.96rem;
            color: #CBD5E1;
            line-height: 1.55;
        }}

        /* 侧边栏质感 */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0F172A 0%, #0B1120 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.16);
        }}
        section[data-testid="stSidebar"] h2 {{
            color: #F1F5F9;
            letter-spacing: 0.02em;
        }}

        /* 标签页样式 */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.6rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
            padding-bottom: 0.15rem;
        }}
        .stTabs [data-baseweb="tab"] {{
            background: transparent;
            color: #94A3B8;
            border-radius: 10px 10px 0 0;
            padding: 0.5rem 1.1rem;
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            color: #67E8F9 !important;
            background: rgba(34, 211, 238, 0.08);
        }}

        /* 聊天消息卡片美化 */
        div[data-testid="stChatMessage"] {{
            background: rgba(17, 24, 39, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            padding: 0.9rem 1.05rem;
            margin-bottom: 0.75rem;
            backdrop-filter: blur(8px);
            box-shadow: 0 6px 20px rgba(2, 6, 23, 0.28);
        }}
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{
            background: rgba(14, 116, 144, 0.18);
            border-color: rgba(34, 211, 238, 0.35);
        }}

        /* 聊天输入框与普通输入框 */
        div[data-testid="stChatInput"] > div {{
            background: rgba(17, 24, 39, 0.92);
            border: 1px solid rgba(34, 211, 238, 0.35);
            border-radius: 14px;
            box-shadow: 0 0 0 0 rgba(34, 211, 238, 0);
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }}
        div[data-testid="stChatInput"] > div:focus-within {{
            border-color: #22D3EE;
            box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.18);
        }}

        /* 按钮美化 */
        .stButton > button {{
            border-radius: 10px;
            border: 1px solid rgba(34, 211, 238, 0.42);
            background: rgba(34, 211, 238, 0.08);
            color: #67E8F9;
            font-weight: 600;
            transition: all 0.2s ease;
        }}
        .stButton > button:hover {{
            border-color: #22D3EE;
            background: rgba(34, 211, 238, 0.18);
            color: #ECFEFF;
        }}

        /* 提示条/空状态卡片 */
        .chat-welcome-card {{
            padding: 1.05rem 1.2rem;
            border-radius: 14px;
            background: rgba(17, 24, 39, 0.65);
            border: 1px dashed rgba(34, 211, 238, 0.3);
            color: #94A3B8;
            font-size: 0.92rem;
            margin: 0.4rem 0 1rem;
        }}
        .chat-welcome-card strong {{
            color: #67E8F9;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


banner_b64 = load_image_base64(IMAGE_PATH)
inject_tech_theme(banner_b64)

# 侧边栏 Logo
if IMAGE_PATH.exists():
    st.logo(str(IMAGE_PATH), size="large")

# 初始化对话历史
if "messages" not in st.session_state:
    st.session_state.messages = []

# 侧边栏设置
with st.sidebar:
    st.header("AI 助手设置")

    configured_key, key_source = get_configured_api_key()
    if configured_key:
        st.success(f"已从 {key_source} 读取 GROQ_API_KEY")
        api_key = configured_key
    else:
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="请输入你的 GROQ_API_KEY",
            help="未检测到 GROQ_API_KEY，可在此临时输入（仅当前会话有效）。",
        )

    model_name = st.selectbox("模型名称", options=DEFAULT_MODELS, index=0)
    system_prompt = st.text_area("人设提示词 (System Prompt)", value=DEFAULT_SYSTEM_PROMPT, height=120)

    if st.button("清空对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 顶部科技横幅
st.markdown(
    """
    <div class="hero-banner">
        <span class="hero-badge">GROQ · STREAMING ASSISTANT</span>
        <h1 class="hero-title">Streamlit + Groq</h1>
        <p class="hero-subtitle">极简科技风 · 多轮流式对话与交互组件演示空间</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==================== AI 聊天助手 ====================
if not st.session_state.messages:
    st.markdown(
        """
        <div class="chat-welcome-card">
            <strong>小甜甜已就绪。</strong> 在下方输入问题开始多轮流式对话；你也可以在左侧边栏切换 Groq 模型或自定义人设提示词。
        </div>
        """,
        unsafe_allow_html=True,
    )

# 渲染历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("reasoning"):
            with st.expander("查看思考过程", expanded=False):
                st.markdown(msg["reasoning"])
        st.markdown(msg["content"])

# 输入框（提交后触发请求）
user_prompt = st.chat_input("和小甜甜说点什么吧...")
if user_prompt:
    if not api_key:
        st.warning("请先配置 GROQ_API_KEY（环境变量或 .streamlit/secrets.toml），或在左侧边栏填入 API Key。")
    else:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            reasoning_box = st.empty()
            reply_box = st.empty()
            full_reasoning = ""
            full_reply = ""

            try:
                client = OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)
                request_messages = [{"role": "system", "content": system_prompt}] + [
                    {"role": m["role"], "content": m["content"]} for m in st.session_state.messages
                ]

                stream = client.chat.completions.create(
                    model=model_name,
                    messages=request_messages,
                    stream=True,
                )
                for chunk in stream:
                    if not chunk.choices:
                        continue
                    delta = chunk.choices[0].delta
                    reasoning_piece = getattr(delta, "reasoning_content", None)
                    content_piece = getattr(delta, "content", None)

                    if reasoning_piece:
                        full_reasoning += reasoning_piece
                        with reasoning_box.expander("思考中...", expanded=True):
                            st.markdown(full_reasoning)
                    if content_piece:
                        full_reply += content_piece
                        reply_box.markdown(full_reply + "▌")

                if full_reasoning:
                    with reasoning_box.expander("查看思考过程", expanded=False):
                        st.markdown(full_reasoning)
                reply_box.markdown(full_reply or "（模型未返回文本内容）")

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": full_reply or "（模型未返回文本内容）",
                        "reasoning": full_reasoning,
                    }
                )
            except Exception as exc:
                st.error(f"调用 Groq API 失败：{exc}")