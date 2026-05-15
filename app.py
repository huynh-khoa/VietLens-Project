import streamlit as st
import joblib
from underthesea import word_tokenize
import re

st.set_page_config(
    page_title="VietLens – Phân loại văn bản tiếng Việt",
    page_icon="🔍",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-style: normal !important;
}

#MainMenu, header, footer { visibility: hidden; }

.stApp { background: #eef2fb !important; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #dce4f5 !important;
    border-right: 1px solid #c8d4ee !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.8rem 1.2rem 1.2rem !important;
}
.sidebar-logo {
    font-size: 2rem;
    font-weight: 700;
    font-style: normal !important;
    color: #1e3a8a !important;
    margin: 0 0 0.15rem 0;
    line-height: 1;
}
.sidebar-sub {
    font-size: 0.72rem;
    font-weight: 500;
    color: #5272a8 !important;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 1.6rem;
}
.sidebar-section {
    display: block;
    font-size: 0.68rem;
    font-weight: 700;
    color: #7b96cc !important;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 1.2rem 0 0.6rem 0;
}
.status-pill {
    display: flex;
    align-items: center;
    gap: 9px;
    background: #c8d8f0;
    border: 1px solid #b0c4e8;
    border-radius: 10px;
    padding: 0.55rem 0.85rem;
}
.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}
.status-dot.online  { background: #16a34a; box-shadow: 0 0 5px #16a34a99; }
.status-dot.offline { background: #dc2626; box-shadow: 0 0 5px #dc262699; }
.status-text {
    font-size: 0.82rem;
    font-weight: 600;
    color: #1e3a8a !important;
}
.topic-item {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 0.38rem 0.6rem;
    border-radius: 8px;
    margin-bottom: 2px;
}
.topic-item:hover { background: #c8d8f0; }
.topic-icon { font-size: 0.95rem; width: 20px; text-align: center; }
.topic-name {
    font-size: 0.85rem;
    font-weight: 500;
    color: #2d4f8a !important;
}
.sidebar-footer {
    margin-top: 1.8rem;
    padding-top: 0.9rem;
    border-top: 1px solid #b0c4e8;
    font-size: 0.72rem;
    line-height: 2;
    color: #7b96cc !important;
}

/* ── MAIN ── */
.page-header { padding: 2rem 0 1.4rem; }
.page-title {
    font-size: 2.2rem;
    font-weight: 700;
    font-style: normal !important;
    color: #1e3a8a;
    margin: 0 0 0.3rem 0;
    line-height: 1.2;
    letter-spacing: -0.3px;
}
.page-title span { color: #3b6fd4; }
.page-desc {
    font-size: 0.92rem;
    font-style: normal !important;
    color: #5272a8;
    margin: 0;
}

/* ── PANEL ── */
.panel {
    background: #ffffff;
    border-radius: 16px;
    border: 1px solid #c8d4ee;
    padding: 1.5rem 1.7rem 1.7rem;
}
.panel-title {
    display: block;
    font-size: 0.72rem;
    font-weight: 700;
    color: #7b96cc;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 0 0 1rem 0;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid #edf0f8;
}

/* Ẩn label và input thừa của Streamlit */
.stTextArea label { display: none !important; }
.stTextArea > div > div:first-child:not(:has(textarea)) { display: none !important; }
[data-testid="InputInstructions"] { display: none !important; }

.stTextArea textarea {
    border-radius: 10px !important;
    border: 1.5px solid #c8d4ee !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-size: 0.93rem !important;
    font-style: normal !important;
    line-height: 1.7 !important;
    color: #1e293b !important;
    background: #f7f9fe !important;
    padding: 0.9rem 1rem !important;
    resize: none !important;
    transition: all 0.18s !important;
}
.stTextArea textarea:focus {
    border-color: #3b6fd4 !important;
    background: #ffffff !important;
    box-shadow: 0 0 0 3px rgba(59,111,212,0.1) !important;
}
.stTextArea textarea::placeholder {
    color: #a8bed8 !important;
    font-style: normal !important;
}

/* ── NÚT ── */
.stButton > button {
    width: 100% !important;
    background: #1e3a8a !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    font-style: normal !important;
    letter-spacing: 0.02em !important;
    height: 46px !important;
    margin-top: 0.9rem !important;
    transition: all 0.18s !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    background: #2d4f8a !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(30,58,138,0.25) !important;
}

/* ── KẾT QUẢ ── */
.result-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 300px;
    gap: 10px;
}
.result-empty-icon { font-size: 2.2rem; opacity: 0.3; }
.result-empty-text { font-size: 0.85rem; color: #a8bed8; }

.result-content { animation: fadeUp 0.3s ease; }
@keyframes fadeUp {
    from { opacity:0; transform:translateY(8px); }
    to   { opacity:1; transform:translateY(0); }
}
.result-eyebrow {
    font-size: 0.7rem;
    font-weight: 700;
    color: #7b96cc;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 0 0 0.4rem;
}
.result-main-topic {
    font-size: 2.4rem;
    font-weight: 700;
    font-style: normal !important;
    color: #1e3a8a;
    margin: 0 0 1rem;
    line-height: 1.1;
    display: flex;
    align-items: center;
    gap: 10px;
}
.conf-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 1.3rem;
}
.conf-track {
    flex: 1; height: 7px;
    background: #dce4f5;
    border-radius: 99px;
    overflow: hidden;
}
.conf-fill {
    height: 100%;
    background: #1e3a8a;
    border-radius: 99px;
}
.conf-pct {
    font-size: 0.9rem;
    font-weight: 700;
    color: #1e3a8a;
    min-width: 44px;
    text-align: right;
}
.prob-label {
    font-size: 0.7rem;
    font-weight: 700;
    color: #7b96cc;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 0 0 0.6rem;
}
.prob-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
}
.prob-item {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 0.4rem 0.65rem;
    border-radius: 8px;
    background: #f0f4fc;
    border: 1px solid #dce4f5;
}
.prob-item.hl { background: #dbeafe; border-color: #93c5fd; }
.pi-icon { font-size: 0.88rem; }
.pi-name { font-size: 0.78rem; font-weight: 500; color: #2d4f8a; flex: 1; }
.pi-pct  { font-size: 0.78rem; font-weight: 700; color: #5272a8; }
.pi-pct.hl { color: #1e3a8a; }

details summary {
    font-size: 0.82rem !important;
    color: #7b96cc !important;
    font-weight: 500 !important;
    font-style: normal !important;
}
.page-footer {
    text-align: center;
    font-size: 0.75rem;
    color: #a8bed8;
    padding: 1.8rem 0 1rem;
    border-top: 1px solid #c8d4ee;
    margin-top: 1.5rem;
}
</style>
""", unsafe_allow_html=True)

# ── NHÃN ──
CATEGORIES = {
    0: ("Thể thao",  "⚽"),
    1: ("Công nghệ", "💻"),
    2: ("Giải trí",  "🎬"),
    3: ("Kinh tế",   "📈"),
    4: ("Sức khỏe",  "🏥"),
    5: ("Giáo dục",  "🎓"),
    6: ("Pháp luật", "⚖️"),
}

# ── LOAD MODEL ──
@st.cache_resource
def load_models():
    model = joblib.load("svm_model.pkl")
    tfidf = joblib.load("tfidf_vectorizer.pkl")
    return model, tfidf

model_loaded = False
try:
    model, tfidf = load_models()
    model_loaded = True
except Exception:
    model = tfidf = None

# ── SIDEBAR ──
with st.sidebar:
    st.markdown('<p class="sidebar-logo">VietLens</p>', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-sub">Phân loại văn bản tiếng Việt</p>', unsafe_allow_html=True)
    st.markdown('<span class="sidebar-section">Trạng thái hệ thống</span>', unsafe_allow_html=True)
    if model_loaded:
        st.markdown("""
        <div class="status-pill">
            <div class="status-dot online"></div>
            <span class="status-text">Mô hình hoạt động bình thường</span>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-pill">
            <div class="status-dot offline"></div>
            <span class="status-text">Chưa tìm thấy file model</span>
        </div>""", unsafe_allow_html=True)

    st.markdown('<span class="sidebar-section">Chủ đề hỗ trợ</span>', unsafe_allow_html=True)
    for _, (name, icon) in CATEGORIES.items():
        st.markdown(f"""
        <div class="topic-item">
            <span class="topic-icon">{icon}</span>
            <span class="topic-name">{name}</span>
        </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="sidebar-footer">
        VietLens v1.0 · SVM + TF-IDF<br>
        Khoa Điện tử Viễn thông<br>
        ĐH Bách khoa Đà Nẵng
    </div>""", unsafe_allow_html=True)

# ── HEADER ──
st.markdown("""
<div class="page-header">
    <h1 class="page-title">Phân loại <span>chủ đề</span> văn bản</h1>
    <p class="page-desc">Nhập đoạn văn bản tiếng Việt — hệ thống sẽ tự động xác định chủ đề.</p>
</div>""", unsafe_allow_html=True)

# ── TIỀN XỬ LÝ ──
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return word_tokenize(text, format="text")

# ── 2 CỘT ──
col_left, col_right = st.columns([1.1, 0.9], gap="large")

with col_left:
    st.markdown('<div class="panel"><span class="panel-title">Nội dung văn bản</span>', unsafe_allow_html=True)
    input_text = st.text_area(
        label="van_ban",
        height=310,
        placeholder="Dán nội dung bài báo vào đây...\n\nVí dụ: Đội tuyển Việt Nam đã giành chiến thắng 3–0 trong trận đấu thuộc vòng loại AFF Cup tối qua...",
        label_visibility="collapsed"
    )
    classify_btn = st.button("Phân loại văn bản →", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── XỬ LÝ ──
if classify_btn:
    if not input_text.strip():
        with col_left:
            st.warning("⚠️ Vui lòng nhập nội dung văn bản.")
    elif not model_loaded:
        with col_left:
            st.error("❌ Chưa nạp được model.")
    else:
        with st.spinner("Đang phân tích..."):
            clean_text    = preprocess_text(input_text)
            text_vector   = tfidf.transform([clean_text])
            prediction    = model.predict(text_vector)[0]
            probabilities = model.predict_proba(text_vector)[0]
            confidence    = probabilities[prediction] * 100
            label_name, label_icon = CATEGORIES[prediction]
        st.session_state["result"] = {
            "prediction":    prediction,
            "label_name":    label_name,
            "label_icon":    label_icon,
            "confidence":    confidence,
            "probabilities": probabilities,
            "clean_text":    clean_text,
        }

result_data = st.session_state.get("result", None)

with col_right:
    st.markdown('<div class="panel"><span class="panel-title">Kết quả phân loại</span>', unsafe_allow_html=True)

    if result_data is None:
        st.markdown("""
        <div class="result-empty">
            <span class="result-empty-icon">🔍</span>
            <span class="result-empty-text">Kết quả sẽ hiển thị ở đây</span>
        </div>""", unsafe_allow_html=True)
    else:
        r = result_data
        grid = ""
        for idx, (name, icon) in CATEGORIES.items():
            pct = round(float(r["probabilities"][idx]) * 100, 1)
            hl  = "hl" if idx == r["prediction"] else ""
            grid += f"""<div class="prob-item {hl}">
                <span class="pi-icon">{icon}</span>
                <span class="pi-name">{name}</span>
                <span class="pi-pct {hl}">{pct}%</span>
            </div>"""

        st.markdown(f"""
        <div class="result-content">
            <p class="result-eyebrow">Chủ đề được phát hiện</p>
            <div class="result-main-topic">
                <span>{r["label_icon"]}</span>{r["label_name"]}
            </div>
            <div class="conf-row">
                <div class="conf-track">
                    <div class="conf-fill" style="width:{int(r['confidence'])}%"></div>
                </div>
                <span class="conf-pct">{r['confidence']:.1f}%</span>
            </div>
            <p class="prob-label">Phân phối xác suất</p>
            <div class="prob-grid">{grid}</div>
        </div>""", unsafe_allow_html=True)

        with st.expander("Xem văn bản sau tách từ"):
            st.code(r["clean_text"], language=None)

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("""
<div class="page-footer">
    VietLens · Đồ án Trí tuệ Nhân tạo · Khoa Điện tử Viễn thông · ĐH Bách khoa Đà Nẵng
</div>""", unsafe_allow_html=True)
