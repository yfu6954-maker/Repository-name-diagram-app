import streamlit as st
import matplotlib.pyplot as plt
import math
import re
from io import BytesIO

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False

st.set_page_config(
    page_title="AI 圖表生成工具",
    page_icon="🧭",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}
.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 0.3rem;
}
.sub-title {
    color: #5b6470;
    font-size: 18px;
    margin-bottom: 1.2rem;
}
.card {
    background: #f8fafc;
    padding: 16px 18px;
    border-radius: 16px;
    border: 1px solid #e5e7eb;
    margin-bottom: 12px;
}
.small-label {
    font-size: 14px;
    color: #6b7280;
    margin-bottom: 4px;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">AI 圖表生成工具</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">輸入一段文字，自動產生流程圖、因果圖或心智圖</div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("設定")
    auto_mode = st.toggle("自動判斷圖類型", value=True)
    manual_type = st.selectbox(
        "手動指定圖類型",
        ["心智圖", "流程圖", "因果圖"],
        disabled=auto_mode
    )
    fig_scale = st.slider("圖表大小", 6, 12, 8)
    dpi_value = st.slider("下載解析度 DPI", 150, 500, 300, step=50)

    st.markdown("---")
    st.caption("輸入範例")
    st.code("資料蒐集 → 數據清理 → 分析 → 結論")
    st.code("原因：租金上升、人流減少\n影響：空租增加、商圈衰退")
    st.code("逢甲商圈問題包含租金、人流、競爭、交通、政策")

col1, col2 = st.columns([1, 1.1], gap="large")

with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="small-label">輸入內容</div>', unsafe_allow_html=True)
    text = st.text_area(
        "請輸入一段文字",
        height=220,
        label_visibility="collapsed",
        placeholder="例如：逢甲商圈問題包含租金上升、人流減少、競爭增加、交通混亂"
    )
    generate = st.button("生成圖表", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("**支援圖表類型**")
    st.markdown("1. 心智圖：概念發散")
    st.markdown("2. 流程圖：步驟順序")
    st.markdown("3. 因果圖：原因與影響")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    output_box = st.container()


def detect_type(text: str) -> str:
    if "→" in text:
        return "flow"
    if "原因" in text and "影響" in text:
        return "cause"
    return "mind"


def wrap_label(text: str, width: int = 8) -> str:
    return "\n".join(text[i:i + width] for i in range(0, len(text), width))


def draw_mind(text: str, size: int):
    nodes = re.split("[、，,]", text)
    nodes = [n.strip() for n in nodes if n.strip()]

    center = "主題"
    if "包含" in text:
        center = text.split("包含")[0].strip()
        nodes = [n.strip() for n in re.split("[、，,]", text.split("包含", 1)[1]) if n.strip()]
    elif len(nodes) > 0:
        center = nodes[0]
        nodes = nodes[1:] if len(nodes) > 1 else ["重點1", "重點2", "重點3"]

    if len(nodes) < 3:
        nodes = ["租金", "人流", "競爭", "交通", "政策"]

    fig, ax = plt.subplots(figsize=(size, size))
    colors = ["#dbeafe", "#dcfce7", "#fee2e2", "#fef3c7", "#ede9fe", "#fce7f3"]
    radius = 2.8 if len(nodes) <= 5 else 3.2
    angle_step = 360 / len(nodes)

    ax.text(
        0, 0, wrap_label(center, 6),
        ha="center", va="center", fontsize=14,
        bbox=dict(boxstyle="round,pad=0.6", fc="#fde68a", ec="#d97706", lw=1.5)
    )

    for i, node in enumerate(nodes[:6]):
        angle = math.radians(i * angle_step)
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        ax.plot([0, x], [0, y], linewidth=1.4, color="#6b7280")
        ax.text(
            x, y, wrap_label(node, 6),
            ha="center", va="center", fontsize=12,
            bbox=dict(boxstyle="round,pad=0.45", fc=colors[i % len(colors)], ec="#64748b", lw=1.2)
        )

    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-4.2, 4.2)
    ax.axis("off")
    return fig


def draw_flow(text: str, size: int):
    steps = [s.strip() for s in text.split("→") if s.strip()]
    if len(steps) < 2:
        steps = ["開始", "處理", "完成"]

    fig, ax = plt.subplots(figsize=(size + 1, 2.8))
    x_gap = 2.4

    for i, step in enumerate(steps):
        x = i * x_gap
        fill = "#dbeafe" if i == 0 else "#dcfce7" if i == len(steps) - 1 else "#f8fafc"
        ax.text(
            x, 0, wrap_label(step, 6),
            ha="center", va="center", fontsize=12,
            bbox=dict(boxstyle="round,pad=0.5", fc=fill, ec="#64748b", lw=1.2)
        )
        if i < len(steps) - 1:
            ax.annotate(
                "",
                xy=(x + 1.15, 0),
                xytext=(x + 0.65, 0),
                arrowprops=dict(arrowstyle="->", lw=1.6, color="#6b7280")
            )

    ax.set_xlim(-1, max(4, (len(steps) - 1) * x_gap + 1.5))
    ax.set_ylim(-1.2, 1.2)
    ax.axis("off")
    return fig


def draw_cause(text: str, size: int):
    cause = re.findall(r"原因[:：](.*)", text)
    effect = re.findall(r"影響[:：](.*)", text)

    left = [x.strip() for x in re.split("[、，,]", cause[0])] if cause else []
    right = [x.strip() for x in re.split("[、，,]", effect[0])] if effect else []

    if not left:
        left = ["租金上升", "人流減少"]
    if not right:
        right = ["空租增加", "商圈衰退"]

    fig, ax = plt.subplots(figsize=(size + 1, 4.8))

    ax.text(
        0, 0, "核心問題",
        ha="center", va="center", fontsize=13,
        bbox=dict(boxstyle="round,pad=0.6", fc="#fde68a", ec="#d97706", lw=1.5)
    )

    left_y = list(range(len(left)))
    right_y = list(range(len(right)))

    left_y = [y - (len(left) - 1) / 2 for y in left_y]
    right_y = [y - (len(right) - 1) / 2 for y in right_y]

    for i, item in enumerate(left):
        ax.text(
            -3.2, left_y[i], wrap_label(item, 6),
            ha="center", va="center", fontsize=11.5,
            bbox=dict(boxstyle="round,pad=0.45", fc="#dbeafe", ec="#64748b", lw=1.2)
        )
        ax.plot([-2.2, -0.7], [left_y[i], 0], color="#6b7280", lw=1.3)

    for i, item in enumerate(right):
        ax.text(
            3.2, right_y[i], wrap_label(item, 6),
            ha="center", va="center", fontsize=11.5,
            bbox=dict(boxstyle="round,pad=0.45", fc="#dcfce7", ec="#64748b", lw=1.2)
        )
        ax.plot([0.7, 2.2], [0, right_y[i]], color="#6b7280", lw=1.3)

    ax.set_xlim(-5, 5)
    ax.set_ylim(-3, 3)
    ax.axis("off")
    return fig


def fig_to_bytes(fig, dpi_value: int):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=dpi_value, bbox_inches="tight")
    buf.seek(0)
    return buf


if generate:
    with output_box:
        if not text.strip():
            st.warning("請先輸入文字")
        else:
            chart_type = detect_type(text) if auto_mode else {
                "心智圖": "mind",
                "流程圖": "flow",
                "因果圖": "cause"
            }[manual_type]

            if chart_type == "flow":
                fig = draw_flow(text, fig_scale)
                chart_name = "流程圖"
            elif chart_type == "cause":
                fig = draw_cause(text, fig_scale)
                chart_name = "因果圖"
            else:
                fig = draw_mind(text, fig_scale)
                chart_name = "心智圖"

            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown(f"**生成結果：{chart_name}**")
            st.pyplot(fig)

            img_bytes = fig_to_bytes(fig, dpi_value)
            st.download_button(
                label="下載圖片 PNG",
                data=img_bytes,
                file_name="diagram.png",
                mime="image/png",
                use_container_width=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
