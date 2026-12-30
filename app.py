import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import streamlit.components.v1 as components
import urllib.parse
from datetime import datetime, date, time as dt_time, timedelta
import pytz
import requests
import plotly.express as px
import time
import random
import re
import io
import hashlib
import hmac
import secrets
import logging
import os
import concurrent.futures
import json
import threading
import unicodedata
import html as html_lib

# --- THƯ VIỆN ĐỊNH DẠNG SHEET ---
from gspread_formatting import *

# ================= CẤU HÌNH HỆ THỐNG =================
st.set_page_config(page_title="PHÒNG NỘI DUNG SỐ & TRUYỀN THÔNG", page_icon="🏢", layout="wide")

# --- GIAO DIỆN MODERN SWISS STUDIO (SÁNG TẠO / AGENCY SỐ) ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@500;600;700&display=swap');

:root {
    --bg-canvas: #F4F5F2;
    --bg-surface: #FFFFFF;
    --bg-subtle: #EAECE6;
    --ink: #18181B;
    --ink-muted: #52525B;
    --emerald: #065F46;
    --emerald-hover: #047857;
    --emerald-soft: #ECFDF5;
    --marker: #FACC15;
    --marker-soft: #FEF9C3;
    --danger: #DC2626;
    --danger-soft: #FEF2F2;
}

/* Chống làm mờ màn hình khi Reload/Fragment */
[data-stale="true"], div[data-stale="true"] {
    opacity: 1 !important;
    filter: none !important;
    transition: none !important;
    pointer-events: auto !important;
}

/* Nền & Bộ chữ gốc (Không đụng vào font Material Icons của Streamlit) */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background-color: var(--bg-canvas) !important;
    color: var(--ink) !important;
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
p, li, label, input, textarea, select, td, th, button {
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}
h1, h2, h3, h4, h5, h6,
[data-testid="stHeadingWithActionElements"] * {
    font-family: 'Bricolage Grotesque', sans-serif !important;
    letter-spacing: -0.025em !important;
    color: var(--ink) !important;
}
h1 {
    font-weight: 800 !important;
    font-size: 2rem !important;
}

/* Sidebar phong cách Studio viền mực */
section[data-testid="stSidebar"] {
    background-color: var(--bg-subtle) !important;
    border-right: 1.5px solid var(--ink) !important;
}
section[data-testid="stSidebar"] .stAlert {
    background-color: var(--bg-surface) !important;
    border: 1.5px solid var(--ink) !important;
    border-radius: 6px !important;
    box-shadow: 3px 3px 0px var(--ink) !important;
}

/* Tabs điều hướng sắc nét */
div[data-baseweb="tab-list"] {
    gap: 6px !important;
    border-bottom: 2px solid var(--ink) !important;
    padding-bottom: 0 !important;
}
button[data-baseweb="tab"] {
    font-family: 'Bricolage Grotesque', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    color: var(--ink-muted) !important;
    background: transparent !important;
    border: 1.5px solid transparent !important;
    border-bottom: none !important;
    border-radius: 6px 6px 0 0 !important;
    padding: 8px 14px !important;
    transition: all 0.12s ease !important;
}
button[data-baseweb="tab"]:hover {
    background: var(--bg-surface) !important;
    color: var(--ink) !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    background: var(--marker) !important;
    color: var(--ink) !important;
    border: 1.5px solid var(--ink) !important;
    border-bottom: 2px solid var(--marker) !important;
}
div[data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Thẻ KPI Metric kiểu Swiss */
[data-testid="stMetric"] {
    background: var(--bg-surface) !important;
    border: 1.5px solid var(--ink) !important;
    border-radius: 6px !important;
    padding: 10px 14px !important;
    box-shadow: 3px 3px 0px var(--ink) !important;
}
[data-testid="stMetricLabel"] p {
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    color: var(--ink-muted) !important;
    text-transform: uppercase;
    letter-spacing: 0.02em;
}
[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 1.45rem !important;
    color: var(--ink) !important;
}

/* Nút bấm phẳng, viền mực & đổ bóng cứng khi di chuột */
.stButton > button,
.stLinkButton > a,
.stDownloadButton > button,
.stFormSubmitButton > button {
    border-radius: 6px !important;
    border: 1.5px solid var(--ink) !important;
    font-weight: 600 !important;
    transition: transform 0.1s ease, box-shadow 0.1s ease !important;
}
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"],
.stLinkButton > a[kind="primary"] {
    background-color: var(--emerald) !important;
    color: #FFFFFF !important;
    box-shadow: 2px 2px 0px var(--ink) !important;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover,
.stLinkButton > a[kind="primary"]:hover {
    background-color: var(--emerald-hover) !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 3px 3px 0px var(--ink) !important;
}
.stButton > button[kind="secondary"],
.stLinkButton > a[kind="secondary"] {
    background-color: var(--bg-surface) !important;
    color: var(--ink) !important;
}
.stButton > button[kind="secondary"]:hover,
.stLinkButton > a[kind="secondary"]:hover {
    background-color: var(--marker-soft) !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 2px 2px 0px var(--ink) !important;
}

/* Expander, Container viền mực, Input & Dialog */
div[data-testid="stExpander"],
div[data-testid="stVerticalBlockBorderWrapper"] > div {
    border: 1.5px solid var(--ink) !important;
    border-radius: 8px !important;
    background: var(--bg-surface) !important;
}
div[data-testid="stDialog"] > div[role="dialog"] {
    border: 2px solid var(--ink) !important;
    border-radius: 10px !important;
    box-shadow: 6px 6px 0px var(--ink) !important;
    background: var(--bg-canvas) !important;
}
input, textarea, div[data-baseweb="select"] > div {
    border-radius: 6px !important;
}

/* === KHỐI HIỂN THỊ KÍP TRỰC (VỎ TRỰC SỐ + TODAY IN 2) === */
.crew-board {
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 12px;
    margin: 8px 0 14px 0;
}
@media (max-width: 960px) {
    .crew-board { grid-template-columns: 1fr; }
}
.crew-panel {
    background: var(--bg-surface);
    border: 1.5px solid var(--ink);
    border-radius: 8px;
    padding: 12px 14px;
    box-shadow: 3px 3px 0px var(--ink);
}
.crew-panel-hdr {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid var(--ink);
    padding-bottom: 6px;
    margin-bottom: 10px;
}
.crew-panel-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800;
    font-size: 0.92rem;
    text-transform: uppercase;
    letter-spacing: 0.02em;
    color: var(--ink);
}
.crew-count-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    background: var(--marker);
    color: var(--ink);
    border: 1px solid var(--ink);
    padding: 2px 7px;
    border-radius: 4px;
}
.crew-count-pill.emerald {
    background: var(--emerald);
    color: #FFFFFF;
}
.crew-lead-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 8px;
}
.crew-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--bg-canvas);
    border: 1px solid var(--ink);
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 12.5px;
    line-height: 1.25;
}
.crew-chip.btv-chip {
    background: var(--emerald-soft);
    border-color: var(--emerald);
}
.crew-chip.t2-main {
    background: var(--marker-soft);
    border-color: var(--ink);
}
.crew-role-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    font-weight: 700;
    color: var(--ink-muted);
    text-transform: uppercase;
}
.crew-chip.btv-chip .crew-role-tag {
    color: var(--emerald);
}
.crew-name-val {
    font-weight: 700;
    color: var(--ink);
}
.crew-section-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    font-weight: 700;
    color: var(--ink-muted);
    text-transform: uppercase;
    margin: 6px 0 5px 0;
}

/* === BẢNG CUỘN TIMELINE & META PLANNER (SWISS STUDIO) === */
.meta-planner-wrap {
    border: 1.5px solid var(--ink);
    border-radius: 8px;
    background: var(--bg-surface);
    max-height: 640px;
    overflow: auto;
    box-shadow: 4px 4px 0px var(--ink);
}
.meta-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 13px;
}
.meta-table thead th {
    position: sticky;
    top: 0;
    z-index: 20;
    background: var(--bg-subtle);
    color: var(--ink);
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700;
    padding: 12px 10px;
    border-bottom: 2px solid var(--ink);
    border-right: 1px solid #D4D4D8;
    text-align: center;
    min-width: 195px;
}
.meta-table thead th.time-col-hdr {
    position: sticky;
    left: 0;
    z-index: 30;
    min-width: 96px;
    max-width: 96px;
    background: var(--marker);
    border-right: 2px solid var(--ink);
}
.meta-table tbody td {
    padding: 6px 8px;
    border-bottom: 1px solid #E4E4E7;
    border-right: 1px solid #E4E4E7;
    vertical-align: top;
    background: var(--bg-surface);
}
.meta-table tbody tr.slot-busy td {
    background: #FAFAF8;
}
.meta-table tbody td.time-cell {
    position: sticky;
    left: 0;
    z-index: 10;
    background: var(--bg-canvas);
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    color: var(--ink);
    text-align: center;
    vertical-align: middle;
    border-right: 2px solid var(--ink);
    font-size: 12px;
}
.meta-card {
    background: var(--bg-surface);
    border: 1.5px solid var(--ink);
    border-left: 5px solid var(--emerald);
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 6px;
    text-align: left;
}
.meta-card.conflict {
    border: 1.5px solid var(--danger) !important;
    border-left: 5px solid var(--danger) !important;
    background: var(--danger-soft) !important;
}
.meta-card.cross-warn {
    border: 1.5px solid #EA580C !important;
    border-left: 5px solid #EA580C !important;
    background: #FFF7ED !important;
}
.meta-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4px;
    font-size: 11.5px;
    font-weight: 700;
}
.meta-time-badge {
    font-family: 'JetBrains Mono', monospace;
    background: var(--marker);
    color: var(--ink);
    border: 1px solid var(--ink);
    padding: 1px 6px;
    border-radius: 4px;
    font-weight: 700;
}
.meta-time-badge.conflict-badge {
    background: var(--danger);
    color: #FFFFFF;
    border-color: var(--danger);
}
.meta-card-title {
    font-weight: 600;
    color: var(--ink);
    font-size: 12.5px;
    line-height: 1.35;
    margin-bottom: 4px;
    word-break: break-word;
}
.meta-card-sub {
    font-size: 11px;
    color: var(--ink-muted);
    display: flex;
    justify-content: space-between;
    gap: 4px;
    flex-wrap: wrap;
}
.slot-empty-pill {
    color: #A1A1AA;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    text-align: center;
    padding: 6px 2px;
    border: 1px dashed #D4D4D8;
    border-radius: 4px;
}
.slot-cooldown-pill {
    color: #92400E;
    background: var(--marker-soft);
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    text-align: center;
    padding: 5px 4px;
    border: 1px dashed #CA8A04;
    border-radius: 4px;
}

/* === DANH SÁCH THẺ TIN BÀI TƯƠNG TÁC (SWISS STUDIO) === */
.post-list-container {
    max-height: 600px;
    overflow-y: auto;
    padding-right: 8px;
}
.post-card-row {
    background: var(--bg-surface);
    border: 1.5px solid var(--ink);
    border-left: 6px solid var(--ink);
    border-radius: 6px;
    padding: 10px 12px;
    margin-bottom: 8px;
    transition: transform 0.12s ease, box-shadow 0.12s ease;
}
.post-card-row:hover {
    transform: translate(-1px, -1px);
    box-shadow: 3px 3px 0px var(--ink);
}
.post-card-row.urgent {
    border: 1.5px solid var(--danger) !important;
    border-left: 6px solid var(--danger) !important;
    background: var(--danger-soft) !important;
}
.post-card-row.approved {
    border-left: 6px solid var(--emerald) !important;
    background: var(--emerald-soft) !important;
}
.urgent-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    background: var(--danger);
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    margin-top: 4px;
}
.plat-chip {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 10.5px;
    font-weight: 700;
    color: #FFFFFF;
    margin-right: 4px;
    margin-bottom: 2px;
    border: 1px solid rgba(24,24,27,0.2);
}
.ai-mini-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 10.5px;
    font-weight: 700;
    margin-top: 3px;
    border: 1px solid var(--ink);
}
.selected-item {
    border: 2px solid var(--ink) !important;
    background-color: var(--marker-soft) !important;
    box-shadow: 4px 4px 0px var(--ink) !important;
}
</style>
""", unsafe_allow_html=True)

SHEET_MAIN = str(st.secrets.get("sheet_main", os.getenv("SHEET_MAIN", "HeThongQuanLy"))).strip()
SHEET_TRUCSO = "VoTrucSo"
LINK_VO_TRUC_SO = "https://docs.google.com/spreadsheets/d/1WYfdY8OIVWPD-N5xZD36B3v7MV_XFjHXj_v9UZXK0ZI/edit?gid=1107365160#gid=1107365160"
LINK_LICH_BTV_TCSX = "https://docs.google.com/spreadsheets/d/1IFbxenXl7PehWc3Q0L35DHkkUVyEBGXaV7JSRKHMSn8/edit?gid=387062810#gid=387062810"
LINK_LICH_LDP = "https://docs.google.com/spreadsheets/d/1IFbxenXl7PehWc3Q0L35DHkkUVyEBGXaV7JSRKHMSn8/edit?gid=570145520#gid=570145520"
LINK_KHUNG_LPS = "https://docs.google.com/spreadsheets/d/1WfZledcegY7E0Vqm0gEX9kjczx0JxnYv/edit?gid=1508530487#gid=1508530487"

VN_TZ = pytz.timezone("Asia/Ho_Chi_Minh")
def get_vn_time(): return datetime.now(VN_TZ)
def get_vn_today(): return get_vn_time().date()

# KHÓA BẢO VỆ CHỐNG GHI ĐÈ KHI NHẬP LIỆU NHANH
SHEET_LOCK = threading.Lock()
LAST_GSHEET_ERROR = ""

# --- LÕI AI GROQ & BỘ NHỚ DỰ PHÒNG CHỐNG SẬP APP ---
logger = logging.getLogger("vietnam_today")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

def get_ai_api_key():
    try:
        key = str(st.secrets.get("groq_api_key", os.getenv("GROQ_API_KEY", ""))).strip()
        return key if key else ""
    except Exception:
        return str(os.getenv("GROQ_API_KEY", "")).strip()

@st.cache_resource
def init_ai_engine():
    return {
        "cache": {},
        "queue": set(),
        "executor": concurrent.futures.ThreadPoolExecutor(max_workers=5),
        "backup_users": pd.DataFrame(),
        "backup_trucso": {},
        "backup_app_data": None,
        "optimistic_posts": [],
        "added_order": {}
    }

AI_ENGINE = init_ai_engine()

def _call_api(text, api_key, model_name, today_str):
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    system_prompt = f"""Bạn là Thư ký tòa soạn kỳ cựu của kênh Vietnam Today (VTV International). 
Hôm nay là ngày {today_str}.

QUY TẮC CỐT LÕI VỀ DANH XƯNG & THỜI SỰ (BẮT BUỘC TUÂN THỦ):
1. Luôn luôn update tin tức, thông tin mới nhất, tránh bị nhầm, lạc hậu, lỗi thời.
2. Về Lãnh đạo quốc tế & Sự kiện ngoại giao mới: 
   - Không được dùng kiến thức lịch sử cũ để phủ nhận các chuyến thăm, hội đàm hay thỏa thuận nâng cấp quan hệ ngoại giao mới trong bản tin.
   - Nếu bản tin nói về một thỏa thuận ngoại giao/hội đàm cụ thể hoặc một sự kiện mới, hãy mặc định BTV đang cập nhật từ nguồn thông tấn chính thức, tuyệt đối không bắt lỗi 'không có bằng chứng'.
3. Phạm vi rà soát trọng tâm:
   - Tập trung bắt lỗi: Chính tả tiếng Anh/tiếng Việt, ngữ pháp, câu cú lủng củng, format ngày tháng chuẩn quốc tế (có thể chỉ có ngày tháng, hoặc ngày tháng năm), danh xưng tên riêng tiếng Việt không dấu nhưng viết cách, viết hoa (Ví dụ: Ha Noi, Viet Nam,...).
   - Cảnh báo rủi ro nếu có yếu tố xuyên tạc chủ quyền biển đảo, chính trị, tôn giáo, phân biệt đối xử.
   - Thêm cảnh báo nếu nội dung phi logic hoặc cách viết chưa tốt, từ ngữ lặp hoặc sai sót... kèm gợi ý cách sửa."""

    user_prompt = f"""
    Rà soát nội dung tin tức/bài đăng MXH dưới đây của Vietnam Today:
    
    YÊU CẦU:
    - Nếu nội dung chuẩn xác, không có lỗi ngữ pháp/chính tả nghiêm trọng, trả đúng 1 câu duy nhất: "Nội dung ít rủi ro".
    - Nếu cần sửa: Gạch đầu dòng ngắn gọn lỗi chính tả/ngữ pháp, các lỗi hoặc nhận xét khác, và kèm theo cách sửa. Không dài dòng khen ngợi, không bịa đặt hoặc bắt lỗi sai kiến thức thời sự mới.

    NỘI DUNG CẦN RÀ SOÁT:
    {text}
    """
    
    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 4096
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    for attempt in range(3):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 400 and "model_decommissioned" in response.text:
                payload["model"] = "llama-3.3-70b-versatile"
                response = requests.post(url, headers=headers, json=payload, timeout=30)
            if response.status_code == 429:
                if attempt < 2:
                    time.sleep(1.5 ** (attempt + 1))
                    continue
                return "⚠️ Băng thông AI đang bận. Vui lòng đợi chút rồi Quét lại."
            if response.status_code != 200: 
                return f"⚠️ Lỗi từ máy chủ Groq (HTTP {response.status_code}): {response.text}"
            
            result = response.json()
            answer = result.get("choices", [{}])[0].get("message", {}).get("content", "")
            return answer.strip() or "⚠️ AI không trả về nội dung phân tích."
        except requests.exceptions.Timeout:
            if attempt < 2: continue
            return "⚠️ Quá thời gian chờ phản hồi AI (Timeout). Vui lòng bấm Quét Lại."
        except Exception as e:
            if attempt < 2: continue
            return f"⚠️ Không kết nối được hệ thống AI Groq: {e}"
            
    return "⚠️ Quá giới hạn thử lại do nghẽn mạng."

def _bg_task(text, api_key, model_name, today_str, text_hash):
    try:
        ans = _call_api(text, api_key, model_name, today_str)
        AI_ENGINE["cache"][text_hash] = ans
    except Exception: pass
    finally:
        if text_hash in AI_ENGINE["queue"]: AI_ENGINE["queue"].remove(text_hash)

def queue_bg_scan(text, smart_status="", post_date_str=""):
    # 1. Bỏ qua nếu đã duyệt/đã đăng hoặc hủy
    if any(s in smart_status.lower() for s in ["đã duyệt", "đã đăng", "posted", "scheduled", "hủy"]): return
    if not text or len(text.strip()) < 10: return
    
    # 2. Bỏ qua nếu là bài của ngày hôm qua trở về trước
    if post_date_str:
        try:
            d_obj = datetime.strptime(post_date_str, "%d/%m/%Y").date()
            if d_obj < get_vn_today(): return
        except Exception: pass

    text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
    if text_hash in AI_ENGINE["cache"] or text_hash in AI_ENGINE["queue"]: return
    
    api_key = get_ai_api_key()
    if not api_key: return
    
    model_name = str(st.secrets.get("groq_model", os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))).strip()
    today_str = get_vn_time().strftime("%d/%m/%Y")
    
    AI_ENGINE["queue"].add(text_hash)
    AI_ENGINE["executor"].submit(_bg_task, text, api_key, model_name, today_str, text_hash)

# ================= BACKGROUND TASKS ĐỂ TĂNG TỐC GIAO DIỆN =================
def _find_trucso_header_idx(all_vals):
    for idx in range(min(10, len(all_vals))):
        row_upper = [str(x).strip().upper() for x in all_vals[idx]]
        if "STATUS" in row_upper or "NỘI DUNG" in row_upper:
            return idx
    return 3

def bg_add_news(tab_name, ts_noidung, ts_dinhdang, plats, ts_status, ts_check, ts_nguon, ts_nhansu, post_time_str, post_date_str, merged_link_duyet):
    with SHEET_LOCK:
        try:
            sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
            wks_today = sh_trucso.worksheet(tab_name)
            all_rows = wks_today.get("A1:O300")

            header_idx = _find_trucso_header_idx(all_rows)
            headers_upper = [str(x).strip().upper() for x in (all_rows[header_idx] if header_idx < len(all_rows) else [])]
            has_14_std = ("THẨM ĐỊNH" in headers_upper) and ("THỜI GIAN ĐĂNG BÀI" in headers_upper or "THỜI GIAN ĐĂNG" in headers_upper)
            start_data_0 = header_idx + 2 if (header_idx + 2) < len(all_rows) else 5

            start_stt = 1
            insert_at_0 = start_data_0
            for i, r in enumerate(all_rows[start_data_0:]):
                b_val = str(r[1] if len(r) > 1 else "").strip().upper()
                c_val = str(r[2] if len(r) > 2 else "").strip().upper()
                d_val = str(r[3] if len(r) > 3 else "").strip().upper()
                if "PHÂN CÔNG TRẢ LỜI" in b_val or ("LINK" in c_val and "PHỤ TRÁCH" in d_val):
                    break
                r_str = "".join([str(x).strip() for x in r])
                if r_str:
                    insert_at_0 = start_data_0 + i + 1
                    if len(r) > 0 and str(r[0]).strip().isdigit():
                        start_stt = int(str(r[0]).strip()) + 1

            added_map = AI_ENGINE.setdefault("added_order", {})
            order_list = list(added_map.get(tab_name, []))
            if not order_list and len(all_rows) > 1 and len(all_rows[1]) > 13:
                raw_saved = str(all_rows[1][13]).strip()
                if raw_saved.startswith("[") and raw_saved.endswith("]"):
                    try:
                        order_list = json.loads(raw_saved)
                    except Exception:
                        order_list = []
            clean_title = str(ts_noidung).strip()
            if clean_title and clean_title not in order_list:
                order_list.append(clean_title)
                added_map[tab_name] = order_list
                try:
                    wks_today.update_cell(2, 14, json.dumps(order_list, ensure_ascii=False))
                except Exception:
                    pass

            combined_tg = format_thoi_gian_dang(post_time_str, post_date_str)
            rows_to_add = []
            for idx_p, p in enumerate(plats):
                if idx_p == 0:
                    row = [start_stt, ts_noidung, ts_dinhdang, p, ts_status, ts_check, ts_nguon, ", ".join(ts_nhansu), "", "", "", combined_tg, "", merged_link_duyet]
                else:
                    row = [start_stt, "", ts_dinhdang, p, ts_status, "", "", "", "", "", "", "", "", ""]
                rows_to_add.append(row)
                start_stt += 1

            wks_today.insert_rows(rows_to_add, row=insert_at_0 + 1, value_input_option="USER_ENTERED")

            end_new_0 = insert_at_0 + len(rows_to_add)
            reqs = [
                {
                    "repeatCell": {
                        "range": {"sheetId": wks_today.id, "startRowIndex": insert_at_0, "endRowIndex": end_new_0, "startColumnIndex": 0, "endColumnIndex": 14},
                        "cell": {
                            "userEnteredFormat": {
                                "backgroundColor": {"red": 1.0, "green": 1.0, "blue": 1.0},
                                "wrapStrategy": "WRAP",
                                "verticalAlignment": "MIDDLE",
                                "textFormat": {"fontFamily": "Times New Roman"},
                                "borders": {
                                    "top": {"style": "SOLID"}, "bottom": {"style": "SOLID"},
                                    "left": {"style": "SOLID"}, "right": {"style": "SOLID"}
                                }
                            }
                        },
                        "fields": "userEnteredFormat(backgroundColor,wrapStrategy,verticalAlignment,textFormat.fontFamily,borders)"
                    }
                },
                {
                    "repeatCell": {
                        "range": {"sheetId": wks_today.id, "startRowIndex": insert_at_0, "endRowIndex": end_new_0, "startColumnIndex": 0, "endColumnIndex": 1},
                        "cell": {"userEnteredFormat": {"horizontalAlignment": "CENTER"}},
                        "fields": "userEnteredFormat.horizontalAlignment"
                    }
                },
                {
                    "repeatCell": {
                        "range": {"sheetId": wks_today.id, "startRowIndex": insert_at_0, "endRowIndex": end_new_0, "startColumnIndex": 11, "endColumnIndex": 12},
                        "cell": {"userEnteredFormat": {"horizontalAlignment": "CENTER"}},
                        "fields": "userEnteredFormat.horizontalAlignment"
                    }
                },
            ]
            if len(rows_to_add) > 1:
                for col_idx in (1, 5, 6, 7, 8, 9, 10, 11, 12, 13):
                    reqs.append({
                        "mergeCells": {
                            "range": {"sheetId": wks_today.id, "startRowIndex": insert_at_0, "endRowIndex": end_new_0, "startColumnIndex": col_idx, "endColumnIndex": col_idx + 1},
                            "mergeType": "MERGE_ALL"
                        }
                    })
            wks_today.spreadsheet.batch_update({"requests": reqs})

            try:
                r_a1_s, r_a1_e = insert_at_0 + 1, end_new_0
                set_data_validation_for_cell_range(wks_today, f"C{r_a1_s}:C{r_a1_e}", DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_DINH_DANG), showCustomUi=True))
                set_data_validation_for_cell_range(wks_today, f"D{r_a1_s}:D{r_a1_e}", DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_NEN_TANG), showCustomUi=True))
                set_data_validation_for_cell_range(wks_today, f"E{r_a1_s}:E{r_a1_e}", DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_STATUS_TRUCSO), showCustomUi=True))
            except Exception:
                pass

            if not has_14_std:
                sort_vo_truc_so_sheet(wks_today, sort_mode="keep")

            AI_ENGINE["optimistic_posts"] = [
                op for op in AI_ENGINE.get("optimistic_posts", [])
                if not (op.get("tab_name") == tab_name and op.get("title") == ts_noidung)
            ]
            clear_trucso_cache()
        except Exception as e:
            logger.error(f"Lỗi thêm bài ngầm: {e}")

def bg_update_post(
    tab_name, first_row_idx, e_nd, e_ng, e_ns,
    final_tcsx, final_ldp, final_td, merged_link_duyet_update, platform_updates,
    orig_snapshot=None
):
    with SHEET_LOCK:
        try:
            sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
            wks_today = sh_trucso.worksheet(tab_name)

            all_vals = wks_today.get("A1:O15")
            header_idx = _find_trucso_header_idx(all_vals)
            headers = [str(h).strip().upper() for h in (all_vals[header_idx] if header_idx < len(all_vals) else [])]
            data_start_1based = header_idx + 3
            first_sheet_row = int(first_row_idx) + data_start_1based

            orig = orig_snapshot or {}
            if orig.get("nd") and str(orig["nd"]).strip() != str(e_nd).strip():
                order_list = AI_ENGINE.setdefault("added_order", {}).setdefault(tab_name, [])
                if str(orig["nd"]).strip() in order_list:
                    order_list[order_list.index(str(orig["nd"]).strip())] = str(e_nd).strip()

            first_plat_data = platform_updates.get(first_row_idx) or next(iter(platform_updates.values()), None)
            combined_tg = ""
            if first_plat_data:
                t_str = first_plat_data['TIME'].strftime("%H:%M") if first_plat_data.get('TIME') else ""
                d_str = first_plat_data['DATE'].strftime("%d/%m/%Y") if first_plat_data.get('DATE') else ""
                combined_tg = format_thoi_gian_dang(t_str, d_str)

            lsp_vals = [str(u.get('LINK_SP', '')).strip() for u in platform_updates.values() if str(u.get('LINK_SP', '')).strip()]
            consolidated_lsp = "\n".join(list(dict.fromkeys(lsp_vals)))

            if "THỜI GIAN ĐĂNG BÀI" in headers or "THỜI GIAN ĐĂNG" in headers:
                cells_to_update = []
                if not orig or str(e_nd).strip() != str(orig.get("nd", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 2, e_nd))
                if not orig or str(e_ng).strip() != str(orig.get("ng", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 7, e_ng))
                if not orig or str(e_ns).strip() != str(orig.get("ns", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 8, e_ns))
                if not orig or str(final_tcsx).strip() != str(orig.get("tcsx", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 9, final_tcsx))
                if not orig or str(final_ldp).strip() != str(orig.get("ldp", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 10, final_ldp))
                if not orig or str(final_td).strip() != str(orig.get("td", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 11, final_td))
                if not orig or str(combined_tg).strip() != str(orig.get("tg", "")).strip():
                    cells_to_update.append(gspread.Cell(first_sheet_row, 12, combined_tg))
                if not orig or bool(orig.get("lsp_changed", True)):
                    if not orig or str(consolidated_lsp).strip() != str(orig.get("lsp", "")).strip():
                        cells_to_update.append(gspread.Cell(first_sheet_row, 13, consolidated_lsp))
                if not orig or bool(orig.get("link_duyet_changed", True)):
                    cells_to_update.append(gspread.Cell(first_sheet_row, 14, merged_link_duyet_update))

                orig_st_map = orig.get("status_map") or {}
                for idx, update_data in platform_updates.items():
                    sheet_row = int(idx) + data_start_1based
                    if not orig or str(update_data['STATUS']) != str(orig_st_map.get(idx, "")):
                        cells_to_update.append(gspread.Cell(sheet_row, 5, update_data['STATUS']))

                if cells_to_update:
                    wks_today.update_cells(cells_to_update, value_input_option="USER_ENTERED")
            else:
                sort_vo_truc_so_sheet(wks_today, sort_mode="keep")

            clear_trucso_cache()
        except Exception as e:
            logger.error(f"Lỗi cập nhật bài: {e}")

def quick_reschedule_sync(tab_name, row_indices, new_time_str, new_date_str):
    with SHEET_LOCK:
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        wks_today = sh_trucso.worksheet(tab_name)
        hdr_vals = wks_today.get("A1:O15")
        header_idx = _find_trucso_header_idx(hdr_vals)
        headers = [str(h).strip().upper() for h in (hdr_vals[header_idx] if header_idx < len(hdr_vals) else [])]
        data_start_1based = header_idx + 3
        combined_tg = format_thoi_gian_dang(new_time_str, new_date_str)
        top_idx = min(int(r) for r in row_indices)

        if "THỜI GIAN ĐĂNG BÀI" in headers or "THỜI GIAN ĐĂNG" in headers:
            col_tg = (headers.index("THỜI GIAN ĐĂNG BÀI") if "THỜI GIAN ĐĂNG BÀI" in headers else headers.index("THỜI GIAN ĐĂNG")) + 1
            wks_today.update_cell(top_idx + data_start_1based, col_tg, combined_tg)
        else:
            has_td = ("THẨM ĐỊNH" in headers)
            col_time = (headers.index("GIỜ ĐĂNG") + 1) if "GIỜ ĐĂNG" in headers else (12 if has_td else 11)
            col_date = (headers.index("NGÀY ĐĂNG") + 1) if "NGÀY ĐĂNG" in headers else (13 if has_td else 12)
            cells = []
            for r_idx in row_indices:
                sheet_row = int(r_idx) + data_start_1based
                cells.append(gspread.Cell(sheet_row, col_time, new_time_str))
                cells.append(gspread.Cell(sheet_row, col_date, new_date_str))
            if cells:
                wks_today.update_cells(cells, value_input_option="USER_ENTERED")
        clear_trucso_cache()

def bg_quick_reschedule(tab_name, row_indices, new_time_str, new_date_str):
    try:
        quick_reschedule_sync(tab_name, row_indices, new_time_str, new_date_str)
    except Exception as e:
        logger.error(f"Lỗi đổi lịch nhanh: {e}")

def bulk_shift_schedule_sync(shift_items):
    by_tab = {}
    for it in shift_items:
        by_tab.setdefault(it["tab_source"], []).append(it)

    updated_count = 0
    errors = []
    with SHEET_LOCK:
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        if not sh_trucso:
            return 0, ["Không kết nối được Google Sheet Vỏ trực số."]
        for tab_name, items in by_tab.items():
            try:
                wks = sh_trucso.worksheet(tab_name)
                hdr_vals = wks.get("A1:O15")
                header_idx = _find_trucso_header_idx(hdr_vals)
                headers = [str(h).strip().upper() for h in (hdr_vals[header_idx] if header_idx < len(hdr_vals) else [])]
                data_start_1based = header_idx + 3

                cells = []
                if "THỜI GIAN ĐĂNG BÀI" in headers or "THỜI GIAN ĐĂNG" in headers:
                    col_tg = (headers.index("THỜI GIAN ĐĂNG BÀI") if "THỜI GIAN ĐĂNG BÀI" in headers else headers.index("THỜI GIAN ĐĂNG")) + 1
                    for it in items:
                        top_idx = min(int(r) for r in it["group_indices"])
                        combined_tg = format_thoi_gian_dang(it["new_time_str"], it["new_date_str"])
                        cells.append(gspread.Cell(top_idx + data_start_1based, col_tg, combined_tg))
                        updated_count += 1
                else:
                    has_td = ("THẨM ĐỊNH" in headers)
                    col_time = (headers.index("GIỜ ĐĂNG") + 1) if "GIỜ ĐĂNG" in headers else (12 if has_td else 11)
                    col_date = (headers.index("NGÀY ĐĂNG") + 1) if "NGÀY ĐĂNG" in headers else (13 if has_td else 12)
                    for it in items:
                        for r_idx in it["group_indices"]:
                            sheet_row = int(r_idx) + data_start_1based
                            cells.append(gspread.Cell(sheet_row, col_time, it["new_time_str"]))
                            cells.append(gspread.Cell(sheet_row, col_date, it["new_date_str"]))
                        updated_count += 1

                if cells:
                    wks.update_cells(cells, value_input_option="USER_ENTERED")
            except Exception as e:
                errors.append(f"Tab {tab_name}: {e}")
        clear_trucso_cache()
    return updated_count, errors


def bg_add_seeding(tab_name, s_nhiemvu, s_link, s_phutrach, s_kpi, s_nhansu):
    with SHEET_LOCK:
        try:
            sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
            wks_today = sh_trucso.worksheet(tab_name)
            all_rows = wks_today.get("A1:N300")
            
            header_row = -1
            for i, r_val in enumerate(all_rows):
                r_str = " ".join([str(x).upper() for x in r_val])
                if "LINK" in r_str and "PHỤ TRÁCH" in r_str and "KPI" in r_str: header_row = i + 1
            
            fmt_requests = []; rows_to_append = []
            if header_row == -1:
                r1 = [""] * 14; r1[1] = "PHÂN CÔNG TRẢ LỜI BÌNH LUẬN, MỒI BÌNH LUẬN, TƯƠNG TÁC"
                r2 = [""] * 14; r2[1] = "Tương tác khán giả thì sử dụng tài khoản Vietnam Today, còn mồi bình luận thì sử dụng tài khoản cá nhân hoặc các tài khoản bên ngoài.\nKhi tương tác bằng nick Vietnam Today phải tuân thủ nghiêm ngặt mọi quy định về phát ngôn, đại diện phát ngôn của cơ quan."
                r3 = ["STT", "NHIỆM VỤ", "LINK", "PHỤ TRÁCH", "KPI", "NHÂN SỰ", "KẾT QUẢ"] + [""] * 7
                rows_to_append.extend([[""]*14, r1, r2, r3])
                start_stt = 1
            else:
                start_stt = 1
                for r in reversed(all_rows[header_row:]):
                    if len(r) > 0 and str(r[0]).strip().isdigit():
                        start_stt = int(str(r[0]).strip()) + 1
                        break
                        
            new_task = [start_stt, s_nhiemvu, s_link, s_phutrach, s_kpi, s_nhansu, ""] + [""] * 7
            rows_to_append.append(new_task)
            
            start_append_row = len(all_rows) + 1
            wks_today.append_rows(rows_to_append)
            end_append_row = start_append_row + len(rows_to_append) - 1
            
            if header_row == -1:
                fmt_requests.append({"mergeCells": {"range": {"sheetId": wks_today.id, "startRowIndex": start_append_row, "endRowIndex": start_append_row + 1, "startColumnIndex": 1, "endColumnIndex": 14}, "mergeType": "MERGE_ALL"}})
                fmt_requests.append({"mergeCells": {"range": {"sheetId": wks_today.id, "startRowIndex": start_append_row + 1, "endRowIndex": start_append_row + 2, "startColumnIndex": 1, "endColumnIndex": 14}, "mergeType": "MERGE_ALL"}})
                fmt_requests.append({"repeatCell": {"range": {"sheetId": wks_today.id, "startRowIndex": start_append_row, "endRowIndex": start_append_row + 1, "startColumnIndex": 1, "endColumnIndex": 14}, "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontFamily": "Times New Roman"}, "horizontalAlignment": "CENTER"}}, "fields": "userEnteredFormat(textFormat,horizontalAlignment)"}})
                fmt_requests.append({"repeatCell": {"range": {"sheetId": wks_today.id, "startRowIndex": start_append_row + 1, "endRowIndex": start_append_row + 2, "startColumnIndex": 1, "endColumnIndex": 14}, "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontFamily": "Times New Roman"}, "wrapStrategy": "WRAP", "horizontalAlignment": "CENTER"}}, "fields": "userEnteredFormat(textFormat,wrapStrategy,horizontalAlignment)"}})
                fmt_requests.append({"repeatCell": {"range": {"sheetId": wks_today.id, "startRowIndex": start_append_row + 2, "endRowIndex": start_append_row + 3, "startColumnIndex": 0, "endColumnIndex": 7}, "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontFamily": "Times New Roman"}, "horizontalAlignment": "CENTER", "borders": {"top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, "left": {"style": "SOLID"}, "right": {"style": "SOLID"}}}}, "fields": "userEnteredFormat(textFormat,horizontalAlignment,borders)"}})
            
            task_row_idx = end_append_row
            fmt_requests.append({"repeatCell": {"range": {"sheetId": wks_today.id, "startRowIndex": task_row_idx - 1, "endRowIndex": task_row_idx, "startColumnIndex": 0, "endColumnIndex": 7}, "cell": {"userEnteredFormat": {"wrapStrategy": "WRAP", "verticalAlignment": "MIDDLE", "horizontalAlignment": "CENTER", "textFormat": {"fontFamily": "Times New Roman"}, "borders": {"top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, "left": {"style": "SOLID"}, "right": {"style": "SOLID"}}}}, "fields": "userEnteredFormat(wrapStrategy,verticalAlignment,horizontalAlignment,textFormat,borders)"}})
            if fmt_requests: wks_today.spreadsheet.batch_update({"requests": fmt_requests})
            clear_trucso_cache()
        except Exception: pass

def bg_update_seeding(tab_name, cells_data):
    with SHEET_LOCK:
        try:
            sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
            wks = sh_trucso.worksheet(tab_name)
            cells = [gspread.Cell(r, c, v) for r, c, v in cells_data]
            if cells: wks.update_cells(cells)
            clear_trucso_cache()
        except Exception: pass

def background_save_task(tv_ten, tv_duan, dl_fmt, tv_nguoi_str, tv_ghichu, curr_name):
    with SHEET_LOCK:
        try:
            sh_main = ket_noi_sheet(SHEET_MAIN)
            sh_main.worksheet("CongViec").append_row([tv_ten, tv_duan, dl_fmt, tv_nguoi_str, "Đã giao", "", tv_ghichu, curr_name])
            wks = sh_main.worksheet("NhatKy")
            wks.append_row([get_vn_time().strftime("%H:%M %d/%m/%Y"), curr_name, "Tạo việc", str(tv_ten)[:5000]])
            load_du_lieu_app.clear()
        except Exception: pass

def background_update_task(rn, e_ten, e_dl, e_ng, e_st, e_lk, e_nt):
    with SHEET_LOCK:
        try:
            sh_main = ket_noi_sheet(SHEET_MAIN)
            w = sh_main.worksheet("CongViec")
            cells = [gspread.Cell(rn, 1, e_ten), gspread.Cell(rn, 3, e_dl), gspread.Cell(rn, 4, e_ng), gspread.Cell(rn, 5, e_st), gspread.Cell(rn, 6, e_lk), gspread.Cell(rn, 7, e_nt)]
            w.update_cells(cells)
            load_du_lieu_app.clear()
        except Exception: pass

def bg_update_checklist(edited_data):
    with SHEET_LOCK:
        try:
            sh_main = ket_noi_sheet(SHEET_MAIN)
            try: wks_canhan = sh_main.worksheet("ViecCaNhan")
            except: 
                wks_canhan = sh_main.add_worksheet("ViecCaNhan", 1000, 5)
                wks_canhan.append_row(["User", "TenViec", "Ngay", "TrangThai", "GhiChu"])
            cells = [gspread.Cell(r, c, v) for r, c, v in edited_data]
            if cells: wks_canhan.update_cells(cells)
            load_du_lieu_app.clear()
        except Exception: pass

def update_wks_canhan(action, row_data):
    with SHEET_LOCK:
        try:
            sh_main = ket_noi_sheet(SHEET_MAIN)
            try: wks_canhan = sh_main.worksheet("ViecCaNhan")
            except Exception:
                wks_canhan = sh_main.add_worksheet("ViecCaNhan", 1000, 5)
                wks_canhan.append_row(["User", "TenViec", "Ngay", "TrangThai", "GhiChu"])
            if action == "append":
                wks_canhan.append_row(row_data)
            load_du_lieu_app.clear()
        except Exception as e:
            logger.error(f"Lỗi cập nhật việc cá nhân: {e}")

# --- BẢO MẬT & MẬT KHẨU ---
def _scrypt_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    n, r, p = 2**14, 8, 1
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=64)
    return f"scrypt${n}${r}${p}${salt.hex()}${derived.hex()}"

def verify_password(password: str, stored: str) -> bool:
    stored = str(stored or "")
    if stored.startswith("scrypt$"):
        try:
            _, n, r, p, salt_hex, hash_hex = stored.split("$", 5)
            derived = hashlib.scrypt(
                password.encode("utf-8"),
                salt=bytes.fromhex(salt_hex),
                n=int(n), r=int(r), p=int(p), dklen=64,
            )
            return hmac.compare_digest(derived.hex(), hash_hex)
        except (ValueError, TypeError):
            return False
    return hmac.compare_digest(str(password), stored)

def check_password_and_upgrade(password: str, stored: str):
    ok = verify_password(password, stored)
    needs_upgrade = ok and not str(stored or "").startswith("scrypt$")
    return ok, needs_upgrade

def generate_secure_token(username):
    secret_salt = st.secrets.get("url_salt", os.getenv("URL_SALT", "VietnamToday_Secure_2026_!@#"))
    return hmac.new(
        str(secret_salt).encode("utf-8"),
        str(username).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

def clear_trucso_cache():
    try: _fetch_vo_truc_so_cached.clear()
    except Exception: pass

def clear_app_caches():
    for fn in (_fetch_vo_truc_so_cached, _fetch_du_lieu_app_cached):
        try: fn.clear()
        except Exception: pass

def clear_cache_and_rerun():
    clear_trucso_cache()
    try: st.rerun()
    except Exception: pass

def ghi_nhat_ky(nguoi_dung, hanh_dong, chi_tiet):
    def _log_bg():
        try:
            sh_main = ket_noi_sheet(SHEET_MAIN)
            wks = sh_main.worksheet("NhatKy")
            wks.append_row([get_vn_time().strftime("%H:%M %d/%m/%Y"), nguoi_dung, hanh_dong, str(chi_tiet)[:5000]])
        except Exception: pass
    AI_ENGINE["executor"].submit(_log_bg)

def get_short_name(full_name):
    if not full_name or full_name == "--" or str(full_name).strip() == "": return "..."
    parts = full_name.strip().split()
    return " ".join(parts[-2:]) if len(parts) >= 2 else full_name

def _clean_vn_str(s):
    if not s: return ""
    s = unicodedata.normalize("NFC", str(s).strip().lower())
    replacements = {"òa": "oà", "óa": "oá", "ỏa": "oả", "õa": "oã", "ọa": "oạ", "ùy": "uỳ", "úy": "uý", "ủy": "uỷ", "ũy": "uỹ", "ụy": "uỵ"}
    for k, v in replacements.items():
        s = s.replace(k, v)
    return re.sub(r"\s+", " ", s)

def normalize_btv_names_strict(name_str, list_nv):
    if pd.isna(name_str) or str(name_str).strip() == "": return "Chưa phân công"
    raw_str = _clean_vn_str(name_str)
    found_names = []
    sorted_nv = sorted(list_nv, key=len, reverse=True)
    for nv in sorted_nv:
        nv_lower = _clean_vn_str(nv)
        parts = nv_lower.split()
        short_nv = " ".join(parts[-2:]) if len(parts) >= 2 else nv_lower
        if nv_lower in raw_str:
            if nv not in found_names: found_names.append(nv)
            raw_str = raw_str.replace(nv_lower, " ")
        elif short_nv in raw_str:
            if nv not in found_names: found_names.append(nv)
            raw_str = raw_str.replace(short_nv, " ")
    if not found_names: return "Chưa phân công"
    return ", ".join(found_names)

def match_nv(name, list_nv):
    if not name or str(name).strip() == "": return ""
    n_clean = _clean_vn_str(name)
    # 1. Khớp chính xác toàn bộ họ tên
    for nv in list_nv:
        if n_clean == _clean_vn_str(nv):
            return nv
    # 2. Khớp 2 từ cuối (VD: "Gia Huy" -> "Lưu Gia Huy", "Quang Minh" -> "Nguyễn Quang Minh")
    for nv in list_nv:
        nv_clean = _clean_vn_str(nv)
        parts = nv_clean.split()
        if len(parts) >= 2 and " ".join(parts[-2:]) == n_clean:
            return nv
    # 3. Khớp chuỗi con an toàn
    if len(n_clean) >= 3:
        for nv in list_nv:
            nv_clean = _clean_vn_str(nv)
            if n_clean in nv_clean or nv_clean in n_clean:
                return nv
    return str(name).strip().title()

def get_lanh_dao_ban(d_obj):
    wd = d_obj.weekday()
    if wd in [0, 1]: return "Lê Hoàng Linh"
    elif wd in [2, 4]: return "Nguyễn Phương Hà"
    elif wd in [3, 5]: return "Nguyễn Phương Liên"
    elif wd == 6: return "Trần Thu Hà"
    return ""

def _parse_assignees(value):
    return {x.strip().casefold() for x in re.split(r"[,;\n]+", str(value or "")) if x.strip()}

def has_name_access(curr_name, assignees_text):
    target = str(curr_name or "").strip().casefold()
    return target and target in _parse_assignees(assignees_text)

def check_quyen(curr_name, role, task_row, df_duan=None):
    if role in {"LanhDao", "Admin"}: return 2
    if has_name_access(curr_name, task_row.get("NguoiPhuTrach", "")): return 1
    return 0

@st.cache_data(ttl=3600)
def get_weather_and_advice():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=21.0285&longitude=105.8542&current_weather=true&timezone=Asia%2FBangkok"
        res = requests.get(url, timeout=1).json()
        temp = res['current_weather']['temperature']
        wcode = res['current_weather']['weathercode']
        condition = "CÓ MÂY"; advice = "CHÚC BẠN MỘT NGÀY LÀM VIỆC NĂNG SUẤT!"
        if wcode in [0, 1]: condition = "NẮNG ĐẸP ☀️"; advice = "TRỜI ĐẸP! GIỮ NĂNG LƯỢNG TÍCH CỰC NHÉ."
        elif wcode in [2, 3]: condition = "NHIỀU MÂY ☁️"; advice = "THỜI TIẾT DỊU MÁT, TẬP TRUNG CAO ĐỘ NÀO!"
        elif wcode in [51, 53, 55, 61, 63, 65]: condition = "CÓ MƯA 🌧️"; advice = "TRỜI MƯA, ĐƯỜNG TRƠN. CÁC BTV ĐI LẠI CẨN THẬN!"
        elif wcode >= 95: condition = "GIÔNG BÃO ⛈️"; advice = "THỜI TIẾT XẤU. HẠN CHẾ RA NGOÀI."
        return f"{temp}°C - {condition}", advice
    except Exception:
        return "--°C", "LUÔN GIỮ VỮNG ĐAM MÊ NGHỀ BÁO NHÉ!"

ROLES_HEADER = [
    "LÃNH ĐẠO BAN", "TRỰC THƯ KÝ TÒA SOẠN", "TRỰC QUẢN TRỊ MXH + VIDEO BIÊN TẬP",
    "TRỰC LỊCH PHÁT SÓNG", "TRỰC THƯ KÝ TÒA SOẠN", "TRỰC SẢN XUẤT VIDEO CLIP, LPS",
    "TRỰC QUẢN TRỊ CỔNG TTĐT", "TRỰC QUẢN TRỊ APP"
]

OPTS_DINH_DANG = ["Bài dịch", "Video biên tập", "Sản phẩm sản xuất"]
OPTS_NEN_TANG = ["Facebook", "Youtube", "TikTok", "LinkedIn", "Instagram", "Threads", "Web", "App"]
MANDATORY_PLATFORMS = ["Facebook", "LinkedIn", "Youtube", "Instagram"]
OPTIONAL_PLATFORMS = [p for p in OPTS_NEN_TANG if p not in MANDATORY_PLATFORMS]

PLATFORM_BADGE_STYLE = {
    "Facebook": ("🌐 Facebook", "#1877f2"),
    "LinkedIn": ("💼 LinkedIn", "#0a66c2"),
    "Youtube": ("▶️ Youtube", "#ff0000"),
    "Instagram": ("📸 Instagram", "#e1306c"),
    "TikTok": ("🎵 TikTok", "#111111"),
    "Threads": ("🧵 Threads", "#333333"),
    "Web": ("📰 Web", "#d97706"),
    "App": ("📱 App", "#ea580c"),
}

OPTS_STATUS_TRUCSO = [
    "Gửi duyệt TCSX", "Gửi duyệt LĐP + Thẩm định", "Scheduled", "Đã đăng", "Posted",
    "Chờ xử lý", "Đang biên tập", "Cảnh báo rủi ro", 
    "Yêu cầu sửa (TCSX)", "Yêu cầu sửa (LĐP)", "Đã duyệt/Chờ đăng", "Hủy"
]

OPTS_TRANG_THAI_VIEC = ["Đã giao", "Đang thực hiện", "Chờ duyệt", "Hoàn thành", "Hủy"]
CONTENT_HEADER = ["STT", "NỘI DUNG", "ĐỊNH DẠNG", "NỀN TẢNG", "STATUS", "CHECK", "NGUỒN", "NHÂN SỰ", "TCSX", "LĐP", "THẨM ĐỊNH", "THỜI GIAN ĐĂNG BÀI", "LINK SẢN PHẨM", "LINK DUYỆT"]

VN_COLS_VIEC = {"TenViec": "Tên công việc", "DuAn": "Dự án", "Deadline": "Hạn chót", "NguoiPhuTrach": "Người thực hiện", "TrangThai": "Trạng thái", "LinkBai": "Link SP", "GhiChu": "Ghi chú"}
VN_COLS_DUAN = {"TenDuAn": "Tên Dự án", "MoTa": "Mô tả", "TrangThai": "Trạng thái", "TruongNhom": "Điều phối"}
VN_COLS_LOG = {"ThoiGian": "Thời gian", "NguoiDung": "Người dùng", "HanhDong": "Hành động", "ChiTiet": "Chi tiết"}

# ================= LÕI PHÂN LOẠI & SẮP XẾP + GỘP Ô TỰ ĐỘNG TRÊN GOOGLE SHEET =================
NON_CM_KEYWORDS = {
    "off", "tin ht", "ht", "pssx", "tin", "ban tin", "bản tin",
    "bai dich", "bài dịch", "breaking news", "tin nhanh", "live", "truc tiep", "trực tiếp"
}

_VN_ABC_MAP = str.maketrans({
    "đ": "d", "Đ": "D",
    "ă": "a", "ắ": "a", "ằ": "a", "ẳ": "a", "ẵ": "a", "ặ": "a",
    "â": "a", "ấ": "a", "ầ": "a", "ẩ": "a", "ẫ": "a", "ậ": "a",
    "ê": "e", "ế": "e", "ề": "e", "ể": "e", "ễ": "e", "ệ": "e",
    "ô": "o", "ố": "o", "ồ": "o", "ổ": "o", "ỗ": "o", "ộ": "o",
    "ơ": "o", "ớ": "o", "ờ": "o", "ở": "o", "ỡ": "o", "ợ": "o",
    "ư": "u", "ứ": "u", "ừ": "u", "ử": "u", "ữ": "u", "ự": "u",
})

def _abc_sort_key(text: str):
    if not text:
        return ("", "")
    s = str(text).strip()
    s_clean = re.sub(r"^[^\w]+", "", s, flags=re.UNICODE).strip().lower()
    s_base = s_clean.translate(_VN_ABC_MAP)
    s_ascii = "".join(
        ch for ch in unicodedata.normalize("NFKD", s_base)
        if not unicodedata.combining(ch)
    )
    return (s_ascii, s_clean)

def format_thoi_gian_dang(time_val, date_val=None, fallback_date=None):
    """Gộp Giờ đăng và Ngày đăng thành chuỗi chuẩn: '10:30 - 21/06/2026'"""
    raw_t = "" if pd.isna(time_val) else str(time_val).strip()
    raw_d = "" if (date_val is None or pd.isna(date_val)) else str(date_val).strip()
    if not raw_t and not raw_d:
        return ""

    fb_d = fallback_date or get_vn_today()
    t_obj = time_val if isinstance(time_val, dt_time) else _parse_post_time(raw_t)

    if isinstance(date_val, date) and not isinstance(date_val, datetime):
        d_obj = date_val
    elif raw_d:
        d_obj = _parse_post_date(raw_d, fb_d)
    else:
        d_obj = _parse_post_date(raw_t, fb_d)

    d_str = d_obj.strftime("%d/%m/%Y") if d_obj else ""
    if t_obj is not None:
        t_str = t_obj.strftime("%H:%M")
        return f"{t_str} - {d_str}" if d_str else t_str
    return d_str

def _is_chuyen_muc_post(title: str, source: str, dinh_dang: str = "") -> bool:
    src_clean = _clean_vn_str(source)
    title_raw = str(title or "").strip()
    title_clean = _clean_vn_str(title_raw)

    # 1. Nếu Nguồn hoặc Tiêu đề là OFF, Tin HT, PSSX, Tin SX... -> KHÔNG phải chuyên mục (Xếp trên chuyên mục)
    if any(re.search(r"\b" + re.escape(k) + r"\b", src_clean) for k in NON_CM_KEYWORDS):
        return False
    if re.match(r"^\s*(\[?\s*(off|tin\s*ht|tin\s*sx|ht|pssx)\s*\]?([:\-\s]|$))", title_clean):
        return False

    # 2. Nếu cột Nguồn ghi rõ là "Chuyên mục" -> Là Chuyên mục
    if "chuyên mục" in src_clean or "chuyen muc" in src_clean:
        return True

    # 3. Bắt tự động mọi Chuyên mục theo cú pháp 2 dòng:
    # Dòng 1 viết IN HOA (VD: HERITAGE JOURNEY) + Xuống dòng + Dòng 2 là tên bài (VD: The Way Back)
    lines = [ln.strip() for ln in title_raw.splitlines() if ln.strip()]
    if len(lines) >= 2:
        first_line = lines[0]
        fl_clean = _clean_vn_str(first_line).rstrip(":-").strip()
        if fl_clean in NON_CM_KEYWORDS:
            return False
        letters_only = "".join(ch for ch in first_line if ch.isalpha())
        if len(letters_only) >= 2 and first_line == first_line.upper():
            return True

    return False

def _is_custom_bg_color(bg_dict):
    """Kiểm tra xem ô có được bôi màu thủ công (khác màu trắng mặc định) hay không."""
    if not bg_dict or not isinstance(bg_dict, dict):
        return False
    bg = bg_dict.get("backgroundColor")
    if bg is None or not isinstance(bg, dict):
        return False
    r = float(bg.get("red", 0.0))
    g = float(bg.get("green", 0.0))
    b = float(bg.get("blue", 0.0))
    if r >= 0.99 and g >= 0.99 and b >= 0.99:
        return False
    return True

# ================= HELPER GIỮ NGUYÊN HYPERLINK, FORMULA, RICH TEXT & SMART CHIP =================
_ALLOWED_TEXT_FORMAT_KEYS = (
    "foregroundColor", "foregroundColorStyle", "fontFamily",
    "fontSize", "bold", "italic", "strikethrough", "underline", "link"
)

def _extract_hyperlink_formula_parts(formula_str: str):
    """Tách (url, label) từ công thức =HYPERLINK("url", "label")."""
    if not formula_str:
        return "", ""
    m = re.match(
        r'^\s*=\s*HYPERLINK\s*\(\s*"([^"]+)"(?:\s*[,;]\s*"([^"]*)")?\s*\)\s*$',
        str(formula_str),
        flags=re.IGNORECASE,
    )
    if m:
        return m.group(1).strip(), (m.group(2) or "").strip()
    return "", ""

def _replace_utf16_placeholders(text: str, replacements: list) -> str:
    """Thay thế các ký tự giữ chỗ '@' của Smart Chip theo chỉ số UTF-16 từ phải sang trái."""
    if not text or not replacements:
        return text
    data = text.encode("utf-16-le")
    for start_idx, repl in sorted(replacements, key=lambda x: x[0], reverse=True):
        byte_pos = int(start_idx) * 2
        if 0 <= byte_pos <= len(data) - 2 and data[byte_pos:byte_pos + 2] == b"@\x00":
            data = data[:byte_pos] + str(repl).encode("utf-16-le") + data[byte_pos + 2:]
    return data.decode("utf-16-le", errors="replace")

def _sanitize_text_format_runs(runs):
    clean = []
    for run in (runs or []):
        if not isinstance(run, dict):
            continue
        fmt_in = run.get("format") or {}
        fmt_out = {}
        for k in _ALLOWED_TEXT_FORMAT_KEYS:
            if k not in fmt_in:
                continue
            if k == "link":
                uri = (fmt_in["link"] or {}).get("uri", "")
                if uri:
                    fmt_out["link"] = {"uri": uri}
            else:
                fmt_out[k] = fmt_in[k]
        entry = {"format": fmt_out}
        if "startIndex" in run:
            entry["startIndex"] = int(run["startIndex"])
        clean.append(entry)
    return clean

def _is_writable_drive_chip(uri: str) -> bool:
    u = str(uri or "").lower()
    return any(dom in u for dom in ("drive.google.com", "docs.google.com", "sheets.google.com", "slides.google.com"))

def _prepare_uev_and_chips(cell_dict: dict, fallback_str: str = ""):
    """Trả về (uev, sanitized_chip_runs, sanitized_text_runs) an toàn để ghi bằng updateCells."""
    if not cell_dict or not isinstance(cell_dict, dict):
        return {"stringValue": str(fallback_str)}, None, None

    uev_raw = cell_dict.get("userEnteredValue")
    if not isinstance(uev_raw, dict) or not uev_raw:
        return {"stringValue": str(fallback_str)}, None, None

    # Giữ nguyên công thức (=HYPERLINK, ...), số, boolean
    if "formulaValue" in uev_raw:
        return {"formulaValue": uev_raw["formulaValue"]}, None, None
    if "numberValue" in uev_raw:
        return {"numberValue": uev_raw["numberValue"]}, None, None
    if "boolValue" in uev_raw:
        return {"boolValue": uev_raw["boolValue"]}, None, None

    str_val = str(uev_raw.get("stringValue", fallback_str))
    raw_chips = cell_dict.get("chipRuns")
    raw_runs = cell_dict.get("textFormatRuns")

    # Chỉ Google Drive chip mới ghi lại được dưới dạng richLinkProperties; loại khác (vd YouTube) đổi thành URL text
    if raw_chips:
        writable_chips = []
        non_writable_repls = []
        has_non_writable = False
        for ch in raw_chips:
            if not isinstance(ch, dict):
                continue
            start_idx = int(ch.get("startIndex", 0))
            chip_obj = ch.get("chip")
            if not chip_obj:
                if start_idx > 0:
                    writable_chips.append({"startIndex": start_idx})
                continue
            rlp = chip_obj.get("richLinkProperties")
            pp = chip_obj.get("personProperties")
            if rlp and rlp.get("uri"):
                uri = rlp["uri"]
                if _is_writable_drive_chip(uri):
                    item = {"chip": {"richLinkProperties": {"uri": uri}}}
                    if start_idx > 0:
                        item["startIndex"] = start_idx
                    writable_chips.append(item)
                else:
                    has_non_writable = True
                    non_writable_repls.append((start_idx, uri))
            elif pp and pp.get("email"):
                item = {"chip": {"personProperties": {"email": pp["email"]}}}
                if start_idx > 0:
                    item["startIndex"] = start_idx
                writable_chips.append(item)
            else:
                has_non_writable = True

        if has_non_writable:
            if non_writable_repls:
                str_val = _replace_utf16_placeholders(str_val, non_writable_repls)
            else:
                str_val = _cell_to_text_with_urls(cell_dict)
            return {"stringValue": str_val}, None, None

        return {"stringValue": str_val}, (writable_chips or None), None

    clean_runs = _sanitize_text_format_runs(raw_runs) if raw_runs else None
    return {"stringValue": str_val}, None, (clean_runs or None)

def _extract_uris_from_cell(cell_dict: dict) -> list:
    if not cell_dict or not isinstance(cell_dict, dict):
        return []
    uris = []
    uev = cell_dict.get("userEnteredValue") or {}
    if "formulaValue" in uev:
        f_url, _ = _extract_hyperlink_formula_parts(uev.get("formulaValue", ""))
        if f_url:
            uris.append(f_url)
    hl = cell_dict.get("hyperlink")
    if hl:
        uris.append(str(hl).strip())
    tf_link = ((cell_dict.get("userEnteredFormat") or {}).get("textFormat") or {}).get("link") or {}
    if tf_link.get("uri"):
        uris.append(str(tf_link["uri"]).strip())
    for run in (cell_dict.get("textFormatRuns") or []):
        uri = ((run.get("format") or {}).get("link") or {}).get("uri", "")
        if uri:
            uris.append(str(uri).strip())
    for ch in (cell_dict.get("chipRuns") or []):
        uri = ((ch.get("chip") or {}).get("richLinkProperties") or {}).get("uri", "")
        if uri:
            uris.append(str(uri).strip())
    return list(dict.fromkeys([u for u in uris if u]))

def _cell_to_text_with_urls(cell_dict: dict) -> str:
    """Trích nội dung hiển thị kèm mọi URL ẩn (=HYPERLINK, Ctrl+K, Smart Chip) để Web không mất link."""
    if not cell_dict or not isinstance(cell_dict, dict):
        return ""
    display = str(cell_dict.get("formattedValue", "")).strip()
    uris = _extract_uris_from_cell(cell_dict)
    missing_uris = [u for u in uris if u not in display]
    if not missing_uris:
        return display
    if not display:
        return "\n".join(missing_uris)
    return display + "\n" + "\n".join(missing_uris)

def _fetch_sheet_grid_cells(wks, max_col_letter="O", min_rows=300):
    """Đọc cả giá trị hiển thị lẫn CellData gốc (formula, hyperlink, textFormatRuns, chipRuns, màu nền)."""
    row_limit = max(min_rows, getattr(wks, "row_count", 300) or 300)
    row_limit = min(row_limit, 1000)
    meta = wks.spreadsheet.fetch_sheet_metadata(params={
        "includeGridData": "true",
        "ranges": [f"'{wks.title}'!A1:{max_col_letter}{row_limit}"],
        "fields": (
            "sheets.data.rowData.values("
            "userEnteredValue,formattedValue,hyperlink,textFormatRuns,chipRuns,"
            "userEnteredFormat(backgroundColor,backgroundColorStyle,"
            "textFormat(link,foregroundColor,foregroundColorStyle,underline,bold,italic,strikethrough))"
            ")"
        ),
    })
    all_vals = []
    all_cells = []
    sheets_list = meta.get("sheets", [])
    if sheets_list and sheets_list[0].get("data"):
        for rd in sheets_list[0]["data"][0].get("rowData", []):
            vals_in = rd.get("values", [])
            row_vals = [str(c.get("formattedValue", "")) if isinstance(c, dict) else "" for c in vals_in]
            row_cells = [c if isinstance(c, dict) else {} for c in vals_in]
            all_vals.append(row_vals)
            all_cells.append(row_cells)
    # Cắt bỏ các dòng trống hoàn toàn ở cuối bảng
    while all_vals and not any(x.strip() for x in all_vals[-1]):
        all_vals.pop()
        all_cells.pop()
    return all_vals, all_cells

def _build_cell_write_payload(cell_dict: dict, fallback_text: str, bg_override=None, is_stt=False, force_plain_text=False, strip_chips=False):
    """Tạo object CellData chuẩn cho updateCells mà không mất hyperlink/màu nền."""
    uef_out = {}
    if bg_override and _is_custom_bg_color(bg_override):
        if "backgroundColor" in bg_override:
            uef_out["backgroundColor"] = bg_override["backgroundColor"]
        if "backgroundColorStyle" in bg_override:
            uef_out["backgroundColorStyle"] = bg_override["backgroundColorStyle"]

    if is_stt:
        s_num = str(fallback_text).strip()
        uev = {"numberValue": int(s_num)} if s_num.isdigit() else {"stringValue": s_num}
        return {"userEnteredValue": uev, "userEnteredFormat": uef_out}

    if force_plain_text:
        uev = {"stringValue": str(fallback_text or "")}
        if re.fullmatch(r"https?://\S+", str(fallback_text or "").strip()):
            uef_out["textFormat"] = {
                "link": {"uri": str(fallback_text).strip()},
                "underline": True,
                "foregroundColor": {"red": 0.067, "green": 0.333, "blue": 0.8},
            }
        return {"userEnteredValue": uev, "userEnteredFormat": uef_out}

    if strip_chips and isinstance(cell_dict, dict) and cell_dict.get("chipRuns"):
        plain_with_urls = _cell_to_text_with_urls(cell_dict)
        uev, chips, runs = {"stringValue": plain_with_urls}, None, None
    else:
        uev, chips, runs = _prepare_uev_and_chips(cell_dict, fallback_text)

    # Giữ lại định dạng hyperlink toàn ô / in đậm / màu chữ
    orig_tf = ((cell_dict or {}).get("userEnteredFormat") or {}).get("textFormat") or {}
    tf_out = {}
    for k in ("foregroundColor", "foregroundColorStyle", "underline", "bold", "italic", "strikethrough"):
        if k in orig_tf:
            tf_out[k] = orig_tf[k]
    orig_link = (orig_tf.get("link") or {}).get("uri")
    if not orig_link and isinstance(cell_dict, dict):
        hl = cell_dict.get("hyperlink")
        if hl and not chips and not runs and "formulaValue" not in uev:
            if re.fullmatch(r"https?://\S+", str(fallback_text or "").strip()) or str(hl).strip() == str(fallback_text or "").strip():
                orig_link = str(hl).strip()
            elif str(fallback_text or "").strip():
                orig_link = str(hl).strip()
    if orig_link and "formulaValue" not in uev and not chips:
        tf_out["link"] = {"uri": orig_link}
    if tf_out:
        uef_out["textFormat"] = tf_out

    payload = {"userEnteredValue": uev, "userEnteredFormat": uef_out}
    if chips:
        payload["chipRuns"] = chips
    elif runs and "stringValue" in uev:
        payload["textFormatRuns"] = runs
    return payload

def sort_vo_truc_so_sheet(wks, sort_mode="time"):
    try:
        all_rows, all_cell_dicts = _fetch_sheet_grid_cells(wks, max_col_letter="O", min_rows=300)
    except Exception as e:
        logger.error(f"Lỗi fetch_sheet_metadata khi sắp xếp: {e}")
        all_rows = wks.get_all_values()
        all_cell_dicts = [[{} for _ in range(15)] for _ in all_rows]

    if len(all_rows) <= 5:
        return

    all_colors = []
    for row_cd in all_cell_dicts:
        row_bgs = []
        for cell in row_cd:
            uef = cell.get("userEnteredFormat", {}) if isinstance(cell, dict) else {}
            bg_candidate = {}
            if "backgroundColor" in uef:
                bg_candidate["backgroundColor"] = uef["backgroundColor"]
            if "backgroundColorStyle" in uef:
                bg_candidate["backgroundColorStyle"] = uef["backgroundColorStyle"]
            row_bgs.append(bg_candidate if _is_custom_bg_color(bg_candidate) else None)
        all_colors.append(row_bgs)

    while len(all_colors) < len(all_rows):
        all_colors.append([None] * 15)
    while len(all_cell_dicts) < len(all_rows):
        all_cell_dicts.append([{} for _ in range(15)])

    try:
        fallback_tab_date = datetime.strptime(wks.title.strip(), "%d/%m/%Y").date()
    except Exception:
        fallback_tab_date = get_vn_today()

    header_idx = _find_trucso_header_idx(all_rows)
    headers_upper = [str(x).strip().upper() for x in all_rows[header_idx]]
    has_tham_dinh = ("THẨM ĐỊNH" in headers_upper)
    has_combined_tg = ("THỜI GIAN ĐĂNG BÀI" in headers_upper or "THỜI GIAN ĐĂNG" in headers_upper)

    if not (has_tham_dinh and has_combined_tg):
        try:
            hdr_cells = []
            for c_i, h_text in enumerate(CONTENT_HEADER):
                hdr_cells.append(gspread.Cell(header_idx + 1, c_i + 1, h_text))
                hdr_cells.append(gspread.Cell(header_idx + 2, c_i + 1, ""))
            if len(headers_upper) >= 15:
                hdr_cells.append(gspread.Cell(header_idx + 1, 15, ""))
                hdr_cells.append(gspread.Cell(header_idx + 2, 15, ""))
            wks.update_cells(hdr_cells)
            hdr_reqs = [
                {"unmergeCells": {"range": {"sheetId": wks.id, "startRowIndex": 0, "endRowIndex": header_idx + 2, "startColumnIndex": 0, "endColumnIndex": 15}}},
                {"mergeCells": {"range": {"sheetId": wks.id, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 14}, "mergeType": "MERGE_ALL"}},
            ]
            for c_i in range(14):
                hdr_reqs.append({"mergeCells": {"range": {"sheetId": wks.id, "startRowIndex": header_idx, "endRowIndex": header_idx + 2, "startColumnIndex": c_i, "endColumnIndex": c_i + 1}, "mergeType": "MERGE_ALL"}})
            hdr_reqs.append({
                "repeatCell": {
                    "range": {"sheetId": wks.id, "startRowIndex": header_idx, "endRowIndex": header_idx + 2, "startColumnIndex": 0, "endColumnIndex": 14},
                    "cell": {
                        "userEnteredFormat": {
                            "backgroundColor": {"red": 0.9, "green": 0.9, "blue": 0.9},
                            "textFormat": {"bold": True, "fontFamily": "Times New Roman"},
                            "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
                            "borders": {"top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, "left": {"style": "SOLID"}, "right": {"style": "SOLID"}}
                        }
                    },
                    "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,borders)"
                }
            })
            wks.spreadsheet.batch_update({"requests": hdr_reqs})
        except Exception as e:
            logger.error(f"Lỗi chuẩn hóa Header 14 cột: {e}")

    start_data_idx = header_idx + 2
    if start_data_idx >= len(all_rows):
        start_data_idx = 5

    split_row_idx = len(all_rows)
    for idx in range(start_data_idx, len(all_rows)):
        r = all_rows[idx]
        b_val = str(r[1] if len(r) > 1 else "").strip().upper()
        c_val = str(r[2] if len(r) > 2 else "").strip().upper()
        d_val = str(r[3] if len(r) > 3 else "").strip().upper()
        if "PHÂN CÔNG TRẢ LỜI BÌNH LUẬN" in b_val or ("LINK" in c_val and "PHỤ TRÁCH" in d_val):
            split_row_idx = idx
            break

    main_slice = all_rows[start_data_idx:split_row_idx]
    main_colors = all_colors[start_data_idx:split_row_idx]
    main_cells = all_cell_dicts[start_data_idx:split_row_idx]
    total_main_slots = len(main_slice)
    if total_main_slots == 0:
        return

    groups = []
    current_group = None
    for idx_slice, raw_r in enumerate(main_slice):
        raw_c = main_colors[idx_slice] if idx_slice < len(main_colors) else [None] * 15
        raw_cd = main_cells[idx_slice] if idx_slice < len(main_cells) else [{} for _ in range(15)]

        if has_tham_dinh and has_combined_tg:
            r_14 = [str(raw_r[c]).strip() if c < len(raw_r) else "" for c in range(14)]
            c_14 = [raw_c[c] if c < len(raw_c) else None for c in range(14)]
            cd_14 = [raw_cd[c] if c < len(raw_cd) else {} for c in range(14)]
            if r_14[11]:
                r_14[11] = format_thoi_gian_dang(r_14[11], None, fallback_tab_date)
                cd_14[11] = {}
        elif has_tham_dinh and not has_combined_tg:
            r_15 = [str(raw_r[c]).strip() if c < len(raw_r) else "" for c in range(15)]
            c_15 = [raw_c[c] if c < len(raw_c) else None for c in range(15)]
            cd_15 = [raw_cd[c] if c < len(raw_cd) else {} for c in range(15)]
            tg_str = format_thoi_gian_dang(r_15[11], r_15[12], fallback_tab_date)
            r_14 = r_15[:11] + [tg_str, r_15[13], r_15[14]]
            c_14 = c_15[:11] + [c_15[11] or c_15[12], c_15[13], c_15[14]]
            cd_14 = cd_15[:11] + [{}, cd_15[13], cd_15[14]]
        else:
            r_old = [str(raw_r[c]).strip() if c < len(raw_r) else "" for c in range(14)]
            c_old = [raw_c[c] if c < len(raw_c) else None for c in range(14)]
            cd_old = [raw_cd[c] if c < len(raw_cd) else {} for c in range(14)]
            tg_str = format_thoi_gian_dang(r_old[10], r_old[11], fallback_tab_date)
            r_14 = r_old[:10] + ["", tg_str, r_old[12], r_old[13]]
            c_14 = c_old[:10] + [None, c_old[10] or c_old[11], c_old[12], c_old[13]]
            cd_14 = cd_old[:10] + [{}, {}, cd_old[12], cd_old[13]]

        if not any(r_14[c] != "" or _extract_uris_from_cell(cd_14[c]) for c in range(1, 14)):
            continue
        if r_14[1] != "" or current_group is None:
            current_group = {"rows": [r_14], "colors": [c_14], "cells": [cd_14]}
            groups.append(current_group)
        else:
            current_group["rows"].append(r_14)
            current_group["colors"].append(c_14)
            current_group["cells"].append(cd_14)

    if not groups:
        return

    cols_to_merge = [1, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    for grp in groups:
        g_rows = grp["rows"]
        g_colors = grp["colors"]
        g_cells = grp["cells"]
        for c_idx in cols_to_merge:
            non_empty_indices = [
                k for k in range(len(g_rows))
                if g_rows[k][c_idx] or _extract_uris_from_cell(g_cells[k][c_idx])
            ]
            if len(non_empty_indices) == 1:
                src_k = non_empty_indices[0]
                g_rows[0][c_idx] = g_rows[src_k][c_idx]
                g_cells[0][c_idx] = g_cells[src_k][c_idx]
            elif len(non_empty_indices) > 1:
                if c_idx in (8, 9, 10, 12):
                    raw_with_urls = [_cell_to_text_with_urls(g_cells[k][c_idx]) or g_rows[k][c_idx] for k in non_empty_indices]
                    uniq_raw = list(dict.fromkeys([x for x in raw_with_urls if x]))
                    if len(uniq_raw) == 1:
                        g_rows[0][c_idx] = g_rows[non_empty_indices[0]][c_idx]
                        g_cells[0][c_idx] = g_cells[non_empty_indices[0]][c_idx]
                    else:
                        g_rows[0][c_idx] = "\n".join(uniq_raw)
                        g_cells[0][c_idx] = {}
                else:
                    src_k = non_empty_indices[0]
                    g_rows[0][c_idx] = g_rows[src_k][c_idx]
                    g_cells[0][c_idx] = g_cells[src_k][c_idx]
            else:
                g_rows[0][c_idx] = ""
                g_cells[0][c_idx] = {}

            for k in range(1, len(g_rows)):
                g_rows[k][c_idx] = ""
                g_cells[k][c_idx] = {}

            custom_bgs = [c_row[c_idx] for c_row in g_colors if _is_custom_bg_color(c_row[c_idx])]
            chosen_bg = custom_bgs[0] if custom_bgs else None
            for k in range(len(g_colors)):
                g_colors[k][c_idx] = chosen_bg

        fb_dinh_dang = next((row[2] for row in g_rows if row[2]), "")
        fb_status = next((row[4] for row in g_rows if row[4]), "")
        for row in g_rows:
            if not row[2] and fb_dinh_dang:
                row[2] = fb_dinh_dang
            if not row[4] and fb_status:
                row[4] = fb_status

    tab_key = wks.title.strip()
    added_map = AI_ENGINE.setdefault("added_order", {})
    order_list = list(added_map.get(tab_key, []))
    if not order_list and len(all_rows) > 1 and len(all_rows[1]) > 13:
        raw_saved = str(all_rows[1][13]).strip()
        if raw_saved.startswith("[") and raw_saved.endswith("]"):
            try:
                order_list = json.loads(raw_saved)
            except Exception:
                order_list = []

    changed_order_list = False
    for grp in groups:
        t_clean = str(grp["rows"][0][1]).strip()
        if t_clean and t_clean not in order_list:
            order_list.append(t_clean)
            changed_order_list = True
    added_map[tab_key] = order_list

    if changed_order_list:
        try:
            wks.update_cell(2, 14, json.dumps(order_list, ensure_ascii=False))
            wks.spreadsheet.batch_update({
                "requests": [{
                    "repeatCell": {
                        "range": {"sheetId": wks.id, "startRowIndex": 1, "endRowIndex": 2, "startColumnIndex": 13, "endColumnIndex": 14},
                        "cell": {"userEnteredFormat": {"textFormat": {"foregroundColor": {"red": 1.0, "green": 1.0, "blue": 1.0}, "fontSize": 1}}},
                        "fields": "userEnteredFormat.textFormat"
                    }
                }]
            })
        except Exception:
            pass

    def _group_sort_key(grp):
        first_r = grp["rows"][0]
        title, dinh_dang, source, nhansu, tg_str = first_r[1], first_r[2], first_r[6], first_r[7], first_r[11]
        plats = [_canonical_platform(row[3]) for row in grp["rows"] if row[3]]
        is_webapp_only = bool(plats) and all(p in ("Web", "App") for p in plats)
        is_cm = _is_chuyen_muc_post(title, source, dinh_dang)
        tier = 0 if not is_webapp_only else (1 if not is_cm else 2)

        t_obj = _parse_post_time(tg_str)
        d_obj = _parse_post_date(tg_str, fallback_tab_date)
        if t_obj is not None:
            has_no_time, sort_date, sort_time = 0, d_obj, t_obj
        else:
            has_no_time, sort_date, sort_time = 1, d_obj, dt_time(23, 59, 59)

        title_k = _abc_sort_key(title)
        src_k = _abc_sort_key(source)
        has_no_src = 0 if str(source).strip() else 1
        btv_k = _abc_sort_key(nhansu)
        has_no_btv = 0 if str(nhansu).strip() else 1

        if sort_mode == "source":
            return (tier, has_no_src, src_k, has_no_time, sort_date, sort_time, title_k)
        elif sort_mode == "btv":
            return (tier, has_no_btv, btv_k, has_no_time, sort_date, sort_time, title_k)
        elif sort_mode == "title":
            return (tier, title_k, has_no_time, sort_date, sort_time)
        else:
            return (tier, has_no_time, sort_date, sort_time, title_k)

    if sort_mode == "keep":
        sorted_groups = groups
    elif sort_mode == "added":
        sorted_groups = sorted(
            groups,
            key=lambda g: order_list.index(str(g["rows"][0][1]).strip()) if str(g["rows"][0][1]).strip() in order_list else 99999
        )
    else:
        sorted_groups = sorted(groups, key=_group_sort_key)

    sorted_rows, sorted_colors, sorted_cells, merge_spans = [], [], [], []
    curr_row_0 = start_data_idx
    curr_stt = 1
    for grp in sorted_groups:
        grp_len = len(grp["rows"])
        for k in range(grp_len):
            r = grp["rows"][k]
            r[0] = str(curr_stt)
            curr_stt += 1
            sorted_rows.append(r)
            sorted_colors.append(grp["colors"][k])
            sorted_cells.append(grp["cells"][k])
        if grp_len > 1:
            merge_spans.append((curr_row_0, curr_row_0 + grp_len))
        curr_row_0 += grp_len

    n_active_rows = len(sorted_rows)
    while len(sorted_rows) < total_main_slots:
        sorted_rows.append([""] * 14)
        sorted_colors.append([None] * 14)
        sorted_cells.append([{} for _ in range(14)])

    wks.spreadsheet.batch_update({
        "requests": [{
            "unmergeCells": {
                "range": {"sheetId": wks.id, "startRowIndex": start_data_idx, "endRowIndex": start_data_idx + total_main_slots, "startColumnIndex": 0, "endColumnIndex": 15}
            }
        }]
    })

    def _make_update_rows(strip_chips=False):
        payload_rows = []
        for r_off in range(len(sorted_rows)):
            r_vals = sorted_rows[r_off]
            r_cols = sorted_colors[r_off]
            r_cds = sorted_cells[r_off]
            cell_objs = []
            for c_off in range(14):
                cell_objs.append(_build_cell_write_payload(
                    r_cds[c_off], r_vals[c_off],
                    bg_override=r_cols[c_off],
                    is_stt=(c_off == 0),
                    force_plain_text=(c_off == 11),
                    strip_chips=strip_chips,
                ))
            payload_rows.append({"values": cell_objs})
        return payload_rows

    update_fields = (
        "userEnteredValue,textFormatRuns,chipRuns,"
        "userEnteredFormat(backgroundColor,backgroundColorStyle,"
        "textFormat.link,textFormat.foregroundColor,textFormat.foregroundColorStyle,"
        "textFormat.underline,textFormat.bold,textFormat.italic,textFormat.strikethrough)"
    )
    try:
        wks.spreadsheet.batch_update({
            "requests": [{
                "updateCells": {
                    "range": {"sheetId": wks.id, "startRowIndex": start_data_idx, "endRowIndex": start_data_idx + len(sorted_rows), "startColumnIndex": 0, "endColumnIndex": 14},
                    "rows": _make_update_rows(strip_chips=False),
                    "fields": update_fields,
                }
            }]
        })
    except Exception as chip_err:
        logger.warning(f"Fallback bỏ chipRuns khi sắp xếp (vẫn giữ URL): {chip_err}")
        wks.spreadsheet.batch_update({
            "requests": [{
                "updateCells": {
                    "range": {"sheetId": wks.id, "startRowIndex": start_data_idx, "endRowIndex": start_data_idx + len(sorted_rows), "startColumnIndex": 0, "endColumnIndex": 14},
                    "rows": _make_update_rows(strip_chips=True),
                    "fields": update_fields,
                }
            }]
        })

    post_requests = []
    if n_active_rows > 0:
        post_requests.append({
            "repeatCell": {
                "range": {"sheetId": wks.id, "startRowIndex": start_data_idx, "endRowIndex": start_data_idx + n_active_rows, "startColumnIndex": 0, "endColumnIndex": 14},
                "cell": {
                    "userEnteredFormat": {
                        "wrapStrategy": "WRAP",
                        "verticalAlignment": "MIDDLE",
                        "textFormat": {"fontFamily": "Times New Roman"},
                        "borders": {"top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, "left": {"style": "SOLID"}, "right": {"style": "SOLID"}}
                    }
                },
                "fields": "userEnteredFormat(wrapStrategy,verticalAlignment,textFormat.fontFamily,borders)"
            }
        })
        for center_col in (0, 11):
            post_requests.append({
                "repeatCell": {
                    "range": {"sheetId": wks.id, "startRowIndex": start_data_idx, "endRowIndex": start_data_idx + n_active_rows, "startColumnIndex": center_col, "endColumnIndex": center_col + 1},
                    "cell": {"userEnteredFormat": {"horizontalAlignment": "CENTER"}},
                    "fields": "userEnteredFormat.horizontalAlignment"
                }
            })
        for r_start, r_end in merge_spans:
            for col_idx in cols_to_merge:
                post_requests.append({
                    "mergeCells": {
                        "range": {"sheetId": wks.id, "startRowIndex": r_start, "endRowIndex": r_end, "startColumnIndex": col_idx, "endColumnIndex": col_idx + 1},
                        "mergeType": "MERGE_ALL"
                    }
                })
    if post_requests:
        wks.spreadsheet.batch_update({"requests": post_requests})
    
def move_group_in_sheet(wks, src_start, src_end, dest_index):
    move_req = {
        "moveDimension": {
            "source": {
                "sheetId": wks.id,
                "dimension": "ROWS",
                "startIndex": int(src_start),
                "endIndex": int(src_end)
            },
            "destinationIndex": int(dest_index)
        }
    }
    wks.spreadsheet.batch_update({"requests": [move_req]})
    
    all_rows = wks.get_all_values()
    stt_updates = []
    current_stt = 1
    for r_idx, row in enumerate(all_rows[5:]):
        sheet_r = r_idx + 6
        r_str = "".join([str(x).strip().upper() for x in row])
        if "PHÂN CÔNG TRẢ LỜI" in r_str:
            break
        val_A = str(row[0]).strip() if len(row) > 0 else ""
        if val_A.isdigit():
            stt_updates.append(gspread.Cell(sheet_r, 1, str(current_stt)))
            current_stt += 1
            
    if stt_updates:
        wks.update_cells(stt_updates)

# ================= KẾT NỐI GOOGLE SHEETS AN TOÀN & CÓ BỘ NHỚ DỰ PHÒNG =================
def _create_fresh_gspread_client():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    if "gcp_service_account" in st.secrets:
        creds_dict = dict(st.secrets["gcp_service_account"])
        if "private_key" in creds_dict and isinstance(creds_dict["private_key"], str):
            creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    elif os.path.exists("key.json"):
        creds = ServiceAccountCredentials.from_json_keyfile_name("key.json", scope)
    else:
        raise FileNotFoundError("Không tìm thấy cấu hình 'gcp_service_account' trong st.secrets hoặc file 'key.json'.")
    return gspread.authorize(creds)

@st.cache_resource(ttl=1800, show_spinner=False)
def _authorize_gspread_client():
    return _create_fresh_gspread_client()

def get_gspread_client_cached():
    global LAST_GSHEET_ERROR
    try:
        return _authorize_gspread_client()
    except Exception as e:
        LAST_GSHEET_ERROR = f"Lỗi xác thực Service Account: {e}"
        try: _authorize_gspread_client.clear()
        except Exception: pass
        return None

def ket_noi_sheet(sheet_name_or_url):
    global LAST_GSHEET_ERROR
    target = str(sheet_name_or_url).strip()
    for attempt in range(3):
        try:
            client = get_gspread_client_cached() if attempt == 0 else _create_fresh_gspread_client()
            if not client:
                continue
            return client.open_by_url(target) if target.startswith("http") else client.open(target)
        except Exception as e:
            LAST_GSHEET_ERROR = f"{type(e).__name__}: {e}"
            try: _authorize_gspread_client.clear()
            except Exception: pass
            time.sleep(0.5 * (attempt + 1))
    return None

def safe_read_records_with_row(wks, retries=3, delay=0.5):
    global LAST_GSHEET_ERROR
    for attempt in range(retries):
        try:
            values = wks.get_all_values()
            if not values: return pd.DataFrame()
            headers = [str(h).strip() for h in values[0]]
            rows = []
            for sheet_row, raw in enumerate(values[1:], start=2):
                if not any(str(cell).strip() for cell in raw):
                    continue
                row = {headers[i] if i < len(headers) and headers[i] else f"Column_{i+1}": raw[i] if i < len(raw) else "" for i in range(len(headers))}
                row["_sheet_row"] = sheet_row
                rows.append(row)
            return pd.DataFrame(rows)
        except Exception as e:
            LAST_GSHEET_ERROR = f"{type(e).__name__}: {e}"
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))
    return pd.DataFrame()

@st.cache_data(ttl=65, show_spinner=False)
def _fetch_vo_truc_so_cached(tab_name):
    sh = ket_noi_sheet(LINK_VO_TRUC_SO)
    if not sh:
        raise RuntimeError("Tam thoi nghen ket noi Vo Truc So")
    try:
        wks = sh.worksheet(tab_name)
    except gspread.exceptions.WorksheetNotFound:
        return False, pd.DataFrame(columns=CONTENT_HEADER), [], []

    try:
        data, cell_dicts = _fetch_sheet_grid_cells(wks, max_col_letter="P", min_rows=300)
    except Exception:
        data = wks.get_all_values()
        cell_dicts = None

    r_roles = (data[1] + [""] * 8)[:8] if len(data) > 1 else [""] * 8
    roster_names = (data[2] + [""] * 8)[:8] if len(data) > 2 else [""] * 8

    if len(data) > 5:
        header_idx = _find_trucso_header_idx(data)
        headers = [str(h).strip().upper() for h in data[header_idx]]
        clean_data = []
        start_data_idx = header_idx + 2
        if start_data_idx >= len(data):
            start_data_idx = 5

        has_td_in_sheet = ("THẨM ĐỊNH" in headers)
        has_combined_tg = ("THỜI GIAN ĐĂNG BÀI" in headers or "THỜI GIAN ĐĂNG" in headers)

        def _get_cell_val(row_offset, col_idx, preserve_urls=False):
            r_list = data[row_offset]
            base_val = str(r_list[col_idx]).strip() if col_idx < len(r_list) else ""
            if preserve_urls and cell_dicts and row_offset < len(cell_dicts):
                cd_row = cell_dicts[row_offset]
                if col_idx < len(cd_row):
                    rich_val = _cell_to_text_with_urls(cd_row[col_idx]).strip()
                    if rich_val:
                        return rich_val
            return base_val

        for r_off in range(start_data_idx, len(data)):
            if has_td_in_sheet and has_combined_tg:
                clean_row = [
                    _get_cell_val(r_off, c, preserve_urls=(c in (12, 13)))
                    for c in range(14)
                ]
            elif has_td_in_sheet and not has_combined_tg:
                tg_val = format_thoi_gian_dang(_get_cell_val(r_off, 11), _get_cell_val(r_off, 12))
                clean_row = (
                    [_get_cell_val(r_off, c) for c in range(11)]
                    + [tg_val, _get_cell_val(r_off, 13, True), _get_cell_val(r_off, 14, True)]
                )
            else:
                tg_val = format_thoi_gian_dang(_get_cell_val(r_off, 10), _get_cell_val(r_off, 11))
                clean_row = (
                    [_get_cell_val(r_off, c) for c in range(10)]
                    + ["", tg_val, _get_cell_val(r_off, 12, True), _get_cell_val(r_off, 13, True)]
                )
            clean_data.append(clean_row)
        df = pd.DataFrame(clean_data, columns=CONTENT_HEADER)
    else:
        df = pd.DataFrame(columns=CONTENT_HEADER)
    res = (True, df, roster_names, r_roles)
    AI_ENGINE["backup_trucso"][tab_name] = res
    return res

def fetch_vo_truc_so(tab_name):
    num_cols = len(CONTENT_HEADER)
    try:
        exists, df, roster_names, r_roles = _fetch_vo_truc_so_cached(tab_name)
    except Exception:
        try: _fetch_vo_truc_so_cached.clear()
        except Exception: pass
        if tab_name in AI_ENGINE["backup_trucso"]:
            exists, df, roster_names, r_roles = AI_ENGINE["backup_trucso"][tab_name]
        else:
            return False, pd.DataFrame(columns=CONTENT_HEADER), [], []

    # Đảm bảo df luôn khớp đúng các cột của CONTENT_HEADER hiện tại
    if not df.empty and list(df.columns) != CONTENT_HEADER:
        for col in CONTENT_HEADER:
            if col not in df.columns:
                df[col] = ""
        df = df[CONTENT_HEADER]

    # Ghép thêm các bài vừa bấm Thêm (Optimistic UI) đang chờ Google Sheet xử lý ngầm
    opt_rows = [op for op in AI_ENGINE.get("optimistic_posts", []) if op.get("tab_name") == tab_name]
    if exists and opt_rows:
        existing_titles = set(df["NỘI DUNG"].astype(str).str.strip().tolist()) if not df.empty else set()
        extra_records = []
        for op in opt_rows:
            if op["title"].strip() not in existing_titles:
                for raw_r in op.get("rows", []):
                    r_list = list(raw_r)
                    # Tự động chuẩn hóa về đúng số cột của CONTENT_HEADER (14 cột)
                    if len(r_list) == 15 and num_cols == 14:
                        tg_merged = format_thoi_gian_dang(r_list[11], r_list[12])
                        r_norm = r_list[:11] + [tg_merged, r_list[13], r_list[14]]
                    else:
                        r_norm = (r_list + [""] * num_cols)[:num_cols]
                    extra_records.append(r_norm)
        if extra_records:
            df_extra = pd.DataFrame(extra_records, columns=CONTENT_HEADER)
            df = pd.concat([df, df_extra], ignore_index=True)
    return exists, df, roster_names, r_roles

    # Ghép thêm các bài vừa bấm Thêm (Optimistic UI) đang chờ Google Sheet xử lý ngầm
    opt_rows = [op for op in AI_ENGINE.get("optimistic_posts", []) if op.get("tab_name") == tab_name]
    if exists and opt_rows:
        existing_titles = set(df["NỘI DUNG"].astype(str).str.strip().tolist()) if not df.empty else set()
        extra_records = []
        for op in opt_rows:
            if op["title"].strip() not in existing_titles:
                extra_records.extend(op["rows"])
        if extra_records:
            df_extra = pd.DataFrame(extra_records, columns=CONTENT_HEADER)
            df = pd.concat([df, df_extra], ignore_index=True)
    return exists, df, roster_names, r_roles

fetch_vo_truc_so.clear = _fetch_vo_truc_so_cached.clear
TODAY_IN_2_SHEET_KEY = "1B1i5H0mfAwFiN6oPxUd6uiJxWW_PjGdhkPb7wbvzh9Q"

@st.cache_data(ttl=120, show_spinner=False)
def fetch_today_in_2(date_str):
    try:
        client = get_gspread_client_cached()
        if not client:
            return False, [], None
        sh_t2 = client.open_by_key(TODAY_IN_2_SHEET_KEY)
        wks = sh_t2.worksheet(date_str)
        return True, wks.get_all_values(), wks.id
    except Exception:
        return False, [], None

def extract_today_in_2_roster(raw_data_t2):
    labels = ['Lãnh đạo Ban', 'LĐP', 'TCSX', 'BT1/MC', 'BT2', 'Hỗ trợ', 'Hiệu đính', 'Thẩm định']
    roster = ["--"] * 8
    for i, row in enumerate(raw_data_t2):
        row_joined = " ".join(str(x) for x in row)
        if "Lãnh đạo Ban" in row_joined or "Lãnh đạo phòng" in row_joined:
            if i + 1 < len(raw_data_t2):
                pulled = raw_data_t2[i + 1]
                roster = [(str(v).strip() if str(v).strip() else "--") for v in (pulled + [""] * 8)[:8]]
            break
    return list(zip(labels, roster))

def render_crew_board_html(roster_names, r_roles, date_str_display):
    def _clean_person(val):
        s = str(val or "").strip()
        return "" if s in ("", "--", "nan", "None") else s

    role_short_map = {
        0: "LĐB",
        1: "LĐP",
        2: "BT1",
        3: "TCSX",
        4: "BT5",
        5: "BT2",
        6: "BT3",
        7: "BT4",
    }
    leads = []
    for idx in (0, 1, 3):
        name = _clean_person(roster_names[idx] if idx < len(roster_names) else "")
        leads.append((role_short_map[idx], name or "Chưa phân công"))

    btv_members = []
    for idx in (2, 5, 6, 7, 4):
        name = _clean_person(roster_names[idx] if idx < len(roster_names) else "")
        if name:
            btv_members.append((role_short_map[idx], name))

    leads_html = "".join(
        f'<span class="crew-chip"><span class="crew-role-tag">{html_lib.escape(r_lbl)}:</span>'
        f'<span class="crew-name-val">{html_lib.escape(p_name)}</span></span>'
        for r_lbl, p_name in leads
    )

    if btv_members:
        btv_html = "".join(
            f'<span class="crew-chip btv-chip"><span class="crew-role-tag">{html_lib.escape(r_lbl)}:</span>'
            f'<span class="crew-name-val">{html_lib.escape(p_name)}</span></span>'
            for r_lbl, p_name in btv_members
        )
    else:
        btv_html = '<span style="font-size:12px;color:#71717A;">Chưa phân công BTV trực số</span>'

    # 2. Lấy kíp Today in 2 cùng ngày
    t2_exists, t2_raw, _ = fetch_today_in_2(date_str_display)
    if t2_exists and t2_raw:
        t2_pairs = extract_today_in_2_roster(t2_raw)
        t2_chips = []
        for lbl, name in t2_pairs:
            clean_n = _clean_person(name)
            if lbl in ("LĐP", "TCSX", "BT1/MC", "BT2"):
                cls = "crew-chip t2-main" if lbl in ("BT1/MC", "BT2") else "crew-chip"
                t2_chips.append(
                    f'<span class="{cls}"><span class="crew-role-tag">{html_lib.escape(lbl)}:</span>'
                    f'<span class="crew-name-val">{html_lib.escape(clean_n or "Chưa phân công")}</span></span>'
                )
            elif clean_n:
                t2_chips.append(
                    f'<span class="crew-chip"><span class="crew-role-tag">{html_lib.escape(lbl)}:</span>'
                    f'<span class="crew-name-val">{html_lib.escape(clean_n)}</span></span>'
                )
        t2_body = f'<div class="crew-lead-row">{"".join(t2_chips)}</div>'
    else:
        t2_body = f'<div style="font-size:12.5px;color:#52525B;padding:4px 0;">Chưa khởi tạo vỏ bản tin <b>Today in 2</b> ngày {html_lib.escape(date_str_display)}.</div>'

    st.markdown(
        f'''
        <div class="crew-board">
            <div class="crew-panel">
                <div class="crew-panel-hdr">
                    <span class="crew-panel-title">👥 Kíp Trực Số ({html_lib.escape(date_str_display)})</span>
                </div>
                <div class="crew-lead-row">{leads_html}</div>
                <div class="crew-section-sub">BTV trực số:</div>
                <div class="crew-lead-row" style="margin-bottom:0;">{btv_html}</div>
            </div>
            <div class="crew-panel">
                <div class="crew-panel-hdr">
                    <span class="crew-panel-title">📺 Kíp Today in 2</span>
                </div>
                {t2_body}
            </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )
    
@st.cache_data(ttl=18000, show_spinner=False)
def _fetch_tai_khoan_cached():
    sh = ket_noi_sheet(SHEET_MAIN)
    if not sh:
        raise RuntimeError(LAST_GSHEET_ERROR or f"Không kết nối được '{SHEET_MAIN}'.")
    wks = sh.worksheet("TaiKhoan")
    df = safe_read_records_with_row(wks)
    if df.empty:
        raise ValueError("Bảng 'TaiKhoan' đang trống hoặc bị nghẽn mạng.")
    AI_ENGINE["backup_users"] = df.copy()
    return df

def load_tai_khoan():
    global LAST_GSHEET_ERROR
    try:
        return _fetch_tai_khoan_cached()
    except Exception as e:
        LAST_GSHEET_ERROR = str(e)
        try: _fetch_tai_khoan_cached.clear()
        except Exception: pass
        if isinstance(AI_ENGINE.get("backup_users"), pd.DataFrame) and not AI_ENGINE["backup_users"].empty:
            return AI_ENGINE["backup_users"]
        return pd.DataFrame()

load_tai_khoan.clear = _fetch_tai_khoan_cached.clear

@st.cache_data(ttl=120, show_spinner=False)
def _fetch_du_lieu_app_cached():
    sh = ket_noi_sheet(SHEET_MAIN)
    if not sh:
        raise RuntimeError(LAST_GSHEET_ERROR or f"Không kết nối được '{SHEET_MAIN}'.")
    df_d = safe_read_records_with_row(sh.worksheet("DuAn"))
    df_c = safe_read_records_with_row(sh.worksheet("CongViec"))
    try: df_cn = safe_read_records_with_row(sh.worksheet("ViecCaNhan"))
    except: df_cn = pd.DataFrame()
    try: df_nk = safe_read_records_with_row(sh.worksheet("NhatKy"))
    except: df_nk = pd.DataFrame()
    res = (df_d, df_c, df_cn, df_nk)
    AI_ENGINE["backup_app_data"] = res
    return res

def load_du_lieu_app():
    try:
        return _fetch_du_lieu_app_cached()
    except Exception:
        try: _fetch_du_lieu_app_cached.clear()
        except Exception: pass
        if AI_ENGINE.get("backup_app_data") is not None:
            return AI_ENGINE["backup_app_data"]
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

load_du_lieu_app.clear = _fetch_du_lieu_app_cached.clear

@st.cache_data(ttl=1800, show_spinner=False)
def get_public_gsheet_as_excel(url):
    try:
        sheet_id_match = re.search(r'/d/([a-zA-Z0-9-_]+)', url)
        if not sheet_id_match: return None
        sheet_id = sheet_id_match.group(1)
        export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
        res = requests.get(export_url, timeout=15)
        if res.status_code == 200: return res.content
    except Exception: pass
    return None

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_and_parse_schedules(url_ldp, url_btv):
    results = {"LDP": pd.DataFrame(), "BTV": pd.DataFrame()}
    
    def _fetch_csv(url, kw):
        try:
            sheet_id_match = re.search(r'/d/([a-zA-Z0-9-_]+)', url)
            if not sheet_id_match: return kw, pd.DataFrame()
            sheet_id = sheet_id_match.group(1)
            
            gid_match = re.search(r'gid=([0-9]+)', url)
            gid = gid_match.group(1) if gid_match else "0"
            
            csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
            res = requests.get(csv_url, timeout=15)
            if res.status_code == 200:
                res.encoding = 'utf-8' 
                df = pd.read_csv(io.StringIO(res.text), header=None)
                return kw, df
        except Exception: pass
        return kw, pd.DataFrame()

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(_fetch_csv, url_ldp, "LDP"),
            executor.submit(_fetch_csv, url_btv, "BTV")
        ]
        for f in concurrent.futures.as_completed(futures):
            k, df = f.result()
            results[k] = df
    return results

# ================= THUẬT TOÁN ĐỌC LỊCH TRỰC LĐP (CHUẨN DẢI NGANG 6 THÁNG) =================
def get_ldp_from_df(df, target_date_obj, list_nv):
    if df is None or df.empty:
        return ""
    d_int = target_date_obj.day
    d_str1 = str(d_int)
    d_str2 = f"{d_int:02d}"
    m = target_date_obj.month
    y = target_date_obj.year

    # Mẫu regex tìm đúng "THÁNG m" (không bị nhầm tháng 1 với tháng 10, 11, 12)
    month_pattern = re.compile(rf"tháng\s*0?{m}(?!\d)", re.IGNORECASE)
    any_month_pattern = re.compile(r"tháng\s*0?\d{1,2}", re.IGNORECASE)

    candidate_blocks = []
    for r in reversed(range(len(df))):
        row_series = df.iloc[r]
        month_cols_in_row = []
        for c_idx, val in enumerate(row_series):
            if pd.isna(val):
                continue
            s_val = str(val).strip()
            if any_month_pattern.search(s_val):
                month_cols_in_row.append((c_idx, s_val))
        if not month_cols_in_row:
            continue

        for idx_m, (c_start, s_text) in enumerate(month_cols_in_row):
            if month_pattern.search(s_text):
                # Nếu tiêu đề có ghi năm (VD: THÁNG 10/2026) thì kiểm tra khớp năm
                years_found = re.findall(r"20\d{2}", s_text)
                year_match = (not years_found) or (str(y) in years_found)
                c_end = month_cols_in_row[idx_m + 1][0] if (idx_m + 1) < len(month_cols_in_row) else len(df.columns)
                candidate_blocks.append((1 if year_match else 0, r, c_start, c_end))

    # Ưu tiên khối khớp đúng năm và nằm ở phía dưới (mới nhất)
    candidate_blocks.sort(key=lambda x: (x[0], x[1]), reverse=True)

    target_col = -1
    header_row = -1

    for _, r_month, c_start, c_end in candidate_blocks:
        for offset in (1, 2, 0):
            r_day = r_month + offset
            if r_day >= len(df):
                continue
            seen_late_day = False
            for c_idx in range(c_start, min(c_end, len(df.columns))):
                d_val = df.iloc[r_day, c_idx]
                if pd.isna(d_val):
                    continue
                s_val = str(d_val).strip()
                if s_val.endswith(".0"):
                    s_val = s_val[:-2]
                # Tránh tràn sang tháng kế tiếp nếu tiêu đề tháng kế tiếp bị gộp/ẩn
                if s_val.isdigit():
                    day_num = int(s_val)
                    if day_num >= 27:
                        seen_late_day = True
                    elif day_num == 1 and seen_late_day and c_idx > c_start + 5:
                        break
                if s_val in (d_str1, d_str2, f"0{d_str1}"):
                    target_col = c_idx
                    header_row = r_day
                    break
            if target_col != -1:
                break
        if target_col != -1:
            break

    if target_col != -1 and header_row != -1:
        for r in range(header_row + 1, min(header_row + 45, len(df))):
            # Dừng nếu chạm vào dải tiêu đề tháng tiếp theo ở phía dưới
            row_sample_str = " ".join([str(df.iloc[r, c]).lower() for c in range(min(15, len(df.columns))) if not pd.isna(df.iloc[r, c])])
            if "tháng " in row_sample_str and ("202" in row_sample_str or "/" in row_sample_str):
                break

            raw_cell = df.iloc[r, target_col]
            if pd.isna(raw_cell):
                continue
            val = _clean_vn_str(raw_cell)
            if not val or val == "nan":
                continue
            # Bỏ qua nếu đang đi công tác nước ngoài, nghỉ phép, ốm
            if any(x in val for x in ["nghỉ", "off", "công tác", "ốm", "italia", "nhật", "séc"]):
                continue

            # Nhận diện người trực "Số" (bao gồm: "Số", "Số - Họp", "Số - Họp - input", "Số - trực phóng sự"...)
            if re.search(r"\bsố\b", val) or "trực số" in val or val in ("x", "lđp", "ldp"):
                name = ""
                for c in [1, 0, 2, 3, 4]:
                    if c >= len(df.columns):
                        continue
                    n = str(df.iloc[r, c]).strip()
                    if n and n.lower() != "nan" and not n.replace(".", "").isdigit() and len(n) > 2 and "stt" not in n.lower() and "họ và tên" not in n.lower():
                        name = n
                        break
                if name:
                    matched = match_nv(name, list_nv)
                    if matched:
                        return matched
    return ""

def get_btv_tcsx_from_df(df, target_date_obj, list_nv):
    res_tcsx = ""
    res_btv = []
    if df is None or df.empty: return res_tcsx, res_btv
    d = target_date_obj.day
    m = target_date_obj.month
    y = target_date_obj.year
    target_col = -1
    header_row = -1
    for r in range(len(df)):
        for c in range(len(df.columns)):
            val = str(df.iloc[r, c]).strip().lower()
            if f"{d:02d}/{m:02d}/{y}" in val or f"{d}/{m}/{y}" in val or f"{y}-{m:02d}-{d:02d}" in val:
                target_col = c
                header_row = r
                break
        if target_col != -1: break
        
    if target_col == -1:
        for r in reversed(range(len(df))):
            for c in range(len(df.columns)):
                val = str(df.iloc[r, c]).strip().lower()
                if len(val) < 30:
                    tokens = re.split(r'[\s\n]+', val)
                    if f"{d:02d}/{m:02d}" in tokens or f"{d}/{m}" in tokens:
                        target_col = c
                        header_row = r
                        break
            if target_col != -1: break
            
    if target_col != -1:
        for r in range(header_row + 1, min(header_row + 200, len(df))):
            val = str(df.iloc[r, target_col]).lower().strip()
            if not val or val == 'nan': continue
            
            name = ""
            for c in range(min(5, len(df.columns))):
                n = str(df.iloc[r, c]).strip()
                if n and n.lower() != 'nan' and not n.isdigit() and len(n) > 2 and "stt" not in n.lower() and "tên" not in n.lower():
                    name = n
                    break
            
            if name:
                matched = match_nv(name, list_nv)
                if matched:
                    if "tcsx" in val:
                        res_tcsx = matched
                    elif "trực số" in val or "số" in val or "btv" in val or val == "x":
                        if not any(k in val for k in ["hỗ trợ", "ht", "công tác", "nghỉ", "off"]):
                            if matched not in res_btv: res_btv.append(matched)
                            
    return res_tcsx, res_btv

def lay_nhan_su_tu_lich_phuc_tap(target_date_obj, list_nv):
    ldp, tcsx, ht = "", "", ""
    btv_list = []
    errors = []
    dfs = fetch_and_parse_schedules(LINK_LICH_LDP, LINK_LICH_BTV_TCSX)
    df_ldp = dfs.get("LDP")
    if df_ldp is None or df_ldp.empty:
        errors.append("⚠️ Không tải được Lịch LĐP. Vui lòng kiểm tra quyền Public của link.")
    else:
        ldp = get_ldp_from_df(df_ldp, target_date_obj, list_nv)
        
    df_btv = dfs.get("BTV")
    if df_btv is None or df_btv.empty:
        errors.append("⚠️ Không tải được Lịch BTV/TCSX. Vui lòng kiểm tra quyền Public của link.")
    else:
        tcsx, btv_list = get_btv_tcsx_from_df(df_btv, target_date_obj, list_nv)
        
    return ldp, tcsx, btv_list, ht, errors

def tu_dong_cap_nhat_thong_ke(date_str, roster):
    try:
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        try: wks_stats = sh_trucso.worksheet("ThongKe")
        except: 
            wks_stats = sh_trucso.add_worksheet("ThongKe", 1000, 20)
            header_stats = ["Ngày trực"] + ROLES_HEADER
            wks_stats.append_row(header_stats)
            format_cell_range(wks_stats, "A1:I1", CellFormat(textFormat=TextFormat(fontFamily="Times New Roman", bold=True), horizontalAlignment='CENTER'))
        
        row_data = [date_str] + roster
        cell_found = wks_stats.find(date_str)
        if cell_found:
            r = cell_found.row
            cells = [gspread.Cell(r, i+1, val) for i, val in enumerate(row_data)]
            wks_stats.update_cells(cells)
            format_cell_range(wks_stats, f"A{r}:I{r}", CellFormat(textFormat=TextFormat(fontFamily="Times New Roman"), backgroundColor=Color(1, 1, 1)))
        else:
            wks_stats.append_row(row_data)
            last_row = len(wks_stats.get_all_values())
            format_cell_range(wks_stats, f"A{last_row}:I{last_row}", CellFormat(textFormat=TextFormat(fontFamily="Times New Roman"), backgroundColor=Color(1, 1, 1)))
    except Exception: pass

def split_text_link(merged_text):
    if pd.isna(merged_text) or not str(merged_text).strip(): return "", ""
    text = str(merged_text)
    urls = re.findall(r'(https?://[^\s]+|(?:drive|docs|youtube)\.google\.com/[^\s]+|youtu\.be/[^\s]+)', text)
    if urls:
        link = urls[-1]
        caption = text.replace(link, "").strip()
        caption = re.sub(r'\n+$', '', caption).strip()
        return caption, link
    return text, ""

def merge_text_link(caption, link):
    caption = str(caption).strip(); link = str(link).strip()
    if caption and link: return f"{caption}\n\n{link}"
    if caption: return caption
    if link: return link
    return ""

def build_appended_comment(history_text, new_text, is_ok_checked):
    parts = []
    if is_ok_checked: parts.append("OK")
    if new_text.strip(): parts.append(new_text.strip())
    added_str = " - ".join(parts)
    if not added_str: return history_text 
    if history_text.strip(): return f"{history_text.strip()}\n{added_str}" 
    return added_str

def get_smart_status(group_df):
    tcsx_cmts = " ".join(group_df['TCSX'].replace('', pd.NA).dropna().astype(str).tolist()).lower()
    ldp_cmts = " ".join(group_df['LĐP'].replace('', pd.NA).dropna().astype(str).tolist()).lower()
    all_cmts = tcsx_cmts + " " + ldp_cmts
    
    link_duyet_vals = group_df['LINK DUYỆT'].replace('', pd.NA).dropna().astype(str).tolist()
    raw_link_duyet = "".join(link_duyet_vals)
    has_link = len(raw_link_duyet) > 5
    
    first_row = group_df.iloc[0]
    status = str(first_row.get('STATUS', '')).lower()
    
    if any(s in status for s in ["đã duyệt", "đã đăng", "posted", "scheduled"]): return "✅ Đã duyệt"
    if "rủi ro" in status: return "🚨 Cảnh báo rủi ro"
    
    tcsx_ok = re.search(r'\bok\b|\bokie\b|\bokay\b|\boke\b', tcsx_cmts)
    ldp_ok = re.search(r'\bok\b|\bokie\b|\bokay\b|\boke\b', ldp_cmts)
    
    btv_keywords = ["đã sửa", "đã update", "upd", "đã chỉnh", "đã thay", "e đã", "em đã", "đã xong", "đã bổ sung", "đã cắt"]
    btv_fixed = any(kw in all_cmts for kw in btv_keywords)
    
    neutral_phrases = ["đã xem", "xem rồi", "good", "được", "tks", "cảm ơn", "ok", "okie", "oke", "okay"]
    negative_keywords = ["sửa", "lỗi", "thiếu", "chưa", "sai", "thêm", "đừng", "sao lại", "cắt", "nhạy cảm", "giật", "không", "ko", "nếu"]
    
    tcsx_is_pure_neutral = any(p in tcsx_cmts for p in neutral_phrases) and not any(w in tcsx_cmts for w in negative_keywords)
    ldp_is_pure_neutral = any(p in ldp_cmts for p in neutral_phrases) and not any(w in ldp_cmts for w in negative_keywords)
    
    if ldp_ok: return "✅ Đã duyệt"
    if btv_fixed: return "🔄 BTV đã sửa"
    if not ldp_ok and len(ldp_cmts.strip()) > 2 and not ldp_is_pure_neutral: return "🔴 Cần sửa"
    if not tcsx_ok and len(tcsx_cmts.strip()) > 2 and not tcsx_is_pure_neutral: return "🔴 Cần sửa"
    if "sửa" in status: return "🔴 Cần sửa"
    if tcsx_ok or "lđp" in status: return "⏳ Chờ LĐP duyệt"
    if has_link or "tcsx" in status: return "👀 Chờ TCSX duyệt"
    return "📝 BTV đang hoàn thiện"

def get_priority_score(status):
    if "🚨 Cảnh báo" in status: return 0
    if "🔴 Cần sửa" in status: return 1
    if "🔄 BTV đã sửa" in status: return 2
    if "⏳ Chờ LĐP" in status: return 3
    if "👀 Chờ TCSX" in status: return 4
    if "📝 BTV đang" in status: return 5
    if "✅ Đã duyệt" in status: return 6
    return 7

def format_title_name(text):
    text = text.upper().replace("VIBES OF VN", "VIBES OF VIETNAM")
    text = text.title()
    replacements = { " Of ": " of ", " At ": " at ", " A ": " a ", " An ": " an ", " The ": " the ", " In ": " in ", " On ": " on ", " To ": " to ", " And ": " and " }
    for old, new in replacements.items(): text = text.replace(old, new)
    return text

def parse_khung_cell(cell_val):
    if pd.isna(cell_val) or str(cell_val).strip() == "": return "", ""
    lines = [line.strip() for line in str(cell_val).split('\n') if line.strip()]
    if not lines: return "", ""
    title = lines[0]
    title = re.sub(r'\(.*?\)', '', title) 
    title = re.sub(r'\s*\b\d{1,2}\'?m?\s*$', '', title) 
    title = title.split('/')[0].strip() 
    title = format_title_name(title)
    desc = ""
    if len(lines) > 1:
        for line in lines[1:]:
            if not line.startswith('(') and "PL" not in line and "PM" not in line:
                desc = line.split('/')[0].strip(); break
    return title, desc

def format_time_col(t):
    if pd.isna(t): return ""
    try:
        if isinstance(t, str):
            t = t.strip()
            if len(t) == 5 and ":" in t: return f"{t}:00"
            return t
        return t.strftime("%H:%M:%S")
    except: return str(t)

# ================= HÀM BÓC TÁCH & HIỂN THỊ META PLANNER TIMELINE (30 PHÚT) =================
def _parse_post_time(val_str):
    if pd.isna(val_str): return None
    s = str(val_str).strip().lower()
    if not s or s in ("nan", "<na>", "none"): return None
    # Loại bỏ phần ngày (dd/mm/yyyy) trước để không nhận nhầm ngày thành giờ
    s_no_date = re.sub(r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b", " ", s)
    s_no_date = re.sub(r"\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b", " ", s_no_date)
    s_no_date = s_no_date.replace("h", ":").replace("g", ":")
    m = re.search(r"\b(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?\b", s_no_date)
    if not m:
        m4 = re.search(r"\b(\d{2})(\d{2})\b", s_no_date)
        if m4:
            hh, mm = int(m4.group(1)), int(m4.group(2))
            if 0 <= hh <= 23 and 0 <= mm <= 59:
                return dt_time(hh, mm, 0)
        return None
    try:
        hh = int(m.group(1))
        mm = int(m.group(2))
        ss = int(m.group(3)) if m.group(3) is not None else 0
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            return dt_time(hh, mm, ss)
    except Exception:
        return None
    return None

def _parse_post_date(val_str, fallback_date):
    if pd.isna(val_str): return fallback_date
    s = str(val_str).strip()
    if not s or s.lower() in ("nan", "<na>", "none"): return fallback_date
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    m = re.search(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?", s)
    if m:
        try:
            d_i = int(m.group(1))
            m_i = int(m.group(2))
            y_i = int(m.group(3)) if m.group(3) else fallback_date.year
            if y_i < 100: y_i += 2000
            return date(y_i, m_i, d_i)
        except Exception:
            pass
    return fallback_date

def _canonical_platform(p_str):
    s = str(p_str or "").strip()
    if not s: return ""
    s_low = s.lower()
    for std_p in OPTS_NEN_TANG:
        if std_p.lower() == s_low:
            return std_p
    if "face" in s_low or s_low == "fb": return "Facebook"
    if "you" in s_low or s_low == "yt": return "Youtube"
    if "linked" in s_low: return "LinkedIn"
    if "insta" in s_low or s_low == "ig": return "Instagram"
    if "tik" in s_low: return "TikTok"
    if "thread" in s_low: return "Threads"
    if "web" in s_low: return "Web"
    if "app" in s_low: return "App"
    return s

def extract_posts_from_tab(tab_name, list_nv):
    try:
        fallback_d = datetime.strptime(tab_name, "%d/%m/%Y").date()
    except Exception:
        fallback_d = get_vn_today()
    exists, df_content, _, _ = fetch_vo_truc_so(tab_name)
    if not exists or df_content.empty:
        return []

    split_idx = len(df_content)
    for i, row in df_content.iterrows():
        b_val = str(row.get('NỘI DUNG', '')).strip().upper()
        if "PHÂN CÔNG TRẢ LỜI BÌNH LUẬN" in b_val:
            split_idx = i
            break
        c_val = str(row.get('ĐỊNH DẠNG', '')).strip().upper()
        d_val = str(row.get('NỀN TẢNG', '')).strip().upper()
        if 'LINK' in c_val and 'PHỤ TRÁCH' in d_val:
            split_idx = i
            break

    df_main = df_content.iloc[:split_idx].copy()
    if df_main.empty:
        return []

    def is_valid_r(row):
        stt = str(row.get('STT', '')).strip()
        nd = str(row.get('NỘI DUNG', '')).strip()
        nt = str(row.get('NỀN TẢNG', '')).strip()
        return any(x not in ('', 'nan', '<NA>', 'None') for x in (stt, nd, nt))

    df_main = df_main[df_main.apply(is_valid_r, axis=1)]
    if df_main.empty:
        return []

    df_main['NỘI DUNG_GROUP'] = df_main['NỘI DUNG'].replace('', pd.NA).ffill()
    df_main = df_main.dropna(subset=['NỘI DUNG_GROUP'])
    df_main = df_main[df_main['NỘI DUNG_GROUP'].astype(str).str.strip() != ""]

    df_main['NHÂN SỰ_FILL'] = df_main['NHÂN SỰ'].replace('', pd.NA).ffill().fillna("Chưa phân công")
    df_main['ĐỊNH DẠNG_FILL'] = df_main['ĐỊNH DẠNG'].replace('', pd.NA).ffill().fillna("")

    records = []
    for prod, grp in df_main.groupby('NỘI DUNG_GROUP', sort=False):
        smart_st = get_smart_status(grp)
        first_tg_raw = ""
        for _, r0 in grp.iterrows():
            if not first_tg_raw and str(r0.get('THỜI GIAN ĐĂNG BÀI', '')).strip():
                first_tg_raw = str(r0.get('THỜI GIAN ĐĂNG BÀI', '')).strip()

        row_indices = list(grp.index)
        for idx_r, r in grp.iterrows():
            plat = _canonical_platform(r.get('NỀN TẢNG', ''))
            if not plat:
                continue
            raw_tg = str(r.get('THỜI GIAN ĐĂNG BÀI', '')).strip() or first_tg_raw
            t_obj = _parse_post_time(raw_tg)
            d_obj = _parse_post_date(raw_tg, fallback_d)
            st_row = str(r.get('STATUS', '')).strip() or smart_st
            btv_norm = normalize_btv_names_strict(r.get('NHÂN SỰ_FILL', ''), list_nv)
            records.append({
                "tab_source": tab_name,
                "row_idx": idx_r,
                "group_indices": row_indices,
                "title": str(prod).strip(),
                "format": str(r.get('ĐỊNH DẠNG_FILL', '')).strip(),
                "platform": plat,
                "status": st_row,
                "smart_status": smart_st,
                "btv": btv_norm,
                "post_date": d_obj,
                "post_date_str": d_obj.strftime("%d/%m/%Y"),
                "post_time": t_obj,
                "post_time_str": t_obj.strftime("%H:%M") if t_obj else "",
            })
    return records

    def is_valid_r(row):
        stt = str(row.get('STT', '')).strip()
        nd = str(row.get('NỘI DUNG', '')).strip()
        nt = str(row.get('NỀN TẢNG', '')).strip()
        return any(x not in ('', 'nan', '<NA>', 'None') for x in (stt, nd, nt))

    df_main = df_main[df_main.apply(is_valid_r, axis=1)]
    if df_main.empty:
        return []

    df_main['NỘI DUNG_GROUP'] = df_main['NỘI DUNG'].replace('', pd.NA).ffill()
    df_main = df_main.dropna(subset=['NỘI DUNG_GROUP'])
    df_main = df_main[df_main['NỘI DUNG_GROUP'].astype(str).str.strip() != ""]

    df_main['NHÂN SỰ_FILL'] = df_main['NHÂN SỰ'].replace('', pd.NA).ffill().fillna("Chưa phân công")
    df_main['ĐỊNH DẠNG_FILL'] = df_main['ĐỊNH DẠNG'].replace('', pd.NA).ffill().fillna("")

    records = []
    for prod, grp in df_main.groupby('NỘI DUNG_GROUP', sort=False):
        smart_st = get_smart_status(grp)
        # Kế thừa GIỜ ĐĂNG / NGÀY ĐĂNG từ dòng đầu của bài viết nếu các dòng nền tảng bị gộp ô
        first_time_raw = ""
        first_date_raw = ""
        for _, r0 in grp.iterrows():
            if not first_time_raw and str(r0.get('GIỜ ĐĂNG', '')).strip():
                first_time_raw = str(r0.get('GIỜ ĐĂNG', '')).strip()
            if not first_date_raw and str(r0.get('NGÀY ĐĂNG', '')).strip():
                first_date_raw = str(r0.get('NGÀY ĐĂNG', '')).strip()

        row_indices = list(grp.index)
        for idx_r, r in grp.iterrows():
            plat = _canonical_platform(r.get('NỀN TẢNG', ''))
            if not plat:
                continue
            raw_t = str(r.get('GIỜ ĐĂNG', '')).strip() or first_time_raw
            raw_d = str(r.get('NGÀY ĐĂNG', '')).strip() or first_date_raw
            t_obj = _parse_post_time(raw_t)
            d_obj = _parse_post_date(raw_d, fallback_d)
            st_row = str(r.get('STATUS', '')).strip() or smart_st
            btv_norm = normalize_btv_names_strict(r.get('NHÂN SỰ_FILL', ''), list_nv)
            records.append({
                "tab_source": tab_name,
                "row_idx": idx_r,
                "group_indices": row_indices,
                "title": str(prod).strip(),
                "format": str(r.get('ĐỊNH DẠNG_FILL', '')).strip(),
                "platform": plat,
                "status": st_row,
                "smart_status": smart_st,
                "btv": btv_norm,
                "post_date": d_obj,
                "post_date_str": d_obj.strftime("%d/%m/%Y"),
                "post_time": t_obj,
                "post_time_str": t_obj.strftime("%H:%M") if t_obj else "",
            })
    return records

def collect_planner_posts(target_dates, list_nv, extra_source_tabs=None):
    tabs_to_scan = []
    for d in target_dates:
        t_str = d.strftime("%d/%m/%Y")
        if t_str not in tabs_to_scan:
            tabs_to_scan.append(t_str)
    if extra_source_tabs:
        for t_str in extra_source_tabs:
            if t_str and t_str not in tabs_to_scan:
                tabs_to_scan.append(t_str)
    # Quét thêm các tab đã có sẵn trong bộ nhớ RAM (để bắt các bài làm trước hẹn lịch đăng sang ngày khác)
    for cached_tab in list(AI_ENGINE.get("backup_trucso", {}).keys()):
        if cached_tab not in tabs_to_scan:
            tabs_to_scan.append(cached_tab)

    all_posts = []
    seen_keys = set()
    target_set = set(target_dates)
    for t_name in tabs_to_scan:
        for item in extract_posts_from_tab(t_name, list_nv):
            if item["post_date"] in target_set:
                uniq_k = (item["tab_source"], item["row_idx"], item["platform"], item["title"])
                if uniq_k not in seen_keys:
                    seen_keys.add(uniq_k)
                    all_posts.append(item)
    return all_posts

@st.fragment(run_every="65s")
def render_meta_planner_section(default_date, current_trucso_tab, list_nv, key_prefix="main_planner"):
    c_hdr_plan, c_btn_plan = st.columns([4.2, 0.8])
    with c_hdr_plan:
        st.markdown("#### 🗓️ LỊCH BÀI ĐĂNG")
        st.caption("Giúp TCSX và BTV kiểm soát lịch đăng trên mọi nền tảng, tự động phát hiện các bài đăng trùng hoặc sát giờ nhau (< 30 phút) để điều phối hợp lý. (Tự động làm mới mỗi 30s)")
    with c_btn_plan:
        if st.button("🔄 Làm mới", key=f"{key_prefix}_btn_refresh", use_container_width=True):
            clear_trucso_cache()

    c_ctrl1, c_ctrl2, c_ctrl3 = st.columns([1.1, 1.5, 2.4])
    with c_ctrl1:
        planner_date = st.date_input(
            "📅 Ngày xem lịch đăng:",
            value=default_date,
            format="DD/MM/YYYY",
            key=f"{key_prefix}_date"
        )
        
    with c_ctrl2:
        view_type = st.radio(
            "Chế độ hiển thị:",
            ["📐 Timeline 30 Phút (Đa nền tảng)", "📅 Lịch Tuần (Kiểu Meta Planner)"],
            horizontal=False,
            key=f"{key_prefix}_view"
        )
    with c_ctrl3:
        opt_selected = st.multiselect(
            "➕ Tùy chọn hiện thêm các nền tảng khác:",
            options=OPTIONAL_PLATFORMS,
            default=["TikTok", "Threads", "Web", "App"],
            key=f"{key_prefix}_opt_plats"
        )

    active_platforms = MANDATORY_PLATFORMS + [p for p in OPTIONAL_PLATFORMS if p in opt_selected]

    if "Timeline 30 Phút" in view_type:
        # Lấy toàn bộ bài có NGÀY ĐĂNG == planner_date (từ vỏ ngày đó + vỏ hiện tại + cache)
        posts_day = collect_planner_posts(
            [planner_date],
            list_nv,
            extra_source_tabs=[current_trucso_tab, get_vn_today().strftime("%d/%m/%Y")]
        )
        scheduled_posts = [p for p in posts_day if p["post_time"] is not None and p["platform"] in active_platforms]
        unscheduled_posts = [p for p in posts_day if p["post_time"] is None and p["platform"] in active_platforms]

        # Kiểm tra xung đột giãn cách < 30 phút
        same_plat_conflicts = set()
        cross_plat_warnings = set()
        conflict_messages = []

        # 1. Xung đột trên CÙNG nền tảng (< 30 phút)
        for plat in active_platforms:
            p_list = sorted(
                [p for p in scheduled_posts if p["platform"] == plat],
                key=lambda x: (x["post_time"].hour * 60 + x["post_time"].minute)
            )
            for idx_a in range(len(p_list)):
                for idx_b in range(idx_a + 1, len(p_list)):
                    pa, pb = p_list[idx_a], p_list[idx_b]
                    min_a = pa["post_time"].hour * 60 + pa["post_time"].minute
                    min_b = pb["post_time"].hour * 60 + pb["post_time"].minute
                    diff = abs(min_b - min_a)
                    if diff < 30:
                        same_plat_conflicts.add((pa["tab_source"], pa["row_idx"]))
                        same_plat_conflicts.add((pb["tab_source"], pb["row_idx"]))
                        conflict_messages.append(
                            f"🚨 **{plat} ({pa['post_time_str']} & {pb['post_time_str']})**: Bài *\"{pa['title'][:45]}\"* và *\"{pb['title'][:45]}\"* cách nhau **{diff} phút** (< 30 phút)!"
                        )

        # 2. Xung đột GIỮA CÁC nền tảng khác nhau (< 30 phút)
        all_sorted = sorted(
            scheduled_posts,
            key=lambda x: (x["post_time"].hour * 60 + x["post_time"].minute)
        )
        for idx_a in range(len(all_sorted)):
            for idx_b in range(idx_a + 1, len(all_sorted)):
                pa, pb = all_sorted[idx_a], all_sorted[idx_b]
                if pa["platform"] == pb["platform"]:
                    continue
                if pa["title"] == pb["title"]:
                    continue
                min_a = pa["post_time"].hour * 60 + pa["post_time"].minute
                min_b = pb["post_time"].hour * 60 + pb["post_time"].minute
                diff = abs(min_b - min_a)
                if diff < 30:
                    cross_plat_warnings.add((pa["tab_source"], pa["row_idx"]))
                    cross_plat_warnings.add((pb["tab_source"], pb["row_idx"]))

        # Thanh tóm tắt trạng thái
        k1, k2, k3, k4 = st.columns([1, 1, 1, 1.5])
        k1.metric("📌 Lượt đăng đã xếp giờ", len(scheduled_posts))
        k2.metric("⏳ Chưa xếp giờ đăng", len(unscheduled_posts))
        k3.metric("🚨 Vi phạm giãn cách <30p", len(conflict_messages))
        with k4:
            slot_filter = st.selectbox(
                "🔍 Khung giờ hiển thị trên bảng cuộn:",
                ["Toàn bộ 24 giờ (00:00 - 23:30)", "Khung giờ hoạt động (06:00 - 23:30)", "Chỉ hiện các khung giờ đã có bài"],
                index=0,
                key=f"{key_prefix}_slot_filter"
            )

        if conflict_messages:
            with st.container(border=True):
                st.error("⚠️ **PHÁT HIỆN BÀI ĐĂNG TRÙNG HOẶC QUÁ SÁT GIỜ (< 30 PHÚT):**")
                for msg in conflict_messages[:8]:
                    st.markdown(f"- {msg}")
# === CÔNG CỤ ĐẨY GIỜ HÀNG LOẠT (+30P / +1H / +1H30 / -30P) ===
        if scheduled_posts:
            with st.expander("⏩ ĐẨY GIỜ HÀNG LOẠT (Khi sếp duyệt muộn: +30p / +1h / +1h30)", expanded=False):
                # Gom theo từng đầu bài duy nhất (tránh đẩy trùng 4 lần nếu 1 bài đăng 4 nền tảng)
                unique_sched_groups = {}
                for p in scheduled_posts:
                    g_key = (p["tab_source"], min(p["group_indices"]))
                    if g_key not in unique_sched_groups:
                        unique_sched_groups[g_key] = {
                            "tab_source": p["tab_source"],
                            "group_indices": list(p["group_indices"]),
                            "title": p["title"],
                            "post_date": p["post_date"],
                            "post_time": p["post_time"],
                            "post_time_str": p["post_time_str"],
                            "smart_status": p["smart_status"],
                            "status": p["status"],
                            "platforms": [p["platform"]],
                        }
                    else:
                        if p["platform"] not in unique_sched_groups[g_key]["platforms"]:
                            unique_sched_groups[g_key]["platforms"].append(p["platform"])

                sorted_groups_day = sorted(
                    unique_sched_groups.values(),
                    key=lambda x: (x["post_time"].hour * 60 + x["post_time"].minute, x["title"])
                )
                done_kw_shift = ("đã đăng", "posted", "scheduled", "hủy", "huy")
                time_choices = sorted(list({g["post_time_str"] for g in sorted_groups_day}))

                def _is_done_group(g):
                    combined = f"{g['smart_status']} {g['status']}".lower()
                    return any(k in combined for k in done_kw_shift)

                # Mặc định chọn mốc giờ của bài chưa đăng sớm nhất trong ngày
                first_pending_t = next((g["post_time_str"] for g in sorted_groups_day if not _is_done_group(g)), time_choices[0])

                sb1, sb2, sb3 = st.columns([1.3, 1.3, 1.8])
                with sb1:
                    start_cutoff_str = st.selectbox(
                        "Đẩy từ mốc giờ (≥):",
                        options=time_choices,
                        index=time_choices.index(first_pending_t),
                        key=f"{key_prefix}_bulk_start",
                    )
                with sb2:
                    end_opts = ["Hết ngày (tất cả phía sau)"] + [t for t in time_choices if t >= start_cutoff_str]
                    end_cutoff_str = st.selectbox(
                        "Đến mốc giờ (≤):",
                        options=end_opts,
                        index=0,
                        key=f"{key_prefix}_bulk_end",
                    )
                with sb3:
                    st.markdown("<div style='margin-top:26px;'></div>", unsafe_allow_html=True)
                    skip_done = st.checkbox(
                        "Bỏ qua bài Đã đăng / Posted / Scheduled / Hủy",
                        value=True,
                        key=f"{key_prefix}_bulk_skip_done",
                    )

                start_min = int(start_cutoff_str[:2]) * 60 + int(start_cutoff_str[3:5])
                end_min = 24 * 60 if end_cutoff_str.startswith("Hết ngày") else (int(end_cutoff_str[:2]) * 60 + int(end_cutoff_str[3:5]))

                target_groups = []
                for g in sorted_groups_day:
                    g_min = g["post_time"].hour * 60 + g["post_time"].minute
                    if g_min < start_min or g_min > end_min:
                        continue
                    if skip_done and _is_done_group(g):
                        continue
                    target_groups.append(g)

                if not target_groups:
                    st.info("Không có bài viết nào phù hợp với mốc giờ và bộ lọc hiện tại.")
                else:
                    preview_df = pd.DataFrame([
                        {
                            "Giờ hiện tại": g["post_time_str"],
                            "Nếu +30p": (datetime.combine(g["post_date"], g["post_time"]) + timedelta(minutes=30)).strftime("%H:%M (%d/%m)"),
                            "Nếu +1h": (datetime.combine(g["post_date"], g["post_time"]) + timedelta(minutes=60)).strftime("%H:%M (%d/%m)"),
                            "Nếu +1h30": (datetime.combine(g["post_date"], g["post_time"]) + timedelta(minutes=90)).strftime("%H:%M (%d/%m)"),
                            "Bài viết": g["title"][:60],
                            "Trạng thái": g["smart_status"],
                        }
                        for g in target_groups
                    ])
                    st.caption(f"Sẽ áp dụng cho **{len(target_groups)} đầu bài** (tự động đồng bộ cột *THỜI GIAN ĐĂNG BÀI*, giữ nguyên mọi hyperlink):")
                    st.dataframe(preview_df, use_container_width=True, hide_index=True)

                    def _run_bulk_shift(delta_mins, label_txt):
                        shift_payload = []
                        for g in target_groups:
                            new_dt = datetime.combine(g["post_date"], g["post_time"]) + timedelta(minutes=delta_mins)
                            shift_payload.append({
                                "tab_source": g["tab_source"],
                                "group_indices": g["group_indices"],
                                "new_time_str": new_dt.strftime("%H:%M:%S"),
                                "new_date_str": new_dt.strftime("%d/%m/%Y"),
                            })
                        with st.spinner(f"⏳ Đang {label_txt.lower()} cho {len(shift_payload)} đầu bài..."):
                            cnt, errs = bulk_shift_schedule_sync(shift_payload)
                        if errs:
                            st.error("Có lỗi ở một số tab: " + " | ".join(errs))
                        else:
                            st.success(f"✅ Đã {label_txt.lower()} thành công cho {cnt} đầu bài!")
                            time.sleep(0.4)
                            st.rerun()

                    bb1, bb2, bb3, bb4 = st.columns(4)
                    if bb1.button("⏩ Lùi +30 phút", key=f"{key_prefix}_sh_30", use_container_width=True):
                        _run_bulk_shift(30, "Lùi +30 phút")
                    if bb2.button("⏩ Lùi +1 tiếng", key=f"{key_prefix}_sh_60", type="primary", use_container_width=True):
                        _run_bulk_shift(60, "Lùi +1 tiếng")
                    if bb3.button("⏩ Lùi +1 tiếng 30", key=f"{key_prefix}_sh_90", use_container_width=True):
                        _run_bulk_shift(90, "Lùi +1 tiếng 30")
                    if bb4.button("⏪ Kéo sớm -30 phút", key=f"{key_prefix}_sh_m30", use_container_width=True):
                        _run_bulk_shift(-30, "Kéo sớm -30 phút")
        # Xây dựng danh sách 48 block 30 phút trong ngày
        all_slots = []
        for h in range(24):
            for m_slot in (0, 30):
                all_slots.append((h, m_slot, h * 60 + m_slot, f"{h:02d}:{m_slot:02d}"))

        # Map bài đăng vào từng block 30 phút: [slot_idx][platform]
        slot_map = {s[3]: {p: [] for p in active_platforms} for s in all_slots}
        occupied_minutes_by_plat = {p: [] for p in active_platforms}

        for p_item in scheduled_posts:
            total_m = p_item["post_time"].hour * 60 + p_item["post_time"].minute
            slot_h = p_item["post_time"].hour
            slot_m = 30 if p_item["post_time"].minute >= 30 else 0
            slot_label = f"{slot_h:02d}:{slot_m:02d}"
            if slot_label in slot_map and p_item["platform"] in slot_map[slot_label]:
                slot_map[slot_label][p_item["platform"]].append(p_item)
                occupied_minutes_by_plat[p_item["platform"]].append((total_m, p_item["post_time_str"], p_item["title"]))

        # Lọc các dòng giờ hiển thị
        visible_slots = []
        for h, m_slot, total_m, s_label in all_slots:
            has_any_post = any(len(slot_map[s_label][p]) > 0 for p in active_platforms)
            if slot_filter == "Chỉ hiện các khung giờ đã có bài":
                if has_any_post:
                    visible_slots.append((h, m_slot, total_m, s_label, has_any_post))
            elif slot_filter == "Khung giờ hoạt động (06:00 - 23:30)":
                if h >= 6 or has_any_post:
                    visible_slots.append((h, m_slot, total_m, s_label, has_any_post))
            else:
                visible_slots.append((h, m_slot, total_m, s_label, has_any_post))

        if not visible_slots:
            st.info(f"📭 Chưa có bài viết nào được đặt Giờ đăng trong ngày {planner_date.strftime('%d/%m/%Y')}.")
        else:
            # Render bảng HTML cuộn mượt chuẩn Meta Planner
            html_parts = ['<div class="meta-planner-wrap"><table class="meta-table"><thead><tr>']
            html_parts.append('<th class="time-col-hdr">⏰ KHUNG GIỜ<br><span style="font-size:10.5px;font-weight:500;color:#65676b;">(Block 30p)</span></th>')
            for plat in active_platforms:
                p_label, p_color = PLATFORM_BADGE_STYLE.get(plat, (plat, "#1877f2"))
                plat_count = sum(len(slot_map[s[3]][plat]) for s in all_slots)
                mandatory_tag = ' <span style="font-size:10px;color:#059669;">●</span>' if plat in MANDATORY_PLATFORMS else ''
                html_parts.append(
                    f'<th><span style="color:{p_color};font-size:13.5px;">{p_label}</span>{mandatory_tag}'
                    f'<div style="font-size:11px;font-weight:500;color:#65676b;margin-top:2px;">{plat_count} bài đã xếp giờ</div></th>'
                )
            html_parts.append('</tr></thead><tbody>')

            for h, m_slot, slot_start_min, s_label, has_any_post in visible_slots:
                row_cls = "slot-busy" if has_any_post else ""
                end_m = slot_start_min + 29
                end_label = f"{end_m // 60:02d}:{end_m % 60:02d}"
                html_parts.append(
                    f'<tr class="{row_cls}"><td class="time-cell">{s_label}<div style="font-size:10px;font-weight:400;color:#8d949e;">đến {end_label}</div></td>'
                )
                for plat in active_platforms:
                    cell_posts = slot_map[s_label][plat]
                    html_parts.append('<td>')
                    if cell_posts:
                        for cp in sorted(cell_posts, key=lambda x: x["post_time"]):
                            is_same_conf = (cp["tab_source"], cp["row_idx"]) in same_plat_conflicts
                            is_cross_warn = (cp["tab_source"], cp["row_idx"]) in cross_plat_warnings
                            card_cls = "meta-card conflict" if is_same_conf else ("meta-card cross-warn" if is_cross_warn else "meta-card")
                            badge_cls = "meta-time-badge conflict-badge" if is_same_conf else "meta-time-badge"
                            _, p_color = PLATFORM_BADGE_STYLE.get(plat, (plat, "#1877f2"))
                            style_border = "" if (is_same_conf or is_cross_warn) else f'style="border-left-color:{p_color};"'
                            safe_title = html_lib.escape(cp["title"])
                            safe_btv = html_lib.escape(get_short_name(cp["btv"]))
                            safe_fmt = html_lib.escape(cp["format"] or "Tin bài")
                            safe_st = html_lib.escape(cp["smart_status"])
                            warn_txt = ' <span style="color:#dc3545;font-weight:700;">⚠️ Sát giờ <30p</span>' if is_same_conf else (
                                ' <span style="color:#d97706;font-weight:700;">⚡ Sát giờ nền tảng khác</span>' if is_cross_warn else ''
                            )
                            html_parts.append(
                                f'<div class="{card_cls}" {style_border}>'
                                f'<div class="meta-card-top"><span class="{badge_cls}">🕒 {cp["post_time_str"]}</span><span>{safe_st}</span></div>'
                                f'<div class="meta-card-title">{safe_title}</div>'
                                f'<div class="meta-card-sub"><span>🎬 {safe_fmt}</span><span>👤 {safe_btv}{warn_txt}</span></div>'
                                f'</div>'
                            )
                    else:
                        # Kiểm tra xem khung 30p này có nằm sát <30p với bài ở khung liền kề trên cùng nền tảng không
                        near_other = None
                        for occ_min, occ_time_str, occ_title in occupied_minutes_by_plat[plat]:
                            if abs(slot_start_min - occ_min) < 30:
                                near_other = occ_time_str
                                break
                        if near_other:
                            html_parts.append(f'<div class="slot-cooldown-pill">⏳ Giãn cách 30p (Có bài lúc {near_other})</div>')
                        else:
                            html_parts.append('<div class="slot-empty-pill">+ Trống (Có thể xếp bài)</div>')
                    html_parts.append('</td>')
                html_parts.append('</tr>')

            html_parts.append('</tbody></table></div>')
            st.markdown("".join(html_parts), unsafe_allow_html=True)

        # Hiển thị các bài trong ngày nhưng CHƯA ĐẶT GIỜ ĐĂNG và Công cụ xếp/đổi giờ nhanh
        if unscheduled_posts:
            with st.expander(f"📌 Có {len(unscheduled_posts)} lượt nền tảng trong ngày {planner_date.strftime('%d/%m/%Y')} CHƯA ĐẶT GIỜ ĐĂNG (Bấm để xem)", expanded=False):
                df_un = pd.DataFrame([
                    {
                        "Tiêu đề bài": p["title"],
                        "Nền tảng": p["platform"],
                        "Định dạng": p["format"],
                        "BTV": p["btv"],
                        "Tiến độ": p["smart_status"],
                        "Vỏ trực số gốc": p["tab_source"]
                    }
                    for p in unscheduled_posts
                ])
                st.dataframe(df_un, use_container_width=True, hide_index=True)

        # Công cụ Đổi / Xếp giờ đăng nhanh ngay dưới Timeline
        if posts_day:
            with st.expander("⚡ ĐỔI NHANH GIỜ ĐĂNG / NGÀY ĐĂNG 1 BÀI LẺ", expanded=False):
                with st.form(f"{key_prefix}_quick_sched_form"):
                    options_map = {}
                    for p in posts_day:
                        t_disp = p["post_time_str"] if p["post_time_str"] else "Chưa xếp giờ"
                        lbl = f"[{p['platform']} | {t_disp} - {p['post_date_str']}] {p['title']} (Vỏ {p['tab_source']})"
                        options_map[lbl] = p
                    sel_post_lbl = st.selectbox("Chọn bài viết cần xếp hoặc đổi lịch:", list(options_map.keys()))
                    q_c1, q_c2 = st.columns(2)
                    new_q_time = q_c1.time_input("⏰ Giờ đăng mới:", value=dt_time(9, 0), step=timedelta(minutes=15), key=f"{key_prefix}_qt")
                    new_q_date = q_c2.date_input("📅 Ngày đăng mới:", value=planner_date, format="DD/MM/YYYY", key=f"{key_prefix}_qd")
                    st.caption("Do cột THỜI GIAN ĐĂNG BÀI gộp chung cho các nền tảng cùng bài, thao tác sẽ cập nhật cho toàn bộ đầu bài này.")

                    if st.form_submit_button("💾 CẬP NHẬT LỊCH ĐĂNG NGAY", type="primary", use_container_width=True):
                        chosen_p = options_map[sel_post_lbl]
                        t_str_formatted = new_q_time.strftime("%H:%M:%S") if new_q_time else ""
                        d_str_formatted = new_q_date.strftime("%d/%m/%Y")
                        with st.spinner("⏳ Đang cập nhật lịch đăng..."):
                            try:
                                quick_reschedule_sync(chosen_p["tab_source"], chosen_p["group_indices"], t_str_formatted, d_str_formatted)
                                st.success(f"✅ Đã xếp lịch '{chosen_p['title']}' vào lúc {new_q_time.strftime('%H:%M')} ngày {d_str_formatted}!")
                                time.sleep(0.3)
                                st.rerun()
                            except Exception as q_err:
                                st.error(f"Lỗi khi cập nhật lịch: {q_err}")
                                
    else:
        # CHẾ ĐỘ XEM LỊCH TUẦN (7 NGÀY KIỂU META PLANNER)
        monday = planner_date - timedelta(days=planner_date.weekday())
        week_dates = [monday + timedelta(days=i) for i in range(7)]
        day_names_vn = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]

        st.markdown(f"**📅 Tuần từ {week_dates[0].strftime('%d/%m/%Y')} đến {week_dates[-1].strftime('%d/%m/%Y')}**")
        week_posts = collect_planner_posts(
            week_dates,
            list_nv,
            extra_source_tabs=[current_trucso_tab, get_vn_today().strftime("%d/%m/%Y")]
        )
        week_posts = [p for p in week_posts if p["platform"] in active_platforms]

        html_w = ['<div class="meta-planner-wrap"><table class="meta-table"><thead><tr>']
        for i_d, d_obj in enumerate(week_dates):
            is_today_col = (d_obj == planner_date)
            hdr_bg = 'style="background:#e7f3ff;color:#1877f2;"' if is_today_col else ''
            cnt_d = sum(1 for p in week_posts if p["post_date"] == d_obj)
            html_w.append(
                f'<th {hdr_bg}>{day_names_vn[i_d]} {d_obj.strftime("%d/%m")}'
                f'<div style="font-size:11px;font-weight:500;color:#65676b;">{cnt_d} lượt đăng</div></th>'
            )
        html_w.append('</tr></thead><tbody><tr>')

        for d_obj in week_dates:
            day_items = [p for p in week_posts if p["post_date"] == d_obj]
            day_items.sort(key=lambda x: (x["post_time"] is None, x["post_time"] or dt_time(23, 59)))
            html_w.append('<td style="min-width:200px;background:#f7f8fa;">')
            if not day_items:
                html_w.append('<div class="slot-empty-pill">Chưa có lịch bài</div>')
            else:
                for cp in day_items:
                    p_label, p_color = PLATFORM_BADGE_STYLE.get(cp["platform"], (cp["platform"], "#1877f2"))
                    t_disp = cp["post_time_str"] if cp["post_time_str"] else "Chưa chốt giờ"
                    safe_title = html_lib.escape(cp["title"])
                    safe_btv = html_lib.escape(get_short_name(cp["btv"]))
                    html_w.append(
                        f'<div class="meta-card" style="border-left-color:{p_color};">'
                        f'<div class="meta-card-top"><span class="meta-time-badge">🕒 {t_disp}</span>'
                        f'<span style="color:{p_color};">{p_label}</span></div>'
                        f'<div class="meta-card-title">{safe_title}</div>'
                        f'<div class="meta-card-sub"><span>{html_lib.escape(cp["smart_status"])}</span><span>👤 {safe_btv}</span></div>'
                        f'</div>'
                    )
            html_w.append('</td>')
        html_w.append('</tr></tbody></table></div>')
        st.markdown("".join(html_w), unsafe_allow_html=True)

def dinh_dang_dep(wks, roster_vals):
    date_str_display = wks.title
    row1 = [f"VỎ TRỰC SỐ VIETNAM TODAY {date_str_display}"] + [""]*13
    row2 = ROLES_HEADER + [""]*6
    row3 = roster_vals + [""]*6
    row4 = CONTENT_HEADER
    row5 = [""]*14  
    
    wks.update('A1:N5', [row1, row2, row3, row4, row5])
    requests = []
    
    requests.append({
        "repeatCell": {
            "range": {"sheetId": wks.id, "startRowIndex": 0, "endRowIndex": 1000, "startColumnIndex": 0, "endColumnIndex": 20},
            "cell": {"userEnteredFormat": {"textFormat": {"fontFamily": "Times New Roman"}}},
            "fields": "userEnteredFormat.textFormat.fontFamily"
        }
    })
    
    requests.append({
        "mergeCells": {
            "range": {"sheetId": wks.id, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 14},
            "mergeType": "MERGE_ALL"
        }
    })
    
    for c in range(14):
        requests.append({
            "mergeCells": {
                "range": {"sheetId": wks.id, "startRowIndex": 3, "endRowIndex": 5, "startColumnIndex": c, "endColumnIndex": c+1},
                "mergeType": "MERGE_ALL"
            }
        })
        
    fmt_title = {
        "textFormat": {"bold": True, "fontSize": 14, "foregroundColor": {"red": 1.0, "green": 0.0, "blue": 0.0}, "fontFamily": "Times New Roman"},
        "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE",
        "backgroundColor": {"red": 1.0, "green": 1.0, "blue": 1.0}
    }
    requests.append({
        "repeatCell": {
            "range": {"sheetId": wks.id, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 14},
            "cell": {"userEnteredFormat": fmt_title}, 
            "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,backgroundColor)"
        }
    })
    
    fmt_roles = {
        "textFormat": {"bold": True, "fontFamily": "Times New Roman"},
        "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
        "borders": {
            "top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, 
            "left": {"style": "SOLID"}, "right": {"style": "SOLID"}
        }
    }
    requests.append({
        "repeatCell": {
            "range": {"sheetId": wks.id, "startRowIndex": 1, "endRowIndex": 3, "startColumnIndex": 0, "endColumnIndex": 8},
            "cell": {"userEnteredFormat": fmt_roles}, 
            "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,borders)"
        }
    })
    
    fmt_header = {
        "backgroundColor": {"red": 0.9, "green": 0.9, "blue": 0.9},
        "textFormat": {"bold": True, "fontFamily": "Times New Roman"},
        "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
        "borders": {
            "top": {"style": "SOLID"}, "bottom": {"style": "SOLID"}, 
            "left": {"style": "SOLID"}, "right": {"style": "SOLID"}
        }
    }
    requests.append({
        "repeatCell": {
            "range": {"sheetId": wks.id, "startRowIndex": 3, "endRowIndex": 5, "startColumnIndex": 0, "endColumnIndex": 14},
            "cell": {"userEnteredFormat": fmt_header}, 
            "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,borders)"
        }
    })
    
    col_widths = [60, 250, 115, 90, 90, 75, 75, 120, 140, 140, 140, 100, 40, 400]
    for c_idx, w in enumerate(col_widths):
        requests.append({
            "updateDimensionProperties": {
                "range": {"sheetId": wks.id, "dimension": "COLUMNS", "startIndex": c_idx, "endIndex": c_idx + 1},
                "properties": {"pixelSize": w}, "fields": "pixelSize"
            }
        })

    btv_colors = [
        {"red": 0.85, "green": 0.93, "blue": 0.98},
        {"red": 0.88, "green": 0.95, "blue": 0.88},
        {"red": 1.0, "green": 0.95, "blue": 0.8},
        {"red": 0.95, "green": 0.88, "blue": 0.95}
    ]
    btv_indices = [2, 5, 6, 7] 
    
    for i, col_idx in enumerate(btv_indices):
        requests.append({
            "repeatCell": {
                "range": {"sheetId": wks.id, "startRowIndex": 1, "endRowIndex": 3, "startColumnIndex": col_idx, "endColumnIndex": col_idx + 1},
                "cell": {"userEnteredFormat": {"backgroundColor": btv_colors[i]}},
                "fields": "userEnteredFormat.backgroundColor"
            }
        })
        
        btv_name = roster_vals[col_idx]
        if btv_name and btv_name != "--":
            requests.append({
                "addConditionalFormatRule": {
                    "rule": {
                        "ranges": [{"sheetId": wks.id, "startRowIndex": 5, "endRowIndex": 1000, "startColumnIndex": 1, "endColumnIndex": 2}],
                        "booleanRule": {
                            "condition": {
                                "type": "CUSTOM_FORMULA",
                                "values": [{"userEnteredValue": f'=SEARCH("{btv_name}", $H6)'}]
                            },
                            "format": {"backgroundColor": btv_colors[i]}
                        }
                    },
                    "index": 0
                }
            })

    chip_colors = {
        "Facebook": (0.09, 0.47, 0.95, 1, 1, 1),
        "Youtube": (1.0, 0.0, 0.0, 1, 1, 1),
        "YouTube": (1.0, 0.0, 0.0, 1, 1, 1),
        "TikTok": (0.88, 0.88, 0.88, 0, 0, 0),
        "Threads": (0.0, 0.0, 0.0, 1, 1, 1),
        "LinkedIn": (0.04, 0.4, 0.76, 1, 1, 1),
        "Instagram": (0.88, 0.19, 0.58, 1, 1, 1),
        "Web": (1.0, 0.82, 0.2, 0, 0, 0),
        "App": (0.96, 0.5, 0.1, 1, 1, 1),
        "Gửi duyệt TCSX": (0.16, 0.43, 0.75, 1, 1, 1),
        "Gửi duyệt LĐP": (0.42, 0.22, 0.6, 1, 1, 1),
        "Scheduled": (0.98, 0.68, 0.0, 0, 0, 0),
        "Đã đăng": (0.06, 0.62, 0.35, 1, 1, 1),
        "Posted": (0.06, 0.62, 0.35, 1, 1, 1),
        "Đã duyệt/Chờ đăng": (0.2, 0.7, 0.4, 1, 1, 1),
        "Chờ xử lý": (0.9, 0.9, 0.9, 0, 0, 0),
        "Đang biên tập": (0.9, 0.9, 0.9, 0, 0, 0),
        "Cảnh báo rủi ro": (0.9, 0.16, 0.16, 1, 1, 1),
        "Yêu cầu sửa (TCSX)": (0.9, 0.4, 0.4, 1, 1, 1),
        "Yêu cầu sửa (LĐP)": (0.9, 0.4, 0.4, 1, 1, 1),
        "Hủy": (0.4, 0.4, 0.4, 1, 1, 1),
    }

    for val, (br, bg, bb, tr, tg, tb) in chip_colors.items():
        requests.append({
            "addConditionalFormatRule": {
                "rule": {
                    "ranges": [
                        {"sheetId": wks.id, "startRowIndex": 5, "endRowIndex": 1000, "startColumnIndex": 3, "endColumnIndex": 5}
                    ],
                    "booleanRule": {
                        "condition": {
                            "type": "TEXT_EQ",
                            "values": [{"userEnteredValue": val}]
                        },
                        "format": {
                            "backgroundColor": {"red": br, "green": bg, "blue": bb},
                            "textFormat": {"foregroundColor": {"red": tr, "green": tg, "blue": tb}, "bold": True}
                        }
                    }
                },
                "index": 0
            }
        })
        
    try:
        wks.spreadsheet.batch_update({"requests": requests})
    except Exception: pass
    
    try:
        validation_dinh_dang = DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_DINH_DANG), showCustomUi=True)
        validation_nen_tang = DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_NEN_TANG), showCustomUi=True)
        validation_status = DataValidationRule(condition=BooleanCondition('ONE_OF_LIST', OPTS_STATUS_TRUCSO), showCustomUi=True)
        
        set_data_validation_for_cell_range(wks, 'C6:C35', validation_dinh_dang)
        set_data_validation_for_cell_range(wks, 'D6:D35', validation_nen_tang)
        set_data_validation_for_cell_range(wks, 'E6:E35', validation_status)
    except Exception: pass
# ================= HÀM KIỂM TRA KHẨN CẤP (< 1 TIẾNG) & POPUP XỬ LÝ BÀI =================
def check_post_urgency(raw_tg_str, smart_status, status_list, fallback_date):
    """Kiểm tra bài còn dưới 1 tiếng nữa đến giờ đăng (hoặc quá giờ) nhưng chưa duyệt/chưa đăng."""
    done_keywords = ["đã duyệt", "đã đăng", "posted", "scheduled", "hủy"]
    if any(k in str(smart_status).lower() for k in done_keywords):
        return False, ""
    if status_list and all(any(k in str(s).lower() for k in done_keywords) for s in status_list if str(s).strip()):
        return False, ""

    t_obj = _parse_post_time(raw_tg_str)
    if t_obj is None:
        return False, ""
    d_obj = _parse_post_date(raw_tg_str, fallback_date)
    try:
        post_dt = VN_TZ.localize(datetime.combine(d_obj, t_obj))
        now_vn = get_vn_time()
        diff_mins = int((post_dt - now_vn).total_seconds() // 60)
        if 0 <= diff_mins <= 60:
            return True, f"🔥 Sắp đến giờ đăng (còn {diff_mins} phút)!"
        elif -240 <= diff_mins < 0 and d_obj == now_vn.date():
            return True, f"🚨 Đã trễ giờ đăng {abs(diff_mins)} phút!"
    except Exception:
        pass
    return False, ""

def inject_ai_debounce_10s():
    """Tự động kích hoạt cập nhật nội dung để AI quét ngầm sau 10 giây BTV ngừng gõ/paste."""
    components.html(
        """
        <script>
        (function() {
            const parentDoc = window.parent.document;
            if (window.parent._vntdAiDebounceBound) return;
            window.parent._vntdAiDebounceBound = true;
            let typingTimer = null;
            parentDoc.addEventListener('input', function(e) {
                const el = e.target;
                if (el && el.tagName === 'TEXTAREA') {
                    clearTimeout(typingTimer);
                    typingTimer = setTimeout(function() {
                        // Tự động commit giá trị sau 10s ngừng gõ mà không làm mất vị trí con trỏ
                        const start = el.selectionStart;
                        const end = el.selectionEnd;
                        el.blur();
                        setTimeout(function() {
                            try {
                                el.focus();
                                el.setSelectionRange(start, end);
                            } catch(err) {}
                        }, 50);
                    }, 10000);
                }
            }, true);
        })();
        </script>
        """,
        height=0,
    )

@st.dialog("🛠️ XỬ LÝ & PHÊ DUYỆT BÀI VIẾT", width="large")
def open_post_popup(sel_product, tab_name_current, target_date, list_nv, curr_name, is_shift_tcsx, is_shift_ldp):
    inject_ai_debounce_10s()
    date_str_display = target_date.strftime("%d/%m/%Y")
    date_key = date_str_display.replace("/", "")

    _, df_content_now, _, _ = fetch_vo_truc_so(tab_name_current)
    if df_content_now.empty:
        st.warning("Không tải được dữ liệu bài viết.")
        return

    split_idx = len(df_content_now)
    for i, row in df_content_now.iterrows():
        b_val = str(row.get('NỘI DUNG', '')).strip().upper()
        c_val = str(row.get('ĐỊNH DẠNG', '')).strip().upper()
        d_val = str(row.get('NỀN TẢNG', '')).strip().upper()
        if "PHÂN CÔNG TRẢ LỜI BÌNH LUẬN" in b_val or ('LINK' in c_val and 'PHỤ TRÁCH' in d_val):
            split_idx = i
            break

    df_main = df_content_now.iloc[:split_idx].copy()
    df_main = df_main[df_main.apply(lambda r: any(str(r.get(c, '')).strip() not in ('', 'nan', '<NA>', 'None') for c in ('STT', 'NỘI DUNG', 'NỀN TẢNG')), axis=1)]
    df_main['NỘI DUNG_GROUP'] = df_main['NỘI DUNG'].replace('', pd.NA).ffill()
    df_main = df_main.dropna(subset=['NỘI DUNG_GROUP'])
    df_main['NHÂN SỰ'] = df_main['NHÂN SỰ'].replace('', pd.NA).ffill().fillna("Chưa phân công")
    df_main['NGUỒN'] = df_main['NGUỒN'].replace('', pd.NA).ffill().fillna("")

    valid_products = [p for p in df_main['NỘI DUNG_GROUP'].unique() if str(p).strip() != ""]
    if sel_product not in valid_products:
        st.info("Bài viết đã được cập nhật hoặc xóa. Vui lòng đóng hộp thoại.")
        return

    p_idx = valid_products.index(sel_product)
    group_df = df_main[df_main['NỘI DUNG_GROUP'] == sel_product]
    first_row_idx = group_df.index[0]
    first_row_data = group_df.iloc[0]
    src_start = min(group_df.index) + 5
    src_end = max(group_df.index) + 6

    link_duyet_vals = [str(x) for x in group_df['LINK DUYỆT'].tolist() if str(x).strip() and str(x).lower() not in ['nan', '<na>', 'none']]
    raw_link_duyet = "\n\n".join(link_duyet_vals)
    current_text, current_link = split_text_link(raw_link_duyet)
    current_status_val = get_smart_status(group_df)

    # Thanh công cụ di chuyển thứ tự & trạng thái nhanh
    c_top1, c_top2, c_top3, c_top4 = st.columns([1.1, 1.1, 1.1, 2.2])
    if c_top1.button("⏫ Lên Đầu", disabled=(p_idx == 0), use_container_width=True, key=f"dlg_top_{first_row_idx}"):
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        move_group_in_sheet(sh_trucso.worksheet(tab_name_current), src_start, src_end, 5)
        clear_cache_and_rerun()
    if c_top2.button("🔼 Lên 1 bậc", disabled=(p_idx == 0), use_container_width=True, key=f"dlg_up_{first_row_idx}"):
        prev_prod = valid_products[p_idx - 1]
        dest_index = min(df_main[df_main['NỘI DUNG_GROUP'] == prev_prod].index) + 5
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        move_group_in_sheet(sh_trucso.worksheet(tab_name_current), src_start, src_end, dest_index)
        clear_cache_and_rerun()
    if c_top3.button("🔽 Xuống 1 bậc", disabled=(p_idx == len(valid_products) - 1), use_container_width=True, key=f"dlg_dn_{first_row_idx}"):
        next_prod = valid_products[p_idx + 1]
        dest_index = max(df_main[df_main['NỘI DUNG_GROUP'] == next_prod].index) + 6
        sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
        move_group_in_sheet(sh_trucso.worksheet(tab_name_current), src_start, src_end, dest_index)
        clear_cache_and_rerun()
    c_top4.markdown(f"<div style='text-align:right; padding-top:6px;'><b>Tiến độ:</b> {current_status_val}</div>", unsafe_allow_html=True)

    st.markdown("---")
    col_left, col_right = st.columns([1.25, 1])

    with col_left:
        st.markdown("**:blue[1. NỘI DUNG & LINK DUYỆT SẢN PHẨM]**")
        e_nd = st.text_area("Tên bài / Tiêu đề", value=first_row_data['NỘI DUNG_GROUP'], height=68, key=f"dlg_nd_{first_row_idx}")
        c_ns, c_nguon = st.columns(2)
        e_ns = c_ns.text_input("BTV Thực hiện", value=first_row_data['NHÂN SỰ'], key=f"dlg_ns_{first_row_idx}")
        e_ng = c_nguon.text_input("Nguồn", value=first_row_data.get('NGUỒN', ''), key=f"dlg_ng_{first_row_idx}")

        # Ô nhập Link Drive kèm nút mở tab mới ngay bên cạnh
        c_ld_in, c_ld_btn = st.columns([3.2, 1.2])
        e_ld = c_ld_in.text_input("Link Sản phẩm duyệt (Google Drive / YouTube)", value=current_link, key=f"dlg_ld_{first_row_idx}")
        with c_ld_btn:
            st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
            clean_ld = str(e_ld).strip()
            if clean_ld:
                full_ld = clean_ld if clean_ld.startswith("http") else f"https://{clean_ld}"
                st.link_button("↗️ Mở Link", full_ld, type="primary", use_container_width=True)
            else:
                st.button("↗️ Mở Link", disabled=True, use_container_width=True, key=f"dlg_nold_{first_row_idx}")

        e_texttin = st.text_area(
            "Nội dung Text bài đăng (Tự động AI check sau 10s ngừng gõ)",
            value=current_text,
            height=145,
            key=f"dlg_txt_{first_row_idx}"
        )

        # Tự động đưa nội dung vừa sửa vào hàng đợi AI ngầm ngay lập tức
        if e_texttin and len(e_texttin.strip()) >= 10:
            queue_bg_scan(e_texttin.strip(), current_status_val)

        # Khối kết quả AI (Lấy trực tiếp từ AI_ENGINE["cache"] để TCSX/LĐP thấy liền trong 0s)
        st.markdown("🤖 **KẾT QUẢ AI RÀ SOÁT NỘI DUNG**")
        with st.container(border=True):
            active_txt = e_texttin.strip() if e_texttin else ""
            if len(active_txt) < 10:
                st.caption("✍️ Chưa có đủ nội dung văn bản (Text bài đăng) để AI rà soát.")
            else:
                text_hash = hashlib.md5(active_txt.encode('utf-8')).hexdigest()
                cached_ans = AI_ENGINE["cache"].get(text_hash) or st.session_state.get(f"ai_res_{text_hash}")

                c_ai_status, c_ai_btn = st.columns([3, 1.2])
                force_rescan = c_ai_btn.button("⚡ Quét lại", use_container_width=True, key=f"dlg_rescan_{first_row_idx}")

                if force_rescan:
                    with st.spinner("🤖 AI đang rà soát..."):
                        cached_ans = _call_api(
                            active_txt,
                            get_ai_api_key(),
                            str(st.secrets.get("groq_model", os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))).strip(),
                            get_vn_time().strftime("%d/%m/%Y")
                        )
                        AI_ENGINE["cache"][text_hash] = cached_ans
                        st.session_state[f"ai_res_{text_hash}"] = cached_ans

                if cached_ans:
                    if "⚠️" in cached_ans or "⚪" in cached_ans:
                        c_ai_status.warning(cached_ans)
                    elif any(k in cached_ans.lower() for k in ["nội dung an toàn", "đủ điều kiện", "ít rủi ro"]):
                        c_ai_status.success("✅ " + cached_ans)
                    else:
                        c_ai_status.error("🚨 Phát hiện điểm cần lưu ý / chỉnh sửa:")
                        st.markdown(cached_ans)
                else:
                    c_ai_status.info("⏳ AI đang tự động kiểm tra ngầm (hoặc bấm 'Quét lại' để xem ngay).")

        st.markdown("**:green[2. NHẬN XÉT, CHỈ ĐẠO & THẨM ĐỊNH]**")
        all_old_tcsx = "\n".join(group_df['TCSX'].replace('', pd.NA).dropna().astype(str).tolist())
        all_old_ldp = "\n".join(group_df['LĐP'].replace('', pd.NA).dropna().astype(str).tolist())
        all_old_td = "\n".join(group_df['THẨM ĐỊNH'].replace('', pd.NA).dropna().astype(str).tolist()) if 'THẨM ĐỊNH' in group_df.columns else ""

        c_tcsx, c_ldp, c_td = st.columns(3)
        with c_tcsx:
            st.caption("TỔ CHỨC SẢN XUẤT:")
            if all_old_tcsx: st.info(all_old_tcsx)
            else: st.caption("*Chưa có nhận xét*")
            e_tcsx_new = st.text_input("TCSX góp ý:", key=f"dlg_in_tcsx_{first_row_idx}_{date_key}") if is_shift_tcsx else ""
            e_tcsx_ok = st.checkbox("✅ TCSX CHỐT", key=f"dlg_chk_tcsx_{first_row_idx}_{date_key}") if is_shift_tcsx else False
        with c_ldp:
            st.caption("LÃNH ĐẠO PHÒNG:")
            if all_old_ldp: st.success(all_old_ldp)
            else: st.caption("*Chưa có nhận xét*")
            e_ldp_new = st.text_input("LĐP chỉ đạo:", key=f"dlg_in_ldp_{first_row_idx}_{date_key}") if is_shift_ldp else ""
            e_ldp_ok = st.checkbox("🚀 LĐP CHỐT", key=f"dlg_chk_ldp_{first_row_idx}_{date_key}") if is_shift_ldp else False
        with c_td:
            st.caption("THẨM ĐỊNH:")
            if all_old_td: st.warning(all_old_td)
            else: st.caption("*Chưa có thẩm định*")
            e_td_new = st.text_input("Ý kiến Thẩm định:", key=f"dlg_in_td_{first_row_idx}_{date_key}")
            e_td_ok = st.checkbox("🛡️ THẨM ĐỊNH OK", key=f"dlg_chk_td_{first_row_idx}_{date_key}")

    with col_right:
        st.markdown("**:orange[3. TRẠNG THÁI, GIỜ ĐĂNG & LINK TỪNG NỀN TẢNG]**")
        platform_updates = {}
        fallback_group_time = _parse_post_time(first_row_data.get('THỜI GIAN ĐĂNG BÀI', ''))
        fallback_group_date = _parse_post_date(first_row_data.get('THỜI GIAN ĐĂNG BÀI', ''), target_date)
        fallback_group_lsp = str(first_row_data.get('LINK SẢN PHẨM', '')).strip()

        for i, r in group_df.iterrows():
            nentang = r['NỀN TẢNG']
            with st.container(border=True):
                st.markdown(f"**🔹 {nentang}** *(Hiện tại: `{r['STATUS']}`)*")
                try: idx_st = OPTS_STATUS_TRUCSO.index(r['STATUS'])
                except ValueError: idx_st = 0
                st_val = st.selectbox("Trạng thái", OPTS_STATUS_TRUCSO, index=idx_st, key=f"dlg_st_{i}_{date_key}")

                c_t, c_d = st.columns(2)
                val_time = _parse_post_time(r.get('THỜI GIAN ĐĂNG BÀI', '')) or fallback_group_time
                time_val = c_t.time_input("Giờ đăng", value=val_time, step=timedelta(minutes=15), key=f"dlg_ti_{i}_{date_key}")
                curr_d_val = _parse_post_date(r.get('THỜI GIAN ĐĂNG BÀI', ''), fallback_group_date)
                date_val = c_d.date_input("Ngày đăng", value=curr_d_val, format="DD/MM/YYYY", key=f"dlg_da_{i}_{date_key}")

                c_sp_in, c_sp_btn = st.columns([3.1, 1.2])
                lsp_val = c_sp_in.text_input("Link Sản phẩm đã đăng", value=r.get('LINK SẢN PHẨM', '') or fallback_group_lsp, key=f"dlg_lsp_{i}_{date_key}")
                with c_sp_btn:
                    st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
                    clean_sp = str(lsp_val).strip().split("\n")[0].strip()
                    if clean_sp:
                        full_sp = clean_sp if clean_sp.startswith("http") else f"https://{clean_sp}"
                        st.link_button("↗️ Mở SP", full_sp, use_container_width=True)
                    else:
                        st.button("↗️ Mở SP", disabled=True, use_container_width=True, key=f"dlg_nosp_{i}_{date_key}")

                platform_updates[i] = {
                    'STATUS': st_val, 'TIME': time_val, 'DATE': date_val, 'LINK_SP': lsp_val
                }

        with st.expander("🗑️ Xóa bài viết / Xóa nền tảng", expanded=False):
            if st.button("🗑️ XÓA TOÀN BỘ BÀI VIẾT NÀY", type="primary", use_container_width=True, key=f"dlg_del_all_{first_row_idx}"):
                sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                wks_today = sh_trucso.worksheet(tab_name_current)
                start_row = int(min(group_df.index)) + 5
                end_row = int(max(group_df.index)) + 6
                wks_today.spreadsheet.batch_update({"requests": [{"deleteDimension": {"range": {"sheetId": wks_today.id, "dimension": "ROWS", "startIndex": start_row, "endIndex": end_row}}}]})
                clear_cache_and_rerun()

            for i, r in group_df.iterrows():
                nentang = r['NỀN TẢNG']
                if st.button(f"❌ Xóa nền tảng: {nentang}", key=f"dlg_del_plat_{i}", use_container_width=True):
                    sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                    wks_today = sh_trucso.worksheet(tab_name_current)
                    if len(group_df) > 1 and i == min(group_df.index):
                        sheet_r_next = int(i + 1) + 6
                        cells_to_rescue = [
                            gspread.Cell(sheet_r_next, 2, str(first_row_data.get('NỘI DUNG_GROUP', ''))),
                            gspread.Cell(sheet_r_next, 6, str(first_row_data.get('CHECK', ''))),
                            gspread.Cell(sheet_r_next, 7, str(first_row_data.get('NGUỒN', ''))),
                            gspread.Cell(sheet_r_next, 8, str(first_row_data.get('NHÂN SỰ', ''))),
                            gspread.Cell(sheet_r_next, 9, str(first_row_data.get('TCSX', ''))),
                            gspread.Cell(sheet_r_next, 10, str(first_row_data.get('LĐP', ''))),
                            gspread.Cell(sheet_r_next, 11, str(first_row_data.get('THẨM ĐỊNH', ''))),
                            gspread.Cell(sheet_r_next, 12, str(first_row_data.get('THỜI GIAN ĐĂNG BÀI', ''))),
                            gspread.Cell(sheet_r_next, 13, str(first_row_data.get('LINK SẢN PHẨM', ''))),
                            gspread.Cell(sheet_r_next, 14, str(first_row_data.get('LINK DUYỆT', ''))),
                        ]
                        wks_today.update_cells(cells_to_rescue)
                    row_0_based = int(i) + 5
                    wks_today.spreadsheet.batch_update({"requests": [{"deleteDimension": {"range": {"sheetId": wks_today.id, "dimension": "ROWS", "startIndex": row_0_based, "endIndex": row_0_based + 1}}}]})
                    clear_cache_and_rerun()

    st.markdown("---")
    if st.button("💾 LƯU PHÊ DUYỆT & CẬP NHẬT TRÊN SHEET", type="primary", use_container_width=True, key=f"dlg_save_{first_row_idx}"):
        merged_link_duyet_update = merge_text_link(e_texttin, e_ld)
        if e_texttin and len(e_texttin.strip()) >= 10:
            queue_bg_scan(e_texttin.strip(), "")
        final_tcsx = build_appended_comment(all_old_tcsx, e_tcsx_new, e_tcsx_ok) if is_shift_tcsx else all_old_tcsx
        final_ldp = build_appended_comment(all_old_ldp, e_ldp_new, e_ldp_ok) if is_shift_ldp else all_old_ldp
        final_td = build_appended_comment(all_old_td, e_td_new, e_td_ok)

        orig_lsp_vals = [str(r.get('LINK SẢN PHẨM', '') or fallback_group_lsp).strip() for _, r in group_df.iterrows()]
        new_lsp_vals = [str(platform_updates[idx].get('LINK_SP', '')).strip() for idx in group_df.index]
        orig_snapshot = {
            "nd": str(first_row_data['NỘI DUNG_GROUP']),
            "ng": str(first_row_data.get('NGUỒN', '')),
            "ns": str(first_row_data['NHÂN SỰ']),
            "tcsx": all_old_tcsx,
            "ldp": all_old_ldp,
            "td": all_old_td,
            "tg": format_thoi_gian_dang(first_row_data.get('THỜI GIAN ĐĂNG BÀI', ''), None, target_date),
            "lsp": "\n".join(list(dict.fromkeys([x for x in orig_lsp_vals if x]))),
            "lsp_changed": (orig_lsp_vals != new_lsp_vals),
            "link_duyet_changed": (
                str(e_texttin).strip() != str(current_text).strip()
                or str(e_ld).strip() != str(current_link).strip()
            ),
            "status_map": {idx: str(r.get('STATUS', '')) for idx, r in group_df.iterrows()},
        }

        AI_ENGINE["executor"].submit(
            bg_update_post, tab_name_current, first_row_idx, e_nd, e_ng, e_ns,
            final_tcsx, final_ldp, final_td, merged_link_duyet_update, platform_updates,
            orig_snapshot
        )
        st.success("✅ Đã lưu! Hệ thống đang đồng bộ ngầm lên Google Sheet.")
        time.sleep(0.4)
        clear_cache_and_rerun()
        
# ================= 2. AUTH BẢO MẬT (COOKIE + PHIÊN 30 PHÚT, KHÔNG LỘ LINK URL) =================
SESSION_TTL_SECONDS = 1800  # 30 phút (1800 giây)
if "sessions" not in AI_ENGINE:
    AI_ENGINE["sessions"] = {}

def _get_client_fingerprint():
    try:
        ua = str(st.context.headers.get("User-Agent", ""))
        return hashlib.sha256(ua.encode("utf-8")).hexdigest()[:24]
    except Exception:
        return "default_ua"

def _sync_browser_cookie(sid_val: str, max_age: int):
    components.html(
        f"""
        <script>
        (function() {{
            var cookieStr = "vntd_sid={sid_val}; path=/; max-age={max_age}; SameSite=Lax";
            try {{ document.cookie = cookieStr; }} catch(e) {{}}
            try {{ window.parent.document.cookie = cookieStr; }} catch(e) {{}}
        }})();
        </script>
        """,
        height=0,
    )

# Xóa ngay lập tức nếu trên URL còn dính tham số u hoặc t cũ (Chống lộ link)
try:
    if "u" in st.query_params or "t" in st.query_params:
        st.query_params.clear()
except Exception:
    pass

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False
    st.session_state['user_info'] = {}
    st.session_state['username'] = ''
    st.session_state['sid'] = ''

# Khôi phục phiên từ Cookie trình duyệt khi bấm F5 (nếu còn hạn trong 30 phút)
if not st.session_state['authenticated']:
    try:
        cookie_sid = str(st.context.cookies.get("vntd_sid", "")).strip()
        if cookie_sid and cookie_sid in AI_ENGINE["sessions"]:
            sess = AI_ENGINE["sessions"][cookie_sid]
            now_ts = time.time()
            if sess.get("expires_at", 0) > now_ts and sess.get("ua_hash") == _get_client_fingerprint():
                sess["expires_at"] = now_ts + SESSION_TTL_SECONDS
                st.session_state['authenticated'] = True
                st.session_state['user_info'] = sess['user_info']
                st.session_state['username'] = sess['username']
                st.session_state['sid'] = cookie_sid
            else:
                AI_ENGINE["sessions"].pop(cookie_sid, None)
    except Exception:
        pass

if not st.session_state['authenticated']:
    if st.session_state.pop('_clear_cookie', False):
        _sync_browser_cookie("", 0)
    st.markdown("## 🔐 ĐĂNG NHẬP")
    with st.form("login"):
        user = st.text_input("Tên đăng nhập")
        pwd = st.text_input("Mật khẩu", type="password")
        if st.form_submit_button("ĐĂNG NHẬP"):
            df_users = load_tai_khoan()
            if df_users.empty:
                try: _fetch_tai_khoan_cached.clear()
                except Exception: pass
                df_users = load_tai_khoan()
            if not df_users.empty:
                matches = df_users[df_users['TenDangNhap'].astype(str).str.strip().eq(str(user).strip())]
                authenticated_row = None
                migrate_hash = False
                if not matches.empty:
                    candidate = matches.iloc[0]
                    ok, migrate_hash = check_password_and_upgrade(pwd, candidate.get('MatKhau', ''))
                    if ok:
                        authenticated_row = candidate
                if authenticated_row is not None:
                    if migrate_hash and authenticated_row.get('_sheet_row'):
                        try:
                            sh_main = ket_noi_sheet(SHEET_MAIN)
                            sh_main.worksheet('TaiKhoan').update_cell(int(authenticated_row['_sheet_row']), 2, _scrypt_hash(pwd))
                            load_tai_khoan.clear()
                        except Exception:
                            logger.exception('Không nâng cấp được mật khẩu legacy')
                    clean_u = str(user).strip()
                    safe_user = authenticated_row.to_dict()
                    safe_user.pop('MatKhau', None)
                    safe_user.pop('_sheet_row', None)

                    # Tạo mã phiên ngẫu nhiên có hạn 30 phút (không đưa lên URL)
                    new_sid = secrets.token_urlsafe(32)
                    AI_ENGINE["sessions"][new_sid] = {
                        "username": clean_u,
                        "user_info": safe_user,
                        "expires_at": time.time() + SESSION_TTL_SECONDS,
                        "ua_hash": _get_client_fingerprint()
                    }
                    st.session_state['authenticated'] = True
                    st.session_state['user_info'] = safe_user
                    st.session_state['username'] = clean_u
                    st.session_state['sid'] = new_sid
                    ghi_nhat_ky(authenticated_row['HoTen'], "Đăng nhập", "Success")
                    st.rerun()
                else:
                    st.error("Sai thông tin đăng nhập!")
            else:
                st.error(f"Lỗi kết nối CSDL Tài khoản ({LAST_GSHEET_ERROR}). Vui lòng đợi 5 giây rồi bấm Đăng nhập lại.")
else:
    # Gia hạn phiên 30 phút mỗi khi người dùng đang thao tác
    curr_sid = st.session_state.get('sid', '')
    if curr_sid and curr_sid in AI_ENGINE["sessions"]:
        AI_ENGINE["sessions"][curr_sid]["expires_at"] = time.time() + SESSION_TTL_SECONDS

    df_users = load_tai_khoan()
    list_nv = df_users['HoTen'].tolist() if not df_users.empty else []
    u_info = st.session_state['user_info']; curr_name = u_info.get('HoTen', ''); curr_username = str(st.session_state.get('username', '')); role = u_info.get('VaiTro', 'NhanVien')
    
    if role == 'LanhDao':
        df_duan, df_cv, df_cn, df_log = load_du_lieu_app()
    else:
        df_duan, df_cv, df_cn, df_log = pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    list_duan = df_duan['TenDuAn'].tolist() if not df_duan.empty else []
    
    with st.sidebar:
        st.success(f"XIN CHÀO: **{curr_name.upper()}**\n\nCHÚC BẠN MỘT NGÀY LÀM VIỆC VUI VẺ! ❤️")
        weather_info, advice_msg = get_weather_and_advice()
        st.markdown(f"---\n**🌤️ HÀ NỘI:** {weather_info}\n\n💡 **LỜI KHUYÊN:** {advice_msg}\n---")
        
        with st.expander("🔐 ĐỔI MẬT KHẨU"):
            with st.form("change_pass_form"):
                old_p = st.text_input("MẬT KHẨU CŨ", type="password"); new_p = st.text_input("MẬT KHẨU MỚI", type="password"); cfm_p = st.text_input("NHẬP LẠI", type="password")
                if st.form_submit_button("LƯU"):
                    account_df = load_tai_khoan()
                    account_matches = account_df[account_df['TenDangNhap'].astype(str).str.strip().eq(curr_username)] if not account_df.empty else pd.DataFrame()
                    stored_hash = account_matches.iloc[0].get('MatKhau', '') if not account_matches.empty else ''
                    if not verify_password(old_p, stored_hash):
                        st.error("Sai mật khẩu cũ!")
                    elif new_p != cfm_p:
                        st.error("Mật khẩu không khớp!")
                    elif len(new_p) < 8:
                        st.error("Mật khẩu mới phải có ít nhất 8 ký tự!")
                    else:
                        try:
                            sh_main = ket_noi_sheet(SHEET_MAIN)
                            row_no = int(account_matches.iloc[0]['_sheet_row']) if not account_matches.empty else None
                            if row_no:
                                sh_main.worksheet("TaiKhoan").update_cell(row_no, 2, _scrypt_hash(new_p))
                                load_tai_khoan.clear()
                                st.success("Đổi mật khẩu thành công!")
                                clear_cache_and_rerun()
                            else:
                                st.error("Không tìm thấy tài khoản để cập nhật.")
                        except Exception as exc:
                            logger.exception("Đổi mật khẩu thất bại")
                            st.error(f"Không thể đổi mật khẩu: {exc}")
                            
        if st.button("ĐĂNG XUẤT"): 
            if curr_sid:
                AI_ENGINE["sessions"].pop(curr_sid, None)
            st.session_state['authenticated'] = False
            st.session_state['user_info'] = {}
            st.session_state['username'] = ''
            st.session_state['sid'] = ''
            st.session_state['_clear_cookie'] = True
            try: st.query_params.clear()
            except Exception: pass
            st.rerun()

        if curr_sid:
            _sync_browser_cookie(curr_sid, SESSION_TTL_SECONDS)

    st.title("🏢 PHÒNG NỘI DUNG SỐ & TRUYỀN THÔNG")
    
    list_tabs = ["📝 VỎ TRỰC SỐ", "🗓️ LỊCH BÀI ĐĂNG", "📺 TẠO LPS", "📺 TODAY IN 2"]
    if role == 'LanhDao': 
        list_tabs.extend(["✅ CHECKLIST", "📋 CÔNG VIỆC", "🗂️ DỰ ÁN", "📅 LỊCH", "📧 EMAIL", "📊 DASHBOARD", "📜 NHẬT KÝ"])
        
    tabs = st.tabs(list_tabs)
    tab_dict = {name: tab for name, tab in zip(list_tabs, tabs)}

    # ================= TAB 0: VỎ TRỰC SỐ =================
    if "📝 VỎ TRỰC SỐ" in tab_dict:
        with tab_dict["📝 VỎ TRỰC SỐ"]:
            
            # --- KHỐI HƯỚNG DẪN SỬ DỤNG (TUTORIAL WIZARD) ---
            if 'show_tutorial' not in st.session_state:
                st.session_state['show_tutorial'] = False
            if 'tut_step' not in st.session_state:
                st.session_state['tut_step'] = 1

            def next_step(): st.session_state['tut_step'] += 1
            def prev_step(): st.session_state['tut_step'] -= 1
            def close_tut(): st.session_state['show_tutorial'] = False
            def open_tut(): 
                st.session_state['show_tutorial'] = True
                st.session_state['tut_step'] = 1
            
            c_nav1, c_nav2 = st.columns([1, 4])
            with c_nav1: target_date = st.date_input("📅 CHỌN NGÀY LÀM VIỆC:", value=get_vn_time().date(), format="DD/MM/YYYY")
            
            tab_name_current = target_date.strftime("%d/%m/%Y") 
            date_str_display = target_date.strftime("%d/%m/%Y")
            
            with c_nav2: 
                c_title, c_reload, c_btn = st.columns([2.6, 0.7, 0.9])
                c_title.header(f"📝 VỎ TRỰC SỐ NGÀY: {date_str_display}")
                if c_reload.button("🔄 Làm mới", use_container_width=True):
                    clear_trucso_cache()
                    st.rerun()
                c_btn.button("💡 Hướng dẫn sử dụng", on_click=open_tut, type="primary", use_container_width=True)

            if st.session_state['show_tutorial']:
                st.markdown("---")
                with st.container(border=True):
                    step = st.session_state['tut_step']
                    
                    if step == 1:
                        st.subheader("🎓 BƯỚC 1: KHỞI TẠO VỎ TRỰC SỐ")
                        st.info("**Tại sao phải tạo Vỏ?** Để tránh phải copy/paste thủ công trên Google Sheet mỗi ngày. Thay vì dùng Excel, Web sẽ tự động hóa mọi thứ cho bạn.")
                        st.markdown("""
                        - **Cách làm:** Mỗi sáng, bạn chỉ cần mở web, chọn ngày ở góc trái.
                        - Hệ thống sẽ **tự động đọc Lịch LĐP và Lịch TCSX** để điền sẵn tên các nhân sự trực trong ngày.
                        - Bạn chỉ việc bấm nút **🚀 TẠO VỎ TRỰC SỐ MỚI**. Form trực số chuẩn định dạng sẽ xuất hiện ngay lập tức.
                        """)
                    elif step == 2:
                        st.subheader("🎓 BƯỚC 2: THÊM BÀI ĐĂNG MỚI & ĐẶT GIỜ ĐĂNG")
                        st.info("**Quên chuyện lùi dòng, lệch ô đi!** Hệ thống sẽ tự động thêm, Gộp ô (Merge Cells) và đẩy thẳng vào Bảng Kế Hoạch Meta Planner.")
                        st.markdown("""
                        - Kéo xuống phần **➕ THÊM BÀI MỚI VÀO VỎ TRỰC SỐ**.
                        - Nhập *Tên bài, Định dạng, Nền tảng, Giờ đăng dự kiến, Ngày đăng dự kiến* và dán **Link Drive / Nội dung Text**.
                        - Bấm Thêm. Ngay lập tức bài viết được đưa vào cả Vỏ Trực Số lẫn Timeline 30 phút để kiểm soát trùng giờ!
                        """)
                    elif step == 3:
                        st.subheader("🎓 BƯỚC 3: CẬP NHẬT TRẠNG THÁI & AI RÀ SOÁT LỖI")
                        st.info("Khu vực xịn sò nhất của Web: Chỉnh sửa trạng thái, giờ lên bài và nhờ AI soát lỗi.")
                        st.markdown("""
                        - Tại mục **🛠️ KHU VỰC XỬ LÝ & DUYỆT BÀI**, chọn bài viết bạn muốn chỉnh sửa từ thanh Dropdown (Các bài đang lỗi sẽ bị đẩy lên đầu tiên).
                        - **Trạng thái từng nền tảng:** Bạn có thể set giờ lên bài cho từng nền tảng Facebook, Youtube độc lập.
                        - **Cảnh báo AI:** Ngay bên dưới, AI sẽ tự động đọc Text của bạn, báo ngay nếu sai danh xưng Lãnh đạo hoặc viết sai chính tả. Trợ thủ đắc lực cho mọi BTV!
                        """)
                    elif step == 4:
                        st.subheader("🎓 BƯỚC 4: QUẢN LÝ NHIỆM VỤ SEEDING")
                        st.info("Nhẹ nhàng và nhanh chóng quản lý các yêu cầu tương tác, seeding.")
                        st.markdown("""
                        - Cuối trang là khu vực **🌱 QUẢN LÝ SEEDING**.
                        - Mọi người có thể vào để cập nhật *Kết quả seeding* ngay trên ô bảng như thao tác với Excel.
                        - Nhớ bấm nút **💾 LƯU CẬP NHẬT** để lưu lại lên máy chủ nhé. Chúc bạn một ngày làm việc tuyệt vời!
                        """)
                    
                    st.write("")
                    col_btn_p, col_btn_n, col_btn_c = st.columns([1, 1, 8])
                    if step > 1: col_btn_p.button("⬅️ Quay lại", on_click=prev_step)
                    if step < 4: col_btn_n.button("Tiếp theo ➡️", on_click=next_step)
                    else: col_btn_n.button("🚀 Bắt đầu ngay", type="primary", on_click=close_tut)
                    col_btn_c.button("❌ Đóng hướng dẫn", on_click=close_tut)
                st.markdown("---")
            # --- KẾT THÚC KHỐI HƯỚNG DẪN SỬ DỤNG ---

            is_shift_admin = (role in ['LanhDao', 'ToChucSanXuat'])
            
            tab_exists, df_content_static, roster_names_current, r_roles_current = fetch_vo_truc_so(tab_name_current)

            if not tab_exists:
                st.warning(f"CHƯA CÓ VỎ TRỰC SỐ NGÀY {date_str_display}. HIỆN HỆ THỐNG ĐANG KHẮC PHỤC LỖI SAI LỊCH TRỰC LĐP, TCSX VUI LÒNG TỰ CHỌN THỦ CÔNG Ạ.")
                if is_shift_admin:
                    
                    with st.spinner("⚡ Đang kết nối siêu tốc đa luồng để phân tích Lịch..."):
                        auto_ldp, auto_tcsx, auto_btv, auto_ht, scan_errors = lay_nhan_su_tu_lich_phuc_tap(target_date, list_nv)
                    
                    if scan_errors:
                        for err in scan_errors: st.warning(err)
                        
                    default_roster = ["--"] * 8
                    default_roster[0] = match_nv(get_lanh_dao_ban(target_date), list_nv) or "--"
                    default_roster[1] = auto_ldp if auto_ldp else "--"
                    default_roster[2] = auto_btv[0] if len(auto_btv) > 0 else "--" 
                    default_roster[3] = auto_tcsx if auto_tcsx else "--"          
                    
                    # Ưu tiên để trống vị trí 4 & 5, chỉ điền khi kíp trực có từ 4-5 BTV trở lên
                    default_roster[4] = auto_btv[4] if len(auto_btv) > 4 else "--" 
                    default_roster[5] = auto_btv[3] if len(auto_btv) > 3 else "--" 
                    
                    default_roster[6] = auto_btv[1] if len(auto_btv) > 1 else "--" 
                    default_roster[7] = auto_btv[2] if len(auto_btv) > 2 else "--" 

                    with st.form("init_roster"):
                        cols = st.columns(3); roster_vals = []
                        dynamic_date_key = date_str_display.replace('/', '')
                        
                        for i, r_t in enumerate(ROLES_HEADER):
                            with cols[i%3]: 
                                def_val = default_roster[i]
                                options = ["--"] + list_nv
                                if def_val and def_val != "--" and def_val not in options:
                                    options.append(def_val)
                                
                                def_idx = options.index(def_val) if def_val in options else 0
                                val = st.selectbox(f"**{r_t}**", options, index=def_idx, key=f"cr_{i}_{dynamic_date_key}")
                                roster_vals.append(val if val != "--" else "")
                        
                        if st.form_submit_button("🚀 TẠO VỎ TRỰC SỐ MỚI"):
                            with st.spinner("Đang tạo vỏ trực số chuẩn Formatting..."):
                                try:
                                    sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                                    w = sh_trucso.add_worksheet(title=tab_name_current, rows=30, cols=20, index=0)
                                    dinh_dang_dep(w, roster_vals)
                                    tu_dong_cap_nhat_thong_ke(date_str_display, roster_vals)
                                    clear_trucso_cache()
                                    st.success("ĐÃ TẠO XONG VỎ TRỰC SỐ!"); time.sleep(1); st.rerun()
                                except Exception as e: st.error(str(e))
            elif tab_exists:
                is_shift_ldp = False
                is_shift_tcsx = False
                try:
                    ldp_in_sheet = str(roster_names_current[1]).strip().lower() if len(roster_names_current) > 1 else ""
                    tcsx_in_sheet = str(roster_names_current[3]).strip().lower() if len(roster_names_current) > 3 else ""
                    curr_lower = curr_name.lower()
                    
                    if ldp_in_sheet and ldp_in_sheet != "--" and (ldp_in_sheet in curr_lower or curr_lower in ldp_in_sheet): is_shift_ldp = True
                    if tcsx_in_sheet and tcsx_in_sheet != "--" and (tcsx_in_sheet in curr_lower or curr_lower in tcsx_in_sheet): is_shift_tcsx = True
                except: pass
                
                if role == 'LanhDao': 
                    is_shift_ldp = True
                    is_shift_tcsx = True
                if role == 'ToChucSanXuat':
                    is_shift_tcsx = True

                render_crew_board_html(roster_names_current, r_roles_current, date_str_display)

                st.write("")
                filter_opt = st.pills(
                    "Bộ lọc",
                    [
                        "Tất cả",
                        "🔥 Sắp đến giờ (<1h) chưa xong",
                        "⏳ Chờ TCSX/LĐP chưa duyệt",
                        "🚨 Cảnh báo rủi ro",
                        "🔴 Cần sửa",
                        "🔄 BTV đã sửa",
                        "👀 Chờ TCSX duyệt",
                        "⏳ Chờ LĐP duyệt",
                        "✅ Đã duyệt"
                    ],
                    default="Tất cả",
                    label_visibility="collapsed"
                )
                # ================= KHỐI HÀM XỬ LÝ DỮ LIỆU CHUNG (DÙNG CHO FRAGMENT) =================
                def get_realtime_summary(tab_name):
                    _, df_content, _, _ = fetch_vo_truc_so(tab_name)
                    if df_content.empty: return pd.DataFrame(), pd.DataFrame()
                    
                    split_idx = len(df_content)
                    for i, row in df_content.iterrows():
                        b_val = str(row.get('NỘI DUNG', '')).strip().upper()
                        if "PHÂN CÔNG TRẢ LỜI BÌNH LUẬN" in b_val:
                            split_idx = i
                            break
                        c_val = str(row.get('ĐỊNH DẠNG', '')).strip().upper()
                        d_val = str(row.get('NỀN TẢNG', '')).strip().upper()
                        if 'LINK' in c_val and 'PHỤ TRÁCH' in d_val:
                            split_idx = i
                            break
                    
                    df_main = pd.DataFrame()
                    df_seeding = pd.DataFrame()
                    if split_idx != -1:
                        df_main = df_content.iloc[:split_idx].copy()
                        if split_idx < len(df_content):
                            df_seeding = df_content.iloc[split_idx:].copy()
                    
                    df_context = df_main.copy()
                    def is_valid_row(row):
                        stt = str(row.get('STT', ''))
                        nd = str(row.get('NỘI DUNG', ''))
                        nt = str(row.get('NỀN TẢNG', ''))
                        stt = "" if stt.lower() in ['nan', '<na>', 'none'] else stt.strip()
                        nd = "" if nd.lower() in ['nan', '<na>', 'none'] else nd.strip()
                        nt = "" if nt.lower() in ['nan', '<na>', 'none'] else nt.strip()
                        return stt != "" or nd != "" or nt != ""
                        
                    df_context = df_context[df_context.apply(is_valid_row, axis=1)]

                    df_context['NỘI DUNG_GROUP'] = df_context['NỘI DUNG'].replace('', pd.NA).ffill()
                    df_context['NỘI DUNG_GROUP'] = df_context['NỘI DUNG_GROUP'].fillna("Chưa có tên")
                    
                    df_context = df_context.dropna(subset=['NỘI DUNG_GROUP'])
                    df_context = df_context[df_context['NỘI DUNG_GROUP'].astype(str).str.strip() != "Chưa có tên"]
                    
                    df_context['NHÂN SỰ'] = df_context['NHÂN SỰ'].replace('', pd.NA).ffill().fillna("Chưa phân công")
                    df_context['NHÂN SỰ_NORM'] = df_context['NHÂN SỰ'].apply(lambda x: normalize_btv_names_strict(x, list_nv))
                    df_context['NGUỒN'] = df_context['NGUỒN'].replace('', pd.NA).ffill().fillna("")
                    
                    summary_data = []
                    unique_products = df_context['NỘI DUNG_GROUP'].unique()
                    valid_products = [p for p in unique_products if str(p).strip() != ""]
                    
                    for prod in valid_products:
                        group = df_context[df_context['NỘI DUNG_GROUP'] == prod]
                        smart_status = get_smart_status(group)
                        
                        btvs = group['NHÂN SỰ_NORM'].unique()
                        btv_name = ", ".join([b for b in btvs if b and b != "Chưa Phân Công"]) if len(btvs) > 0 else "Chưa phân công"
                        plats = group['NỀN TẢNG'].replace('', pd.NA).dropna().tolist()
                        tg_list = [str(x).strip() for x in group['THỜI GIAN ĐĂNG BÀI'].tolist() if str(x).strip() and str(x).lower() not in ['nan', '<na>', 'none']]
                        raw_tg_val = tg_list[0] if tg_list else date_str_display
                        
                        link_duyet_vals = [str(x) for x in group['LINK DUYỆT'].tolist() if str(x).strip() and str(x).lower() not in ['nan', '<na>', 'none']]
                        raw_link_duyet = "\n\n".join(link_duyet_vals)
                        curr_txt, curr_link = split_text_link(raw_link_duyet)
                        queue_bg_scan(curr_txt, smart_status)

                        lsp_vals = [str(x).strip() for x in group['LINK SẢN PHẨM'].tolist() if str(x).strip() and str(x).lower() not in ['nan', '<na>', 'none']]
                        first_lsp = lsp_vals[0].split("\n")[0].strip() if lsp_vals else ""

                        status_list = group['STATUS'].replace('', pd.NA).dropna().astype(str).tolist()
                        is_urgent, urgent_msg = check_post_urgency(tg_list[0] if tg_list else "", smart_status, status_list, target_date)

                        ai_badge = ""
                        if curr_txt and len(curr_txt.strip()) >= 10:
                            t_hash = hashlib.md5(curr_txt.strip().encode('utf-8')).hexdigest()
                            ai_ans = AI_ENGINE["cache"].get(t_hash) or st.session_state.get(f"ai_res_{t_hash}")
                            if ai_ans:
                                if any(k in ai_ans.lower() for k in ["nội dung an toàn", "đủ điều kiện", "ít rủi ro"]):
                                    ai_badge = "✅ AI: Ít rủi ro"
                                elif "⚠️" in ai_ans:
                                    ai_badge = "⚠️ AI: Chờ quét lại"
                                else:
                                    ai_badge = "🚨 AI: Có góp ý sửa"
                            else:
                                ai_badge = "⏳ AI đang quét..."

                        summary_data.append({
                            "STT": str(group.iloc[0].get('STT', '')).strip(),
                            "Sản phẩm": prod,
                            "Định dạng": str(group.iloc[0].get('ĐỊNH DẠNG', '')).strip(),
                            "Nguồn": str(group.iloc[0].get('NGUỒN', '')).strip(),
                            "BTV": btv_name,
                            "Tiến độ": smart_status,
                            "Nền tảng": ", ".join(plats),
                            "Thời gian đăng bài": raw_tg_val,
                            "Link duyệt": curr_link,
                            "Link SP": first_lsp,
                            "Is_Urgent": is_urgent,
                            "Urgent_Msg": urgent_msg,
                            "AI_Badge": ai_badge
                        })
                        
                        link_duyet_vals = [str(x) for x in group['LINK DUYỆT'].tolist() if str(x).strip() and str(x).lower() not in ['nan', '<na>', 'none']]
                        raw_link_duyet = "\n\n".join(link_duyet_vals)
                        curr_txt, _ = split_text_link(raw_link_duyet)
                        queue_bg_scan(curr_txt, smart_status)
                    
                    df_summary = pd.DataFrame(summary_data)
                    return df_summary, df_seeding

                # ================= FRAGMENT 1: CHỈ TẢI LẠI BIỂU ĐỒ TRÊN CÙNG =================
                @st.fragment(run_every="40s")
                def render_top_dashboard(current_filter):
                    df_summary, _ = get_realtime_summary(tab_name_current)
                    if not df_summary.empty:
                        m1, m2, m3, m4, m5, m6, m7 = st.columns(7)
                        m1.metric("📌 Tổng bài", len(df_summary))
                        m2.metric("📝 Đang làm", len(df_summary[df_summary["Tiến độ"] == "📝 BTV đang hoàn thiện"]))
                        m3.metric("👀 Chờ TCSX", len(df_summary[df_summary["Tiến độ"] == "👀 Chờ TCSX duyệt"]))
                        m4.metric("⏳ Chờ LĐP", len(df_summary[df_summary["Tiến độ"] == "⏳ Chờ LĐP duyệt"]))
                        m5.metric("🔴 Cần sửa", len(df_summary[df_summary["Tiến độ"] == "🔴 Cần sửa"]))
                        m6.metric("🔄 BTV đã sửa", len(df_summary[df_summary["Tiến độ"] == "🔄 BTV đã sửa"]))
                        m7.metric("✅ Đã chốt", len(df_summary[df_summary["Tiến độ"] == "✅ Đã duyệt"]))
                        
                        st.write("")
                        btv_list = [b for b in df_summary['BTV'].unique() if b not in ["Chưa Phân Công", "Chưa phân công", ""]]
                        if btv_list:
                            btv_cols = st.columns(len(btv_list))
                            for i, b in enumerate(btv_list):
                                b_df = df_summary[df_summary['BTV'] == b]
                                total_b = len(b_df)
                                done_b = len(b_df[b_df['Tiến độ'].astype(str).str.contains("Đã duyệt", na=False)])
                                btv_cols[i].metric(label=b, value=f"{done_b}/{total_b}") 

                        st.write("")
                        
                        fig_btv = px.histogram(
                            df_summary,
                            y="BTV",
                            color="Tiến độ",
                            orientation="h",
                            color_discrete_map={
                                "✅ Đã duyệt": "#065F46",
                                "🔴 Cần sửa": "#DC2626",
                                "🚨 Cảnh báo rủi ro": "#991B1B",
                                "🔄 BTV đã sửa": "#2563EB",
                                "👀 Chờ TCSX duyệt": "#EAB308",
                                "⏳ Chờ LĐP duyệt": "#EA580C",
                                "📝 BTV đang hoàn thiện": "#71717A",
                            },
                        )
                        fig_btv.update_layout(
                            barmode="stack",
                            yaxis_title=None,
                            xaxis_title="Số lượng bài",
                            margin=dict(l=0, r=0, t=28, b=0),
                            height=210,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="#FFFFFF",
                            font=dict(family="IBM Plex Sans, sans-serif", color="#18181B", size=12),
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
                        )
                        fig_btv.update_xaxes(showgrid=True, gridcolor="#E4E4E7", linecolor="#18181B", linewidth=1)
                        fig_btv.update_yaxes(linecolor="#18181B", linewidth=1)
                        st.plotly_chart(fig_btv, use_container_width=True)

                # Chạy khối Biểu đồ
                render_top_dashboard(filter_opt)
                st.divider()

                # ================= KHU VỰC XỬ LÝ & DUYỆT BÀI (NẰM GIỮA - TĨNH) =================
# ================= CÔNG CỤ SẮP XẾP LẠI BẢNG GOOGLE SHEET CHO TCSX =================
                with st.container(border=True):
                    st.markdown("##### 🔃 SẮP XẾP & CHUẨN HÓA LẠI BẢNG GOOGLE SHEET")
                    st.caption(
                        "Khi cần điều phối, TCSX có thể bấm các nút dưới đây để sắp xếp theo **Giờ đăng** hoặc trả lại **Thứ tự thêm vào vỏ ban đầu**."
                    )
                    csort0, csort1, csort2, csort3 = st.columns(4)
                    
                    # Thêm biến date_key để tạo key duy nhất
                    date_key = date_str_display.replace('/', '')

                    if csort0.button("📥 Xếp theo Thứ tự thêm vào vỏ", type="primary", use_container_width=True, key=f"btn_sort_added_{date_key}"):
                        with st.spinner("Đang khôi phục lại thứ tự thêm tin vào vỏ trên Google Sheet..."):
                            with SHEET_LOCK:
                                sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                                wks_today = sh_trucso.worksheet(tab_name_current)
                                sort_vo_truc_so_sheet(wks_today, sort_mode="added")
                            clear_trucso_cache()
                            st.success("✅ Đã xếp lại theo đúng thứ tự thêm tin vào vỏ & đánh lại STT!")
                            time.sleep(0.8)
                            st.rerun()

                    if csort1.button("⏰ Sắp xếp theo Giờ đăng", use_container_width=True, key=f"btn_sort_time_{date_key}"):
                        with st.spinner("Đang sắp xếp chuẩn theo Giờ đăng & Chuyên mục trên Google Sheet..."):
                            with SHEET_LOCK:
                                sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                                wks_today = sh_trucso.worksheet(tab_name_current)
                                sort_vo_truc_so_sheet(wks_today, sort_mode="time")
                            clear_trucso_cache()
                            st.success("✅ Đã sắp xếp lại theo Giờ đăng & đánh lại STT thành công!")
                            time.sleep(0.8)
                            st.rerun()

                    if csort2.button("👤 Sắp xếp theo BTV", use_container_width=True, key=f"btn_sort_btv_{date_key}"):
                        with st.spinner("Đang sắp xếp theo BTV & Giờ đăng trên Google Sheet..."):
                            with SHEET_LOCK:
                                sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                                wks_today = sh_trucso.worksheet(tab_name_current)
                                sort_vo_truc_so_sheet(wks_today, sort_mode="btv")
                            clear_trucso_cache()
                            st.success("✅ Đã sắp xếp lại theo BTV & đánh lại STT thành công!")
                            time.sleep(0.8)
                            st.rerun()

                    if csort3.button("🔤 Sắp xếp theo Tên bài (A-Z)", use_container_width=True, key=f"btn_sort_title_{date_key}"):
                        with st.spinner("Đang sắp xếp theo Tên bài A-Z trên Google Sheet..."):
                            with SHEET_LOCK:
                                sh_trucso = ket_noi_sheet(LINK_VO_TRUC_SO)
                                wks_today = sh_trucso.worksheet(tab_name_current)
                                sort_vo_truc_so_sheet(wks_today, sort_mode="title")
                            clear_trucso_cache()
                            st.success("✅ Đã sắp xếp lại theo Tên bài (A-Z) & đánh lại STT thành công!")
                            time.sleep(0.8)
                            st.rerun()

# Tách dữ liệu Seeding để dùng cho bảng Seeding bên dưới
                _, df_seeding_st = get_realtime_summary(tab_name_current)

                # ================= BẢNG THỐNG KÊ TIN BÀI TƯƠNG TÁC (CLICK MỞ POPUP) =================
                @st.fragment(run_every="20s")
                def render_bottom_tables(current_filter):
                    df_summary, df_seeding = get_realtime_summary(tab_name_current)
                    if df_summary.empty:
                        st.info("📭 Chưa có bài viết nào trong Vỏ trực số ngày hôm nay.")
                        return

                    # Cảnh báo nổi bật trên đầu bảng nếu có bài còn < 1 tiếng đến giờ đăng mà chưa duyệt
                    df_urgent = df_summary[df_summary["Is_Urgent"] == True]
                    if not df_urgent.empty:
                        with st.container(border=True):
                            st.error(f"⏰ **CẢNH BÁO: CÓ {len(df_urgent)} BÀI SẮP ĐẾN GIỜ ĐĂNG (< 1 TIẾNG) HOẶC QUÁ GIỜ NHƯNG CHƯA DUYỆT XONG!**")
                            for _, u_row in df_urgent.iterrows():
                                st.markdown(
                                    f"- **{u_row['Urgent_Msg']}** | Bài: **{u_row['Sản phẩm'][:70]}** "
                                    f"*(BTV: {u_row['BTV']} — Giờ đăng: `{u_row['Thời gian đăng bài']}` — Trạng thái: {u_row['Tiến độ']})*"
                                )

                    st.markdown("##### 📋 BẢNG ĐIỀU PHỐI & THỐNG KÊ TIN BÀI (BẤM VÀO TỪNG DÒNG ĐỂ DUYỆT / SỬA)")
                    df_show = df_summary.copy()
                    if current_filter == "🔥 Sắp đến giờ (<1h) chưa xong":
                        df_show = df_show[df_show["Is_Urgent"] == True]
                    elif current_filter == "⏳ Chờ TCSX/LĐP chưa duyệt":
                        df_show = df_show[df_show["Tiến độ"] != "✅ Đã duyệt"]
                    elif current_filter and current_filter != "Tất cả":
                        df_show = df_show[df_show["Tiến độ"] == current_filter]

                    if df_show.empty:
                        st.info("📭 Không có bài viết nào trong bộ lọc này.")
                    else:
                        # Bọc toàn bộ danh sách thẻ vào thẻ div scroll
                        st.markdown('<div class="post-list-container">', unsafe_allow_html=True)
                        for idx_row, row_item in df_show.iterrows():
                            prod_title = row_item["Sản phẩm"]
                            is_urg = bool(row_item.get("Is_Urgent", False))
                            is_app = (row_item["Tiến độ"] == "✅ Đã duyệt")
                            card_cls = "post-card-row urgent" if is_urg else ("post-card-row approved" if is_app else "post-card-row")

                            plat_html_list = []
                            for p_raw in str(row_item.get("Nền tảng", "")).split(","):
                                p_clean = _canonical_platform(p_raw.strip())
                                if p_clean:
                                    p_lbl, p_col = PLATFORM_BADGE_STYLE.get(p_clean, (p_clean, "#1877f2"))
                                    plat_html_list.append(f'<span class="plat-chip" style="background:{p_col};">{html_lib.escape(p_lbl)}</span>')
                            plats_html = "".join(plat_html_list) or '<span style="color:#888;font-size:11px;">Chưa chọn nền tảng</span>'

                            urg_html = f'<div class="urgent-badge">{html_lib.escape(row_item["Urgent_Msg"])}</div>' if is_urg else ""
                            ai_txt = row_item.get("AI_Badge", "")
                            ai_bg = "#d1fae5;color:#065f46;" if "Ít rủi ro" in ai_txt else ("#fee2e2;color:#991b1b;" if "góp ý" in ai_txt else "#f3f4f6;color:#374151;")
                            ai_html = f'<span class="ai-mini-badge" style="background:{ai_bg}">{html_lib.escape(ai_txt)}</span>' if ai_txt else ""

                            safe_title = html_lib.escape(prod_title)
                            safe_btv = html_lib.escape(row_item["BTV"])
                            safe_tg = html_lib.escape(row_item["Thời gian đăng bài"])
                            safe_st = html_lib.escape(row_item["Tiến độ"])
                            safe_src = html_lib.escape(row_item.get("Nguồn", "") or "--")

                            c_card, c_links, c_action = st.columns([5.2, 1.3, 1.1])
                            with c_card:
                                st.markdown(
                                    f'<div class="{card_cls}">'
                                    f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">'
                                    f'<div style="flex:1;min-width:240px;">'
                                    f'<div style="font-size:13.5px;font-weight:700;color:#1c1e21;line-height:1.35;margin-bottom:4px;">'
                                    f'<span style="color:#1877f2;">#{row_item.get("STT", idx_row+1)}</span> — {safe_title}</div>'
                                    f'<div>{plats_html} <span style="font-size:11.5px;color:#65676b;">📂 Nguồn: <b>{safe_src}</b></span></div>'
                                    f'</div>'
                                    f'<div style="text-align:right;min-width:190px;">'
                                    f'<div style="font-size:12.5px;font-weight:700;">{safe_st}</div>'
                                    f'<div style="font-size:12px;color:#4b4f56;margin-top:2px;">👤 <b>{safe_btv}</b> | 🕒 <b>{safe_tg}</b></div>'
                                    f'{ai_html} {urg_html}'
                                    f'</div>'
                                    f'</div>'
                                    f'</div>',
                                    unsafe_allow_html=True
                                )
                            with c_links:
                                l_duyet = str(row_item.get("Link duyệt", "")).strip()
                                l_sp = str(row_item.get("Link SP", "")).strip()
                                if l_duyet:
                                    full_d = l_duyet if l_duyet.startswith("http") else f"https://{l_duyet}"
                                    st.link_button("▶️ Mở Nháp", full_d, use_container_width=True)
                                if l_sp:
                                    full_s = l_sp if l_sp.startswith("http") else f"https://{l_sp}"
                                    st.link_button("🌐 Đã Đăng", full_s, use_container_width=True)
                                if not l_duyet and not l_sp:
                                    st.caption("*(Chưa gắn link)*")
                            with c_action:
                                if st.button("⚡ Duyệt / Sửa", key=f"open_mdl_{idx_row}_{tab_name_current}", type="primary" if is_urg else "secondary", use_container_width=True):
                                    open_post_popup(prod_title, tab_name_current, target_date, list_nv, curr_name, is_shift_tcsx, is_shift_ldp)
                        st.markdown('</div>', unsafe_allow_html=True)

                    seeding_clean = []
                    if not df_seeding.empty:
                        for _, r in df_seeding.iterrows():
                            task = str(r.get('NỘI DUNG', '')).strip()
                            if task == "" or task.lower() in ['nan', '<na>', 'none']: continue
                            seeding_clean.append({
                                "STT": str(r.get('STT', '')).replace('nan', '').strip(),
                                "Nhiệm vụ": task,
                                "Link": str(r.get('ĐỊNH DẠNG', '')).replace('nan', '').strip(),
                                "Phụ trách": str(r.get('NỀN TẢNG', '')).replace('nan', '').strip(),
                                "KPI": str(r.get('STATUS', '')).replace('nan', '').strip(),
                                "Tiến độ": str(r.get('CHECK', '')).replace('nan', '').strip()
                            })
                    if seeding_clean:
                        st.markdown("---")
                        st.markdown("##### 🚀 DANH SÁCH NHIỆM VỤ SEEDING & QUẢNG BÁ (CẬP NHẬT TRỰC TIẾP TỪ SHEET)")
                        st.dataframe(
                            pd.DataFrame(seeding_clean),
                            use_container_width=True,
                            hide_index=True,
                            column_config={"Nhiệm vụ": st.column_config.TextColumn("Nhiệm vụ", width="large")}
                        )

                # ================= FORM THÊM BÀI MỚI (BỔ SUNG GIỜ ĐĂNG & NGÀY ĐĂNG) =================
                with st.expander("➕ THÊM BÀI MỚI VÀO VỎ TRỰC SỐ", expanded=False):
                    with st.form("add_news_form", clear_on_submit=True):
                        c1, c2 = st.columns([3, 1])
                        ts_noidung = c1.text_area("Tên bài / Nội dung", placeholder="Nhập nội dung...")
                        ts_dinhdang = c2.selectbox("Định dạng", OPTS_DINH_DANG)
                        
                        c3, c4, c5, c6 = st.columns(4)
                        ts_nentang = c3.multiselect("Nền tảng xuất bản", OPTS_NEN_TANG)
                        
                        idx_cho_xu_ly = OPTS_STATUS_TRUCSO.index("Chờ xử lý") if "Chờ xử lý" in OPTS_STATUS_TRUCSO else 0
                        ts_status = c4.selectbox("Trạng thái", OPTS_STATUS_TRUCSO, index=idx_cho_xu_ly)
                        
                        ts_nhansu = c5.multiselect("BTV Thực hiện", list_nv, default=[curr_name] if curr_name in list_nv else None)
                        ts_check = c6.text_input("Ghi chú Check", placeholder="VD: ASAP, tham khảo BTV A,...")

                        st.markdown("**⏰ LỊCH XUẤT BẢN DỰ KIẾN (TỰ ĐỘNG ĐỒNG BỘ VÀO BẢNG ĐIỀU PHỐI META PLANNER):**")
                        c_time_add, c_date_add, c_note_sched = st.columns([1.2, 1.2, 2.6])
                        ts_giodang = c_time_add.time_input(
                            "Giờ đăng dự kiến (Tùy chọn)",
                            value=None,
                            step=timedelta(minutes=15),
                            help="Chọn giờ đăng (hoặc để trống nếu chưa chốt giờ). Giãn cách khuyến nghị tối thiểu 30 phút."
                        )
                        ts_ngaydang = c_date_add.date_input(
                            "Ngày đăng dự kiến",
                            value=target_date,
                            format="DD/MM/YYYY",
                            help="Mặc định là ngày của Vỏ trực số hiện tại, có thể đổi sang ngày khác nếu làm bài để dành."
                        )
                        c_note_sched.info("💡 Khi chọn Giờ đăng & Ngày đăng, bài viết sẽ tự động hiển thị trên **Bảng cuộn Kế Hoạch (Meta Planner)** của các nền tảng tương ứng.")
                        
                        st.markdown("**THÔNG TIN BỔ SUNG & NỘI DUNG:**")
                        c_nguon, c_drive = st.columns(2)
                        ts_nguon = c_nguon.text_input("Nguồn lấy tin", placeholder="VD: Reuters, APTN, VTV1...")
                        ts_linkduyet = c_drive.text_input("LINK GOOGLE DRIVE")
                        ts_texttin = st.text_area("TEXT CỦA TIN", height=100)
                        
                        if st.form_submit_button("THÊM VÀO VỎ TRỰC SỐ", type="primary"):
                            plats = ts_nentang if ts_nentang else [""]
                            merged_link_duyet = merge_text_link(ts_texttin, ts_linkduyet)
                            post_time_str = ts_giodang.strftime("%H:%M:%S") if ts_giodang else ""
                            post_date_str = ts_ngaydang.strftime("%d/%m/%Y") if ts_ngaydang else date_str_display

                            # Lưu tạm vào Optimistic Cache để hiện lên Bảng và Timeline ngay lập tức (0 giây)
                            combined_tg_opt = format_thoi_gian_dang(post_time_str, post_date_str)
                            opt_rows_build = []
                            for idx_p, p in enumerate(plats):
                                if idx_p == 0:
                                    opt_rows_build.append(["99", ts_noidung, ts_dinhdang, p, ts_status, ts_check, ts_nguon, ", ".join(ts_nhansu), "", "", "", combined_tg_opt, "", merged_link_duyet])
                                else:
                                    opt_rows_build.append(["100", "", ts_dinhdang, p, ts_status, "", "", "", "", "", "", "", "", ""])
                            AI_ENGINE["optimistic_posts"].append({
                                "tab_name": tab_name_current,
                                "title": ts_noidung,
                                "rows": opt_rows_build
                            })
                            
                            # Chạy ngầm đa luồng để ghi lên Google Sheet
                            AI_ENGINE["executor"].submit(
                                bg_add_news,
                                tab_name_current,
                                ts_noidung,
                                ts_dinhdang,
                                plats,
                                ts_status,
                                ts_check,
                                ts_nguon,
                                ts_nhansu,
                                post_time_str,
                                post_date_str,
                                merged_link_duyet
                            )
                            
                            sched_msg = f" (Lịch đăng: {ts_giodang.strftime('%H:%M')} ngày {post_date_str})" if ts_giodang else f" (Ngày đăng: {post_date_str})"
                            st.success(f"✅ Đã thêm bài **'{ts_noidung}'**{sched_msg}. Google Sheet đang tự động cập nhật và căn chỉnh ô. Bạn có thể tiếp tục thêm tin khác vào vỏ.")
                            time.sleep(1.2)
                            clear_cache_and_rerun()

                # Chạy khối Bảng thống kê
                render_bottom_tables(filter_opt)
                st.divider()

                # Tích hợp luôn Bảng điều phối lịch đăng (Meta Planner) ngay trong Vỏ Trực Số để tiện theo dõi
                with st.expander("🗓️ LỊCH BÀI ĐĂNG", expanded=True):
                    render_meta_planner_section(target_date, tab_name_current, list_nv, key_prefix="inline_trucso_planner")

                st.divider()

                # ================= KHU VỰC QUẢN LÝ SEEDING =================
                st.markdown("##### 🌱 KHU VỰC QUẢN LÝ SEEDING & TƯƠNG TÁC")
                st.caption("Quản lý các nhiệm vụ trả lời bình luận, mồi bình luận, tương tác trên nền tảng.")
                
                seeding_clean_form = []
                header_found = False
                for i, r in df_seeding_st.iterrows():
                    c_val = str(r.get('ĐỊNH DẠNG', '')).strip().upper()
                    if 'LINK' in c_val:
                        header_found = True
                        continue
                    if not header_found:
                        continue
                        
                    task_sd = str(r.get('NỘI DUNG', '')).strip()
                    if task_sd == "" or task_sd.lower() in ['nan', '<na>', 'none', 'nhiệm vụ']: continue
                    
                    seeding_clean_form.append({
                        "ID_ROW": i + 6, 
                        "STT": str(r.get('STT', '')).replace('nan', '').strip(),
                        "Nhiệm vụ": task_sd,
                        "Link": str(r.get('ĐỊNH DẠNG', '')).replace('nan', '').strip(),
                        "Phụ trách": str(r.get('NỀN TẢNG', '')).replace('nan', '').strip(),
                        "KPI": str(r.get('STATUS', '')).replace('nan', '').strip(),
                        "Nhân sự": str(r.get('CHECK', '')).replace('nan', '').strip(),
                        "Kết quả": str(r.get('NGUỒN', '')).replace('nan', '').strip()
                    })
                    
                if seeding_clean_form:
                    df_seed_edit = pd.DataFrame(seeding_clean_form)
                    edited_seed = st.data_editor(
                        df_seed_edit, 
                        use_container_width=True, 
                        hide_index=True,
                        column_config={
                            "ID_ROW": None,
                            "STT": st.column_config.TextColumn("STT", width="small", disabled=True),
                            "Nhiệm vụ": st.column_config.TextColumn("Nhiệm vụ", width="large", disabled=True),
                            "Link": st.column_config.TextColumn("Link post", width="medium"),
                            "Phụ trách": st.column_config.TextColumn("Nền tảng / Phụ trách", width="small"),
                            "KPI": st.column_config.TextColumn("KPI Yêu cầu", width="medium"),
                            "Nhân sự": st.column_config.TextColumn("BTV Thực hiện", width="medium"),
                            "Kết quả": st.column_config.TextColumn("Kết quả", width="medium")
                        },
                        key="edit_seeding_table"
                    )
                    
                    col_btn1, col_btn2 = st.columns([2, 4])
                    with col_btn1:
                        if st.button("💾 LƯU CẬP NHẬT KẾT QUẢ", type="primary", use_container_width=True):
                            cells_to_update_seed = []
                            for idx_s, r_s in edited_seed.iterrows():
                                sheet_r = int(r_s['ID_ROW'])
                                cells_to_update_seed.extend([
                                    (sheet_r, 3, r_s['Link']), (sheet_r, 4, r_s['Phụ trách']),
                                    (sheet_r, 5, r_s['KPI']), (sheet_r, 6, r_s['Nhân sự']),
                                    (sheet_r, 7, r_s['Kết quả'])
                                ])
                            if cells_to_update_seed:
                                AI_ENGINE["executor"].submit(bg_update_seeding, tab_name_current, cells_to_update_seed)
                                st.success("✅ Đã cập nhật ngầm bảng Seeding!")
                                time.sleep(0.5)
                                clear_cache_and_rerun()

                    st.markdown("---")
                    del_sd_id = st.selectbox("Chọn STT Nhiệm vụ Seeding để xóa:", ["--"] + df_seed_edit['STT'].tolist())
                    if st.button("🗑️ XÓA NHIỆM VỤ NÀY"):
                        if del_sd_id != "--":
                            with st.spinner("Đang xóa..."):
                                target_r = df_seed_edit[df_seed_edit['STT'] == del_sd_id].iloc[0]['ID_ROW']
                                row_0_based = int(target_r) - 1
                                wks_sd = ket_noi_sheet(LINK_VO_TRUC_SO).worksheet(tab_name_current)
                                del_req = {"deleteDimension": {"range": {"sheetId": wks_sd.id, "dimension": "ROWS", "startIndex": row_0_based, "endIndex": row_0_based + 1}}}
                                wks_sd.spreadsheet.batch_update({"requests": [del_req]})
                                clear_trucso_cache()
                                st.success("Đã xóa!"); time.sleep(1); st.rerun()
                else:
                    st.info("Chưa có nhiệm vụ Seeding nào trong ngày hôm nay.")
                    
                with st.expander("➕ THÊM NHIỆM VỤ SEEDING MỚI", expanded=False):
                    with st.form("add_seeding_form", clear_on_submit=True):
                        s_nhiemvu = st.text_area("Nhiệm vụ (VD: Text ảnh... explainer...)")
                        cs1, cs2 = st.columns(2)
                        s_link = cs1.text_input("Link bài post")
                        s_phutrach = cs2.text_input("Phụ trách / Nền tảng")
                        cs3, cs4 = st.columns(2)
                        s_kpi = cs3.text_input("KPI Yêu cầu")
                        s_nhansu = cs4.selectbox("Nhân sự thực hiện", [""] + list_nv)
                        
                        if st.form_submit_button("THÊM NHIỆM VỤ"):
                            AI_ENGINE["executor"].submit(bg_add_seeding, tab_name_current, s_nhiemvu, s_link, s_phutrach, s_kpi, s_nhansu)
                            st.success("✅ Đã ghi nhận! Hệ thống đang tạo nhiệm vụ Seeding ngầm. Form đã dọn sạch để thêm tiếp.")
                            time.sleep(1.5)
                            clear_cache_and_rerun()

    # ================= TAB MỚI: KẾ HOẠCH ĐĂNG ĐA NỀN TẢNG (META PLANNER) =================
    if "🗓️ LỊCH BÀI ĐĂNG" in tab_dict:
        with tab_dict["🗓️ LỊCH BÀI ĐĂNG"]:
            render_meta_planner_section(
                target_date if 'target_date' in locals() else get_vn_today(),
                tab_name_current if 'tab_name_current' in locals() else get_vn_today().strftime("%d/%m/%Y"),
                list_nv,
                key_prefix="dedicated_tab_planner"
            )

    # ================= TAB 1: TẠO LPS TỰ ĐỘNG =================
    if "📺 TẠO LPS" in tab_dict:
        with tab_dict["📺 TẠO LPS"]:
            st.header("📺 CÔNG CỤ XUẤT LỊCH PHÁT SÓNG TỰ ĐỘNG")
            
            tom_date = get_vn_time().date() + timedelta(days=1)
            col_d, col_s = st.columns([1, 2])
            target_date_lps = col_d.date_input("📅 Chọn Ngày phát sóng:", value=tom_date, format="DD/MM/YYYY")
            
            excel_bytes = get_public_gsheet_as_excel(LINK_KHUNG_LPS)
            
            if not excel_bytes:
                st.error("⚠️ Không thể tải dữ liệu tự động từ đường link Khung. Vui lòng tải file lên thủ công.")
                uploaded_file = st.file_uploader("📂 Tải lên file Excel Khung", type=["xlsx", "xls"])
                if uploaded_file: excel_bytes = uploaded_file.getvalue()
                
            if excel_bytes:
                try:
                    xls = pd.ExcelFile(io.BytesIO(excel_bytes))
                    sheet_names = xls.sheet_names
                    
                    best_idx = 0
                    for idx, title in enumerate(sheet_names):
                        dates = re.findall(r'(\d{1,2})[./](\d{1,2})', title)
                        if len(dates) >= 1:
                            try:
                                d1, m1 = int(dates[0][0]), int(dates[0][1])
                                d2, m2 = (int(dates[1][0]), int(dates[1][1])) if len(dates) >= 2 else (d1, m1)
                                y_target = target_date_lps.year
                                start_date = datetime(y_target, m1, d1).date()
                                y_end = y_target + 1 if m2 < m1 else y_target
                                end_date = datetime(y_end, m2, d2).date()
                                
                                if start_date <= target_date_lps <= end_date:
                                    best_idx = idx
                                    break
                            except: pass
                    
                    selected_sheet = col_s.selectbox("📍 Đã tự động chọn Tab Khung phù hợp (Có thể đổi):", sheet_names, index=best_idx)
                    
                    df_khung = pd.read_excel(xls, sheet_name=selected_sheet, header=None)
                    
                    days_of_week = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
                    selected_day = days_of_week[target_date_lps.weekday()]
                    
                    day_keywords = {"Thứ Hai": ["thứ hai", "monday", "mon"], "Thứ Ba": ["thứ ba", "tuesday", "tue"], "Thứ Tư": ["thứ tư", "wednesday", "wed"], "Thứ Năm": ["thứ năm", "thursday", "thu"], "Thứ Sáu": ["thứ sáu", "friday", "fri"], "Thứ Bảy": ["thứ bảy", "saturday", "sat"], "Chủ Nhật": ["chủ nhật", "sunday", "sun"]}
                    target_col_idx = -1; keywords = day_keywords[selected_day]
                    
                    for r_idx in range(min(5, len(df_khung))):
                        for c_idx in range(len(df_khung.columns)):
                            cell_val = str(df_khung.iloc[r_idx, c_idx]).lower()
                            if any(kw in cell_val for kw in keywords):
                                target_col_idx = c_idx; break
                        if target_col_idx != -1: break
                        
                    if target_col_idx == -1:
                        fallback_map = {"Thứ Hai": 8, "Thứ Ba": 9, "Thứ Tư": 10, "Thứ Năm": 11, "Thứ Sáu": 12, "Thứ Bảy": 13, "Chủ Nhật": 14}
                        target_col_idx = fallback_map[selected_day]
                    
                    time_col_idx = 3 
                    lps_data = []
                    
                    if target_col_idx < len(df_khung.columns):
                        for r_idx in range(5, len(df_khung)):
                            time_val = df_khung.iloc[r_idx, time_col_idx]
                            content_val = df_khung.iloc[r_idx, target_col_idx]
                            if not pd.isna(content_val) and str(content_val).strip() != "":
                                title, desc = parse_khung_cell(content_val)
                                formatted_time = format_time_col(time_val)
                                if title:
                                    exclude_keywords = [
                                        "weather forecast", "đệm", "filler", "trailer", 
                                        "amazing", "block", "promo", "tài trợ", "quảng cáo", "ident",
                                        "thời tiết", "weather", "bản tin thời tiết", "thoi tiet"
                                    ]
                                    title_lower = title.lower()
                                    if not any(kw in title_lower for kw in exclude_keywords): 
                                        lps_data.append({"Giờ phát sóng (hh:mm)": formatted_time, "Tiêu đề": title, "Mô tả": desc})
                    
                    if lps_data:
                        df_lps = pd.DataFrame(lps_data)
                        st.success(f"✅ Đã tự động bóc tách thành công LPS cho {selected_day} ngày {target_date_lps.strftime('%d/%m/%Y')}!")
                        edited_lps = st.data_editor(df_lps, use_container_width=True, hide_index=True)
                        
                        output = io.BytesIO()
                        with pd.ExcelWriter(output, engine='xlsxwriter') as writer: 
                            edited_lps.to_excel(writer, index=False, sheet_name=selected_day)
                        
                        st.download_button(
                            label="📥 TẢI FILE EXCEL LPS VỀ MÁY", 
                            data=output.getvalue(), 
                            file_name=f"LPS_VNTD_{target_date_lps.strftime('%d_%m')}.xlsx", 
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
                            type="primary"
                        )
                    else: 
                        st.warning(f"📭 Không tìm thấy dữ liệu phát sóng trong cột {selected_day} của Tab này.")
                except Exception as e:
                    st.error(f"Lỗi khi đọc file Khung: {e}")

    # ================= CÁC TAB KHÁC DÀNH CHO LÃNH ĐẠO / QUẢN LÝ =================
    if "✅ CHECKLIST" in tab_dict:
        with tab_dict["✅ CHECKLIST"]:
            st.header(f"📝 CHECKLIST CỦA: {curr_name.upper()}")
            col_view, col_date = st.columns([1, 2])
            view_mode = col_view.radio("Xem theo:", ["Hôm nay", "Tuần này", "Tháng này"], horizontal=True)
            today = get_vn_today()
            my_tasks = [t for t in df_cn.to_dict('records') if str(t.get('User')) == curr_name]
            filtered_tasks = []
            for t in my_tasks:
                try:
                    t_date = datetime.strptime(t['Ngay'], "%d/%m/%Y").date()
                    if view_mode == "Hôm nay" and t_date == today: filtered_tasks.append(t)
                    elif view_mode == "Tuần này" and today - timedelta(days=today.weekday()) <= t_date <= today + timedelta(days=6-today.weekday()): filtered_tasks.append(t)
                    elif view_mode == "Tháng này" and t_date.month == today.month and t_date.year == today.year: filtered_tasks.append(t)
                except: pass
            if filtered_tasks:
                df_my_view = pd.DataFrame(filtered_tasks); df_my_view['Xong'] = df_my_view['TrangThai'].apply(lambda x: True if str(x).upper() == "TRUE" else False)
                edited_df = st.data_editor(df_my_view[['TenViec', 'Ngay', 'GhiChu', 'Xong', '_sheet_row']], column_config={"Xong": st.column_config.CheckboxColumn("Hoàn thành", default=False), "_sheet_row": st.column_config.NumberColumn("ID", disabled=True, width="small"), "TenViec": st.column_config.TextColumn("Nội dung công việc", width="medium"), "Ngay": st.column_config.TextColumn("Ngày", disabled=True), "GhiChu": st.column_config.TextColumn("Ghi chú")}, hide_index=True, key="editor_checklist")
                
                if st.button("💾 CẬP NHẬT CHECKLIST"):
                    edited_data = []
                    for i, row in edited_df.iterrows():
                        source_row = None
                        if i in df_my_view.index and '_sheet_row' in df_my_view.columns:
                            try: source_row = int(df_my_view.loc[i, '_sheet_row'])
                            except: pass
                        if source_row:
                            edited_data.append((source_row, 4, "TRUE" if row['Xong'] else "FALSE"))
                            edited_data.append((source_row, 5, row['GhiChu']))
                    
                    if edited_data:
                        AI_ENGINE["executor"].submit(bg_update_checklist, edited_data)
                        st.success("✅ Đã cập nhật checklist ngầm!")
                        time.sleep(0.3)
                        load_du_lieu_app.clear()
                        st.rerun()
            else: st.info(f"Bạn chưa có việc cá nhân nào trong {view_mode.lower()}.")
            
            st.divider()
            c_add1, c_add2 = st.columns(2)
            with c_add1:
                st.markdown("#### ➕ TỰ TẠO VIỆC")
                with st.form("new_personal_task"):
                    n_ten = st.text_input("Nội dung"); n_ngay = st.date_input("Ngày", value=today, format="DD/MM/YYYY"); n_ghichu = st.text_input("Ghi chú")
                    if st.form_submit_button("THÊM"):
                        if n_ten:
                            with st.spinner("Đang thêm..."):
                                update_wks_canhan("append", [curr_name, n_ten, n_ngay.strftime("%d/%m/%Y"), "FALSE", n_ghichu])
                                st.success("Xong!"); st.rerun()
            with c_add2:
                st.markdown("#### 📥 LẤY TỪ VIỆC CHUNG")
                if not df_cv.empty:
                    my_tasks_cv = df_cv[df_cv['NguoiPhuTrach'].apply(lambda x: has_name_access(curr_name, x))]
                    if not my_tasks_cv.empty:
                        opts = [f"{r['TenViec']} ({r['Deadline']})" for i, r in my_tasks_cv.iterrows()]
                        sel = st.selectbox("Chọn việc:", opts)
                        if st.button("CHUYỂN SANG CHECKLIST"):
                            with st.spinner("Đang chuyển..."):
                                t_name = sel.split(" (")[0]; row = my_tasks_cv[my_tasks_cv['TenViec'] == t_name].iloc[0]
                                try: dl = row['Deadline'].split(" ")[1]
                                except: dl = today.strftime("%d/%m/%Y")
                                update_wks_canhan("append", [curr_name, t_name, dl, "FALSE", "Từ hệ thống chung"])
                                st.success("Xong!"); st.rerun()

    if "📋 CÔNG VIỆC" in tab_dict:
        with tab_dict["📋 CÔNG VIỆC"]:
            st.caption("QUẢN LÝ TIẾN ĐỘ DỰ ÁN TOÀN PHÒNG.")
            with st.expander("➕ TẠO ĐẦU VIỆC MỚI", expanded=False):
                c1, c2 = st.columns(2)
                tv_ten = c1.text_input("TÊN ĐẦU VIỆC"); tv_duan = c1.selectbox("DỰ ÁN", list_duan)
                now_vn = get_vn_time()
                tv_time = c1.time_input("GIỜ DEADLINE", value=now_vn.time()); tv_date = c1.date_input("NGÀY DEADLINE", value=now_vn.date(), format="DD/MM/YYYY")
                tv_nguoi = c2.multiselect("BTV THỰC HIỆN", list_nv); tv_ghichu = c2.text_area("YÊU CẦU", height=100)
                ct1, ct2 = st.columns([2,1])
                tk_gui = ct1.selectbox("GỬI TỪ GMAIL:", range(10), format_func=lambda x: f"TK {x}")
                ct2.markdown(f'<br><a href="https://mail.google.com/mail/u/{tk_gui}" target="_blank">Check Mail</a>', unsafe_allow_html=True)
                opt_nv = st.checkbox("Gửi Email cho BTV", True)
                
                if st.button("💾 LƯU & GỬI EMAIL"):
                    dl_fmt = f"{tv_time.strftime('%H:%M:%S')} {tv_date.strftime('%d/%m/%Y')}"
                    tv_nguoi_str = ", ".join(tv_nguoi)
                    
                    AI_ENGINE["executor"].submit(background_save_task, tv_ten, tv_duan, dl_fmt, tv_nguoi_str, tv_ghichu, curr_name)
                    
                    st.success("✅ Đã tạo thành công! (Dữ liệu đang được ghi ngầm)")
                    if opt_nv and tv_nguoi:
                        mails = df_users[df_users['HoTen'].isin(tv_nguoi)]['Email'].tolist()
                        mails = [m for m in mails if str(m).strip()]
                        if mails: 
                            st.markdown(f'<a href="https://mail.google.com/mail/u/{tk_gui}/?view=cm&fs=1&to={",".join(mails)}&su={urllib.parse.quote(tv_ten)}&body={urllib.parse.quote(tv_ghichu)}" target="_blank">📧 MỞ GMAIL ĐỂ GỬI BTV NGAY</a>', unsafe_allow_html=True)
                    
                    load_du_lieu_app.clear()

            st.divider()
            da_filter = st.selectbox("LỌC DỰ ÁN:", ["-- TẤT CẢ --"]+list_duan)
            if not df_cv.empty:
                df_display = df_cv.copy()
                if da_filter != "-- TẤT CẢ --": df_display = df_display[df_display['DuAn']==da_filter]
                edits = {f"{r['TenViec']} ({i+2})": {"id": i, "lv": check_quyen(curr_name, role, r, df_duan)} for i, r in df_display.iterrows() if check_quyen(curr_name, role, r, df_duan)>0}
                if edits:
                    with st.expander("🛠️ CẬP NHẬT TRẠNG THÁI", expanded=True):
                        s_task = st.selectbox("CHỌN ĐẦU VIỆC:", list(edits.keys()))
                        if s_task:
                            row_idx = edits[s_task]['id']; lv = edits[s_task]['lv']; r_dat = df_display.iloc[row_idx]
                            dis = (lv == 1)
                            with st.form("f_edit_cv"):
                                ce1, ce2 = st.columns(2)
                                e_ten = ce1.text_input("TÊN VIỆC", r_dat['TenViec'], disabled=dis)
                                e_ng = ce1.text_input("BTV THỰC HIỆN", r_dat['NguoiPhuTrach'], disabled=dis)
                                e_lk = ce1.text_input("LINK SẢN PHẨM", r_dat.get('LinkBai',''))
                                e_dl = ce2.text_input("DEADLINE", r_dat.get('Deadline',''), disabled=dis)
                                e_st = ce2.selectbox("TRẠNG THÁI", OPTS_TRANG_THAI_VIEC, index=OPTS_TRANG_THAI_VIEC.index(r_dat.get('TrangThai','Đã giao')) if r_dat.get('TrangThai') in OPTS_TRANG_THAI_VIEC else 0)
                                e_nt = ce2.text_area("GHI CHÚ", r_dat.get('GhiChu',''))
                                
                                if st.form_submit_button("CẬP NHẬT"):
                                    rn = int(r_dat.get('_sheet_row', 0) or 0)
                                    if rn:
                                        AI_ENGINE["executor"].submit(background_update_task, rn, e_ten, e_dl, e_ng, e_st, e_lk, e_nt)
                                        st.success("✅ Đã ghi nhận cập nhật!")
                                        time.sleep(0.5)
                                        load_du_lieu_app.clear()
                                        st.rerun()
                st.dataframe(df_display.drop(columns=['NguoiTao'], errors='ignore').rename(columns=VN_COLS_VIEC), use_container_width=True, hide_index=True)

    if "🗂️ DỰ ÁN" in tab_dict:
        with tab_dict["🗂️ DỰ ÁN"]:
            if role == 'LanhDao':
                with st.form("new_da"):
                    d_n = st.text_input("TÊN DỰ ÁN"); d_m = st.text_area("MÔ TẢ"); d_l = st.multiselect("PHỤ TRÁCH", list_nv)
                    if st.form_submit_button("TẠO DỰ ÁN"): 
                        with st.spinner("Đang tạo..."):
                            sh_main = ket_noi_sheet(SHEET_MAIN)
                            sh_main.worksheet("DuAn").append_row([d_n, d_m, "Đang chạy", ",".join(d_l)])
                            load_du_lieu_app.clear()
                            st.success("Xong!"); st.rerun()
            st.dataframe(df_duan.rename(columns=VN_COLS_DUAN), use_container_width=True)

    if "📅 LỊCH" in tab_dict:
        with tab_dict["📅 LỊCH"]:
            st.header("📅 LỊCH LÀM VIỆC & DEADLINE")
            if not df_cv.empty:
                task_list = []
                for i, r in df_cv.iterrows():
                    try:
                        dl_str = r['Deadline']; dl_dt = datetime.strptime(dl_str, "%H:%M:%S %d/%m/%Y")
                        start_dt = dl_dt - timedelta(days=2) 
                        if role not in {'LanhDao', 'Admin'} and not has_name_access(curr_name, r['NguoiPhuTrach']): continue
                        task_list.append({"Task": r['TenViec'], "Start": start_dt, "Finish": dl_dt, "Assignee": r['NguoiPhuTrach'], "Status": r['TrangThai'], "Project": r['DuAn']})
                    except: continue
                if task_list:
                    df_gantt = pd.DataFrame(task_list)
                    fig = px.timeline(df_gantt, x_start="Start", x_end="Finish", y="Assignee", color="Status", hover_data=["Task", "Project"], title="TIMELINE CÔNG VIỆC (DỰ KIẾN)", color_discrete_sequence=px.colors.qualitative.Pastel)
                    fig.update_yaxes(autorange="reversed")
                    st.plotly_chart(fig, use_container_width=True)
                    st.divider()
                    st.dataframe(df_gantt[['Task', 'Finish', 'Assignee', 'Status']], use_container_width=True)

    if "📧 EMAIL" in tab_dict:
        with tab_dict["📧 EMAIL"]:
            tk = st.selectbox("TK GỬI:", range(10), format_func=lambda x:f"TK {x}")
            to = st.multiselect("ĐẾN:", df_users['Email'].tolist())
            sub = st.text_input("TIÊU ĐỀ"); bod = st.text_area("Nội dung")
            if st.button("GỬI EMAIL"): st.markdown(f'<script>window.open("https://mail.google.com/mail/u/{tk}/?view=cm&fs=1&to={",".join(to)}&su={urllib.parse.quote(sub)}&body={urllib.parse.quote(bod)}", "_blank");</script>', unsafe_allow_html=True)

    if "📊 DASHBOARD" in tab_dict:
        with tab_dict["📊 DASHBOARD"]:
            st.header("📊 DASHBOARD TỔNG QUAN")
            if not df_cv.empty:
                col1, col2 = st.columns(2)
                with col1:
                    status_counts = df_cv['TrangThai'].value_counts().reset_index(); status_counts.columns = ['Trạng thái', 'Số lượng']
                    fig_pie = px.pie(status_counts, values='Số lượng', names='Trạng thái', title='TỶ LỆ TRẠNG THÁI CÔNG VIỆC', hole=0.4); st.plotly_chart(fig_pie, use_container_width=True)
                with col2:
                    all_staff = []; [all_staff.extend([n.strip() for n in s.split(',')]) for s in df_cv['NguoiPhuTrach']]
                    staff_counts = pd.Series(all_staff).value_counts().reset_index(); staff_counts.columns = ['BTV', 'Số việc']
                    fig_bar = px.bar(staff_counts, x='BTV', y='Số việc', title='NĂNG SUẤT NHÂN SỰ', color='BTV'); st.plotly_chart(fig_bar, use_container_width=True)
                    
    if "📜 NHẬT KÝ" in tab_dict:
        with tab_dict["📜 NHẬT KÝ"]:
            if not df_log.empty: st.dataframe(df_log.iloc[::-1].rename(columns=VN_COLS_LOG), use_container_width=True)
# =========================================================================
# =========================================================================
    # TAB: TODAY IN 2 (GIAO DIỆN CHUẨN VỎ TRỰC SỐ)
    # =========================================================================
    if "📺 TODAY IN 2" in tab_dict:
        with tab_dict["📺 TODAY IN 2"]:
            # --- HÀM TÌM NHÂN SỰ ĐẶC THÙ CHO BẢN TIN (TÌM CHỮ BT1, BT2) ---
            def get_today_in_2_bt_from_df(df, target_date_obj, list_nv):
                res_tcsx, res_bt1, res_bt2 = "", "", ""
                if df is None or df.empty: return res_tcsx, res_bt1, res_bt2
                d = target_date_obj.day
                m = target_date_obj.month
                y = target_date_obj.year
                target_col, header_row = -1, -1
                
                # Tìm cột ngày
                for r in range(len(df)):
                    for c in range(len(df.columns)):
                        val = str(df.iloc[r, c]).strip().lower()
                        if f"{d:02d}/{m:02d}/{y}" in val or f"{d}/{m}/{y}" in val or f"{y}-{m:02d}-{d:02d}" in val:
                            target_col = c; header_row = r; break
                    if target_col != -1: break
                
                if target_col == -1:
                    for r in reversed(range(len(df))):
                        for c in range(len(df.columns)):
                            val = str(df.iloc[r, c]).strip().lower()
                            if len(val) < 30:
                                tokens = re.split(r'[\s\n]+', val)
                                if f"{d:02d}/{m:02d}" in tokens or f"{d}/{m}" in tokens:
                                    target_col = c; header_row = r; break
                        if target_col != -1: break
                
                if target_col != -1:
                    # Bắt đầu dò xuống các dòng tên nhân sự
                    for r in range(header_row + 1, min(header_row + 200, len(df))):
                        val = str(df.iloc[r, target_col]).lower().strip()
                        if not val or val == 'nan': continue
                        
                        name = ""
                        for c in range(min(5, len(df.columns))):
                            n = str(df.iloc[r, c]).strip()
                            if n and n.lower() != 'nan' and not n.isdigit() and len(n) > 2 and "stt" not in n.lower() and "tên" not in n.lower():
                                name = n; break
                        
                        if name:
                            matched = match_nv(name, list_nv)
                            if matched:
                                # Nhận diện chính xác chữ TCSX, BT1, BT2
                                if "tcsx" in val: res_tcsx = matched
                                elif "bt1" in val or "bt 1" in val: res_bt1 = matched
                                elif "bt2" in val or "bt 2" in val: res_bt2 = matched
                return res_tcsx, res_bt1, res_bt2

            @st.cache_data(ttl=120, show_spinner=False)
            def fetch_today_in_2(date_str):
                try:
                    client = get_gspread_client_cached()
                    if not client: return False, [], None
                    sh_t2 = client.open_by_key("1B1i5H0mfAwFiN6oPxUd6uiJxWW_PjGdhkPb7wbvzh9Q")
                    wks = sh_t2.worksheet(date_str)
                    return True, wks.get_all_values(), wks.id
                except Exception: return False, [], None

            c_nav1, c_nav2 = st.columns([1, 4])
            with c_nav1:
                target_date_t2 = st.date_input("📅 CHỌN NGÀY LÀM VIỆC:", value=get_vn_time().date(), format="DD/MM/YYYY", key="date_t2")
                date_str_t2 = target_date_t2.strftime("%d/%m/%Y")
                
            with c_nav2:
                c_title, c_reload = st.columns([3.5, 1.5])
                c_title.header(f"📰 BẢN TIN TODAY IN 2: {date_str_t2}")
                if c_reload.button("🔄 Làm mới dữ liệu", use_container_width=True, key="reload_t2"):
                    fetch_today_in_2.clear()
                    st.cache_data.clear()
                    st.rerun()

            # --- KIỂM TRA & HIỂN THỊ DỮ LIỆU ---
            tab_exists, raw_data_t2, wks_id = fetch_today_in_2(date_str_t2)
            safe_list_nv = list_nv if 'list_nv' in locals() else []
            
            if not tab_exists:
                st.warning(f"ChƯa có Vỏ bản tin Today in 2 cho ngày {date_str_t2}.")
                with st.container(border=True):
                    st.markdown("#### KHỞI TẠO VỎ MỚI")
                    st.caption("Hệ thống sẽ tự động quét Lịch phân công LĐP, TCSX, BT1, BT2 để điền tên.")
                    if st.button("🚀 TẠO VỎ BẢN TIN MỚI", type="primary"):
                        with st.spinner("⏳ Đang quét Lịch phân công và khởi tạo Vỏ mới..."):
                            try:
                                # 1. Auto-connect Lịch LĐP & BTV/TCSX
                                dfs = fetch_and_parse_schedules(LINK_LICH_LDP, LINK_LICH_BTV_TCSX)
                                auto_ldp = get_ldp_from_df(dfs.get("LDP"), target_date_t2, safe_list_nv)
                                auto_tcsx, auto_bt1, auto_bt2 = get_today_in_2_bt_from_df(dfs.get("BTV"), target_date_t2, safe_list_nv)
                                
                                client = get_gspread_client_cached()
                                if not client:
                                    st.error("❌ Mất kết nối tới Hệ thống. Vui lòng tải lại trang.")
                                    st.stop()
                                    
                                sh_t2 = client.open_by_key("1B1i5H0mfAwFiN6oPxUd6uiJxWW_PjGdhkPb7wbvzh9Q")

                                # 2. Tạo tab mới (BẮT BUỘC index=0 để chèn lên đầu cùng bên trái)
                                new_wks = sh_t2.add_worksheet(title=date_str_t2, rows=100, cols=8, index=0)
                                
                                # 3. Format 8 Cột Mới Nhất
                                header_roles = ['Lãnh đạo Ban', 'Lãnh đạo phòng', 'TCSX', 'BT1/MC', 'BT2', 'Hỗ trợ', 'Người hiệu đính', 'Người thẩm định']
                                
                                def_roles = ["--"] * 8
                                def_roles[0] = match_nv(get_lanh_dao_ban(target_date_t2), safe_list_nv) or "--"
                                def_roles[1] = auto_ldp if auto_ldp else "--"
                                def_roles[2] = auto_tcsx if auto_tcsx else "--"
                                def_roles[3] = auto_bt1 if auto_bt1 else "--"
                                def_roles[4] = auto_bt2 if auto_bt2 else "--"

                                header_content = ['ĐẦU TIN', 'NGƯỜI THỰC HIỆN', 'NỘI DUNG\n(Tiếng Việt)', 'BẢN DỊCH\n(English)', 'TCSX', 'LĐP', 'PROOFREAD', 'Caption MXH']
                                row_intro = ["Intro", "", "", "", "", "", "", ""]
                                row_outro = ["Outro", "", "", "", "", "", "", ""]
                                
                                new_wks.update('A1:H5', [header_roles, def_roles, header_content, row_intro, row_outro])
                                
                                # Căn chỉnh chiều rộng cột cho đẹp
                                col_widths = [150, 150, 350, 350, 150, 150, 200, 200]
                                reqs = []
                                for idx_c, w in enumerate(col_widths):
                                    reqs.append({"updateDimensionProperties": {"range": {"sheetId": new_wks.id, "dimension": "COLUMNS", "startIndex": idx_c, "endIndex": idx_c+1}, "properties": {"pixelSize": w}, "fields": "pixelSize"}})

                                # Định dạng in đậm & bôi màu header
                                reqs.extend([
                                    {
                                        "repeatCell": {
                                            "range": {"sheetId": new_wks.id, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 8},
                                            "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontFamily": "Times New Roman"}, "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "backgroundColor": {"red": 0.85, "green": 0.92, "blue": 0.98}}},
                                            "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,backgroundColor)"
                                        }
                                    },
                                    {
                                        "repeatCell": {
                                            "range": {"sheetId": new_wks.id, "startRowIndex": 2, "endRowIndex": 3, "startColumnIndex": 0, "endColumnIndex": 8},
                                            "cell": {"userEnteredFormat": {"textFormat": {"bold": True, "fontFamily": "Times New Roman"}, "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP", "backgroundColor": {"red": 0.9, "green": 0.9, "blue": 0.9}}},
                                            "fields": "userEnteredFormat(textFormat,horizontalAlignment,verticalAlignment,wrapStrategy,backgroundColor)"
                                        }
                                    }
                                ])
                                sh_t2.batch_update({"requests": reqs})
                                
                                st.success(f"✅ Đã tạo thành công Vỏ bản tin {date_str_t2} & Lấy nhân sự chuẩn!")
                                time.sleep(1)
                                try: fetch_today_in_2.clear()
                                except: pass
                                st.cache_data.clear()
                                st.rerun()
                                
                            except Exception as e:
                                st.error(f"Lỗi khi tạo sheet: {e}")
            else:
                # ================= GIAO DIỆN CHÍNH KHI ĐÃ CÓ BẢNG =================
                roster_data = ["--"] * 8
                content_start_idx = -1
                header_cols = []
                
                # Quét Sheet để tìm thông tin
                for i, row in enumerate(raw_data_t2):
                    if "Lãnh đạo Ban" in row or "Lãnh đạo phòng" in row:
                        try:
                            pulled = raw_data_t2[i+1]
                            # Nếu cell trống, gán "--"
                            roster_data = [(val.strip() if val.strip() else "--") for val in (pulled + [""] * 8)[:8]]
                        except: pass
                    if "ĐẦU TIN" in row and "NGƯỜI THỰC HIỆN" in row:
                        content_start_idx = i
                        header_cols = row
                
                # --- KHU VỰC THÔNG TIN KÍP TRỰC BẢN TIN (THIẾT KẾ GIỐNG VỎ TRỰC SỐ) ---
                with st.expander("👥 THÔNG TIN KÍP TRỰC BẢN TIN", expanded=False):
                    labels = ['Lãnh đạo Ban', 'Lãnh đạo phòng', 'TCSX', 'BT1/MC', 'BT2', 'Hỗ trợ', 'Người hiệu đính', 'Người thẩm định']
                    
                    # Dòng 1: 4 Vị trí đầu
                    c1, c2, c3, c4 = st.columns(4)
                    cols_row1 = [c1, c2, c3, c4]
                    for i in range(4):
                        val = roster_data[i]
                        opts = ["--"] + safe_list_nv
                        if val not in opts: opts.append(val)
                        cols_row1[i].selectbox(labels[i], opts, index=opts.index(val), key=f"k_{i}_{date_str_t2}")
                    
                    st.write("---")
                    # Dòng 2: 4 Vị trí sau
                    c5, c6, c7, c8 = st.columns(4)
                    cols_row2 = [c5, c6, c7, c8]
                    for i in range(4, 8):
                        val = roster_data[i]
                        opts = ["--"] + safe_list_nv
                        if val not in opts: opts.append(val)
                        cols_row2[i-4].selectbox(labels[i], opts, index=opts.index(val), key=f"k_{i}_{date_str_t2}")

                # --- LẤY DANH SÁCH BÀI VIẾT TỪ GOOGLE SHEET ---
                if content_start_idx != -1:
                    list_tin_bai = []
                    for r_idx in range(content_start_idx + 1, len(raw_data_t2)):
                        if any(raw_data_t2[r_idx]):
                            row_dict = {header_cols[c]: (raw_data_t2[r_idx][c] if c < len(raw_data_t2[r_idx]) else "") for c in range(len(header_cols))}
                            row_dict["_row_idx"] = r_idx
                            list_tin_bai.append(row_dict)

                    # --- FORM THÊM TIN MỚI (LÔI RA NGOÀI ĐỂ RÕ RÀNG NHẤT) ---
                    st.markdown("#### ➕ THÊM TIN MỚI VÀO BẢN TIN")
                    with st.form("form_add_tin_t2", clear_on_submit=True):
                        c_new1, c_new2 = st.columns([3, 1])
                        new_dau_tin = c_new1.text_input("Tên tin (Đầu tin)", placeholder="VD: Khai mạc sự kiện X...")
                        new_btv = c_new2.selectbox("Người thực hiện", ["--"] + safe_list_nv)
                        
                        c_new_v, c_new_e = st.columns(2)
                        new_viet = c_new_v.text_area("Nội dung (Tiếng Việt)", height=150)
                        new_anh = c_new_e.text_area("Bản dịch thô (Tiếng Anh)", height=150)
                        
                        if st.form_submit_button("🚀 THÊM VÀO KỊCH BẢN (CHÈN TRƯỚC OUTRO)", type="primary"):
                            if not new_dau_tin:
                                st.warning("Vui lòng nhập Tên đầu tin!")
                            else:
                                with st.spinner("Đang lưu tin mới..."):
                                    client = get_gspread_client_cached()
                                    wks = client.open_by_key("1B1i5H0mfAwFiN6oPxUd6uiJxWW_PjGdhkPb7wbvzh9Q").worksheet(date_str_t2)
                                    
                                    # Xác định vị trí lưu: Lưu ngay TRƯỚC dòng Outro
                                    outro_idx = len(raw_data_t2)
                                    for r in reversed(raw_data_t2):
                                        if "Outro" in str(r).strip():
                                            break
                                        outro_idx -= 1
                                        
                                    btv_clean = new_btv if new_btv != "--" else ""
                                    row_to_add = [new_dau_tin, btv_clean, new_viet, new_anh, "", "", "", ""]
                                    wks.insert_row(row_to_add, index=outro_idx)
                                    
                                    st.success("Đã thêm thành công!")
                                    time.sleep(1)
                                    try: fetch_today_in_2.clear()
                                    except: pass
                                    st.cache_data.clear()
                                    st.rerun()

                    st.divider()

                    # --- GIAO DIỆN DANH SÁCH BÀI VÀ DUYỆT BÀI ---
                    col_list, col_detail = st.columns([1.2, 2.8])
                    
                    with col_list:
                        st.markdown("#### 📑 DANH SÁCH TIN BÀI")
                        if "selected_t2_idx" not in st.session_state:
                            st.session_state["selected_t2_idx"] = list_tin_bai[0]["_row_idx"]

                        st.markdown('<div class="post-list-container" style="max-height: 800px; overflow-y: auto;">', unsafe_allow_html=True)
                        for item in list_tin_bai:
                            dau_tin = item.get("ĐẦU TIN", "Tin bài")
                            nguoi_lam = item.get("NGƯỜI THỰC HIỆN", "")
                            
                            is_proofread = len(item.get("PROOFREAD", "").strip()) > 5
                            is_tcsx_cmt = len(item.get("TCSX", "").strip()) > 5 or len(item.get("LĐP", "").strip()) > 5
                            
                            card_cls = "post-card-row approved" if is_proofread else ("post-card-row urgent" if is_tcsx_cmt else "post-card-row")
                            if st.session_state["selected_t2_idx"] == item["_row_idx"]: card_cls += " selected-item"
                                
                            with st.container():
                                st.markdown(
                                    f'<div class="{card_cls}" style="margin-bottom: 5px;">'
                                    f'<div><b>{dau_tin}</b></div>'
                                    f'<div style="color:gray; font-size: 12px; margin-top:2px;">👤 BTV: {nguoi_lam if nguoi_lam else "--"}</div>'
                                    f'</div>', 
                                    unsafe_allow_html=True
                                )
                                if st.button("Mở / Sửa 👉", key=f"btn_nav_{item['_row_idx']}", use_container_width=True):
                                    st.session_state["selected_t2_idx"] = item["_row_idx"]
                                    st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)

                    with col_detail:
                        selected_item = next((x for x in list_tin_bai if x["_row_idx"] == st.session_state["selected_t2_idx"]), None)
                        if selected_item:
                            st.markdown(f"#### 📖 {selected_item.get('ĐẦU TIN', '')}")
                            st.caption(f"👤 Thực hiện: {selected_item.get('NGƯỜI THỰC HIỆN', 'Chưa phân công')}")
                            
                            text_vn = selected_item.get("NỘI DUNG\n(Tiếng Việt)", selected_item.get("NỘI DUNG\n(kèm link duyệt)", ""))
                            text_en = selected_item.get("BẢN DỊCH\n(English)", selected_item.get("English/TO PROOFREAD", ""))
                            
                            c_txt1, c_txt2 = st.columns(2)
                            c_txt1.markdown("**🇻🇳 TIẾNG VIỆT (Kèm Link):**")
                            e_vn = c_txt1.text_area("Chỉnh sửa nội dung Việt", value=text_vn, height=450, key=f"e_vn_{selected_item['_row_idx']}", label_visibility="collapsed")
                            
                            c_txt2.markdown("**🇬🇧 BẢN DỊCH THÔ (English):**")
                            e_en = c_txt2.text_area("Chỉnh sửa bản dịch", value=text_en, height=450, key=f"e_en_{selected_item['_row_idx']}", label_visibility="collapsed")
                            
                            # Cảnh báo AI (Vẫn hoạt động tự động 100%)
                            text_to_scan = e_en if e_en else e_vn
                            if text_to_scan and len(text_to_scan.strip()) > 20:
                                st.markdown("🤖 **GỢI Ý AI (Tự động rà soát):**")
                                text_hash = hashlib.md5(text_to_scan.encode('utf-8')).hexdigest()
                                cached_ans = AI_ENGINE["cache"].get(text_hash) or st.session_state.get(f"ai_res_{text_hash}")
                                
                                if cached_ans:
                                    if "an toàn" in cached_ans.lower() or "ít rủi ro" in cached_ans.lower():
                                        st.success(cached_ans)
                                    else:
                                        st.error(cached_ans)
                                else:
                                    st.caption("⏳ Hệ thống đang kiểm tra tự động...")
                                    queue_bg_scan(text_to_scan, "Đang xử lý")

                            st.markdown("---")
                            st.markdown("#### ✍️ GÓP Ý & CHỐT BẢN")
                            
                            c_cm1, c_cm2 = st.columns(2)
                            e_tcsx = c_cm1.text_area("Góp ý của TCSX:", value=selected_item.get("TCSX", ""), height=150)
                            e_ldp = c_cm2.text_area("Góp ý của LĐP:", value=selected_item.get("LĐP", ""), height=150)
                            
                            c_proof, c_cap = st.columns(2)
                            e_proof = c_proof.text_area("✅ BẢN CHỐT CUỐI (PROOFREAD):", value=selected_item.get("PROOFREAD", ""), height=200)
                            e_cap = c_cap.text_area("📝 Caption Đăng MXH:", value=selected_item.get("Caption MXH", selected_item.get("Caption", "")), height=200)
                            
                            if st.button("💾 LƯU THAY ĐỔI VÀO SHEET", type="primary", use_container_width=True):
                                with st.spinner("Đang lưu lên hệ thống..."):
                                    try:
                                        client = get_gspread_client_cached()
                                        wks_update = client.open_by_key("1B1i5H0mfAwFiN6oPxUd6uiJxWW_PjGdhkPb7wbvzh9Q").worksheet(date_str_t2)
                                        
                                        idx_nd = header_cols.index(next((h for h in header_cols if "NỘI DUNG" in h), header_cols[2])) + 1
                                        idx_eng = header_cols.index(next((h for h in header_cols if "English" in h or "BẢN DỊCH" in h), header_cols[3])) + 1
                                        idx_tcsx = header_cols.index("TCSX") + 1
                                        idx_ldp = header_cols.index("LĐP") + 1
                                        idx_proof = header_cols.index("PROOFREAD") + 1
                                        idx_cap = header_cols.index(next((h for h in header_cols if "Caption" in h), header_cols[-1])) + 1
                                        
                                        r = selected_item["_row_idx"] + 1
                                        cells_to_update = [
                                            gspread.Cell(r, idx_nd, e_vn),
                                            gspread.Cell(r, idx_eng, e_en),
                                            gspread.Cell(r, idx_tcsx, e_tcsx),
                                            gspread.Cell(r, idx_ldp, e_ldp),
                                            gspread.Cell(r, idx_proof, e_proof),
                                            gspread.Cell(r, idx_cap, e_cap)
                                        ]
                                        wks_update.update_cells(cells_to_update)
                                        
                                        st.success("Lưu thành công!")
                                        time.sleep(0.5)
                                        try: fetch_today_in_2.clear()
                                        except: pass
                                        st.cache_data.clear()
                                        st.rerun()
                                    except Exception as update_err:
                                        st.error(f"Lỗi khi lưu dữ liệu: {update_err}")
