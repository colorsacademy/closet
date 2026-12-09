import os
import random
import math
import colorsys
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
import requests
from PIL import Image, ImageStat, ImageFilter, ImageDraw

HAS_TORCH = False
try:
    import torch
    import torch.nn as nn
    from torchvision import models, transforms
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

# --------------------------------------------------
# 1. ページ設定 & 高コントラスト配色CSS（サイドバー内のカード・ボタンを白背景に統一）
# --------------------------------------------------
st.set_page_config(page_title="服選ビーカー", page_icon="👕", layout="wide")

st.markdown(
    """
    <style>
    /* =========================================
       1. メイン画面全体の背景と文字色を強制固定
       ========================================= */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background-color: #f4f7fc !important;
        color: #0f172a !important;
    }

    section.main p,
    section.main span,
    section.main label,
    section.main div,
    section.main li,
    section.main h1,
    section.main h2,
    section.main h3,
    section.main h4 {
        color: #0f172a !important;
    }
    section.main [data-testid="stCaptionContainer"] p {
        color: #475569 !important;
    }

    /* メイン画面のテキスト入力欄 */
    section.main input[type="text"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 8px !important;
    }
    section.main input[type="text"]::placeholder {
        color: #64748b !important;
        opacity: 1 !important;
    }

    /* メイン画面のセレクトボックス */
    section.main div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1.5px solid #94a3b8 !important;
    }
    section.main div[data-baseweb="select"] span,
    section.main div[data-baseweb="select"] div {
        color: #0f172a !important;
    }
    section.main div[data-baseweb="select"] svg {
        color: #0f172a !important;
        fill: #0f172a !important;
    }

    /* ドロップダウン選択肢メニュー（白背景 × 黒文字） */
    ul[role="listbox"],
    div[data-baseweb="popover"] ul {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
    }
    ul[role="listbox"] li,
    div[data-baseweb="popover"] li {
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
    ul[role="listbox"] li:hover,
    div[data-baseweb="popover"] li:hover,
    ul[role="listbox"] li[aria-selected="true"] {
        background-color: #eff6ff !important;
        color: #1d4ed8 !important;
    }

    /* メイン画面のExpander */
    section.main details,
    section.main [data-testid="stExpander"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        padding: 4px 10px !important;
    }
    section.main details summary,
    section.main details summary span,
    section.main details summary p {
        color: #0f172a !important;
        font-weight: 700 !important;
    }

    /* メイン画面のサブボタン */
    section.main div.stButton > button:not([kind="primary"]) {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
    section.main div.stButton > button:not([kind="primary"]):hover {
        background-color: #f1f5f9 !important;
        border-color: #94a3b8 !important;
    }

    /* 無効化ボタン */
    section.main div.stButton > button:disabled {
        background-color: #e2e8f0 !important;
        color: #475569 !important;
        border: 1px solid #cbd5e1 !important;
        opacity: 1 !important;
    }
    section.main div.stButton > button:disabled p {
        color: #475569 !important;
    }

    /* プライマリボタン */
    div.stButton > button[kind="primary"] {
        background-color: #1d4ed8 !important;
        border: 1px solid #1d4ed8 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.6rem 1rem !important;
    }
    div.stButton > button[kind="primary"] p,
    div.stButton > button[kind="primary"] span {
        color: #ffffff !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #1e40af !important;
    }

    /* 通知アラート */
    div[data-testid="stAlert"] {
        background-color: #eff6ff !important;
        border: 1px solid #bfdbfe !important;
        border-radius: 10px !important;
    }
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] div {
        color: #1e293b !important;
    }

    /* =========================================
       2. 左サイドバー（紺色ベース上に、白いカード・白い入力欄を統一配置）
       ========================================= */
    html body section[data-testid="stSidebar"] {
        background-color: #1e2d4a !important;
    }
    /* サイドバー直下のラベル・見出しは白文字 */
    html body section[data-testid="stSidebar"] > div p,
    html body section[data-testid="stSidebar"] > div label,
    html body section[data-testid="stSidebar"] h1,
    html body section[data-testid="stSidebar"] h2,
    html body section[data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }
    html body section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #cbd5e1 !important;
    }

    /* サイドバー内のセレクトボックス（白背景 × 濃い黒紺文字・矢印） */
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] div,
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] input {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        font-weight: 600 !important;
    }
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] svg,
    html body section[data-testid="stSidebar"] div[data-baseweb="select"] path {
        color: #0f172a !important;
        fill: #0f172a !important;
    }

    /* ★ サイドバー内のExpander（「気温・天気を手動で微調整する」）を白背景 × 濃い文字に ★ */
    html body section[data-testid="stSidebar"] [data-testid="stExpander"],
    html body section[data-testid="stSidebar"] details,
    html body section[data-testid="stSidebar"] details > summary,
    html body section[data-testid="stSidebar"] details > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
    }
    html body section[data-testid="stSidebar"] [data-testid="stExpander"] {
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
    }
    html body section[data-testid="stSidebar"] details p,
    html body section[data-testid="stSidebar"] details span,
    html body section[data-testid="stSidebar"] details label,
    html body section[data-testid="stSidebar"] details div {
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    html body section[data-testid="stSidebar"] details > summary:hover {
        background-color: #f1f5f9 !important;
    }
    html body section[data-testid="stSidebar"] details svg,
    html body section[data-testid="stSidebar"] details path {
        color: #0f172a !important;
        fill: #0f172a !important;
    }

    /* ★ サイドバー内のボタン（「クローゼットを空にする」）を白背景 × 濃い文字に ★ */
    html body section[data-testid="stSidebar"] div.stButton > button {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
    html body section[data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #f1f5f9 !important;
    }
    html body section[data-testid="stSidebar"] div.stButton > button p {
        color: #0f172a !important;
        font-weight: 700 !important;
    }

    /* ★ サイドバー内の天気カードを白背景（#ffffff）× 濃い文字に統一 ★ */
    .weather-box {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 10px;
        margin-bottom: 14px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.18);
    }
    .weather-box div,
    .weather-box span {
        color: #0f172a !important;
    }
    .weather-box .api-tag {
        font-size: 12px;
        font-weight: 700;
        color: #1d4ed8 !important;
    }
    .weather-box .temp-max {
        color: #dc2626 !important;
        font-weight: 800;
        font-size: 18px;
    }
    .weather-box .temp-min {
        color: #2563eb !important;
        font-weight: 800;
        font-size: 18px;
    }

    /* =========================================
       3. セクション見出し・結果カード・ランキング行
       ========================================= */
    .section-heading {
        background-color: transparent !important;
        color: #0f172a !important;
        font-weight: 800;
        font-size: 20px;
        padding: 4px 0 8px 12px;
        border-left: 5px solid #1d4ed8;
        border-bottom: 2px solid #cbd5e1;
        margin-bottom: 14px;
        letter-spacing: 0.02em;
    }
    .section-heading .step-num {
        color: #1d4ed8 !important;
        font-weight: 900;
        margin-right: 4px;
    }
    .result-banner {
        background-color: #1e2d4a;
        color: #ffffff !important;
        padding: 10px 16px;
        border-radius: 10px 10px 0 0;
        font-weight: 700;
        font-size: 15px;
    }
    .result-body {
        background-color: #ffffff;
        border: 1.5px solid #cbd5e1;
        border-top: none;
        border-radius: 0 0 10px 10px;
        padding: 18px;
        text-align: center;
        margin-bottom: 14px;
    }
    .result-body .outfit-title {
        font-size: 20px;
        font-weight: 800;
        color: #0f172a !important;
    }
    .result-body .score-badge {
        color: #1d4ed8 !important;
        font-size: 28px;
        font-weight: 800;
        margin: 6px 0;
    }
    .result-body .score-sub {
        font-size: 13px;
        color: #475569 !important;
        font-weight: 600;
    }
    .rank-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 9px 14px;
        border-radius: 8px;
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        margin-bottom: 6px;
        font-size: 14px;
    }
    .rank-row .rank-text {
        color: #0f172a !important;
    }
    .rank-row .rank-score {
        font-weight: 700;
        color: #1d4ed8 !important;
    }
    .rank-num {
        display: inline-block;
        width: 22px;
        height: 22px;
        line-height: 22px;
        text-align: center;
        border-radius: 50%;
        background-color: #1d4ed8;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 12px;
        margin-right: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# セッション中のみ保持（タブを閉じたり再読み込みしたらリセットされる）
if "tops_list" not in st.session_state:
    st.session_state.tops_list = []
if "bottoms_list" not in st.session_state:
    st.session_state.bottoms_list = []

TOP_KEYWORDS = [
    "tシャツ", "ロンt", "半袖tシャツ", "長袖ロンt", "ロングスリーブtシャツ", "ポロシャツ", "ヘンリーネック", "ラグラン",
    "シャツ", "ワイシャツ", "パーカー", "ニット", "スウェット", "ジャケット", "スーツ", "コート", "ダウン",
    "ベスト", "カーディガン", "ブルゾン", "アウター", "インナー", "タンクトップ", "トレーナー", "ジャージ",
    "セーター", "上着", "羽織り", "ヒートテック",
    "レギュラーカラーシャツ", "バンドカラーシャツ", "オープンカラーシャツ", "ブラウス"
]

BOTTOM_KEYWORDS = [
    "ストレートパンツ", "テーパードパンツ", "ワイドパンツ", "スキニーパンツ", "スキニー", "フレアパンツ",
    "チノパンツ", "チノパン", "スラックス", "カーゴパンツ", "ジョガーパンツ", "ロングパンツ",
    "ショートパンツ", "ハーフパンツ", "パンツ", "デニム", "ジーンズ", "ズボン", "ボトムス", "短パン", "ショーパン", "スウェットパンツ",
    "タイトスカート", "プリーツスカート", "フレアスカート", "ロングスカート", "スカート"
]

EXPLICIT_NG_WORDS = [
    "食パン", "食パンマン", "メロンパン", "カレーパン", "アンパン", "カニ味噌", "味噌", "みそ",
    "たまねぎ", "玉ねぎ", "わかめ", "ワカメ", "りんご", "みかん", "肉", "魚", "ご飯", "パン食",
    "車", "犬", "猫", "毒", "ゴミ", "甲冑", "鎧", "兜", "刀", "剣"
]

PREFECTURES = {
    "北海道": (43.0642, 141.3469), "青森県": (40.8244, 140.7400), "岩手県": (39.7036, 141.1527),
    "宮城県": (38.2682, 140.8719), "秋田県": (39.7186, 140.1024), "山形県": (38.2404, 140.3633),
    "福島県": (37.7503, 140.4676), "茨城県": (36.3418, 140.4468), "栃木県": (36.5658, 139.8836),
    "群馬県": (36.3911, 139.0608), "埼玉県": (35.8570, 139.6489), "千葉県": (35.6051, 140.1233),
    "東京都": (35.6895, 139.6917), "神奈川県": (35.4478, 139.6425), "新潟県": (37.9026, 139.0232),
    "富山県": (36.6953, 137.2113), "石川県": (36.5947, 136.6256), "福井県": (36.0652, 136.2216),
    "山梨県": (35.6639, 138.5683), "長野県": (36.6513, 138.1810), "岐阜県": (35.3912, 136.7223),
    "静岡県": (34.9770, 138.3831), "愛知県": (35.1802, 136.9066), "三重県": (34.7303, 136.5086),
    "滋賀県": (35.0045, 135.8686), "京都府": (35.0211, 135.7556), "大阪府": (34.6863, 135.5200),
    "兵庫県": (34.6913, 135.1830), "奈良県": (34.6853, 135.8327), "和歌山県": (34.2260, 135.1675),
    "鳥取県": (35.5039, 134.2383), "島根県": (35.4723, 133.0505), "岡山県": (34.6618, 133.9350),
    "広島県": (34.3963, 132.4594), "山口県": (34.1858, 131.4714), "徳島県": (34.0657, 134.5594),
    "香川県": (34.3401, 134.0433), "愛媛県": (33.8417, 132.7661), "高知県": (33.5597, 133.5311),
    "福岡県": (33.6068, 130.4181), "佐賀県": (33.2494, 130.2988), "長崎県": (32.7448, 129.8737),
    "熊本県": (32.7898, 130.7417), "大分県": (33.2382, 131.6126), "宮崎県": (31.9111, 131.4239),
    "鹿児島県": (31.5602, 130.5581), "沖縄県": (26.2124, 127.6809)
}

# --- 天気自動取得 ---
@st.cache_data(ttl=3600, show_spinner=False)
def get_weather_by_city(lat, lon, date_str):
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&"
            f"daily=temperature_2m_max,temperature_2m_min,weather_code&"
            f"models=jma_seamless&timezone=Asia%2FTokyo&"
            f"start_date={date_str}&end_date={date_str}"
        )
        res = requests.get(url, timeout=3).json()
        if "daily" not in res or "temperature_2m_max" not in res["daily"]:
            url_fallback = (
                f"https://api.open-meteo.com/v1/forecast?"
                f"latitude={lat}&longitude={lon}&"
                f"daily=temperature_2m_max,temperature_2m_min,weather_code&"
                f"timezone=Asia%2FTokyo&start_date={date_str}&end_date={date_str}"
            )
            res = requests.get(url_fallback, timeout=3).json()

        max_t = round(res["daily"]["temperature_2m_max"][0])
        min_t = round(res["daily"]["temperature_2m_min"][0])
        code = res["daily"]["weather_code"][0]
        
        weather_str = "晴れ"
        if code in [1, 2, 3]:
            weather_str = "くもり"
        elif code in [51, 61, 63, 65, 80, 81, 82, 95]:
            weather_str = "雨"
        elif code in [71, 73, 75, 77, 85, 86]:
            weather_str = "雪"
            
        return max_t, min_t, weather_str
    except Exception:
        return 22, 12, "晴れ"

# --------------------------------------------------
# カメラ映像上に「明るく見えやすい服の輪郭緑線」を常時表示する処理
# --------------------------------------------------
def render_realtime_green_line_overlay():
    html_code = """
    <script>
    (function() {
        const parentDoc = window.parent.document;

        function attachGreenLineToCamera() {
            const camContainers = parentDoc.querySelectorAll('div[data-testid="stCameraInput"]');
            camContainers.forEach(container => {
                const video = container.querySelector('video');
                if (!video || video.dataset.greenLineAttached === "true") return;

                const wrapper = video.parentElement;
                if (!wrapper) return;

                video.dataset.greenLineAttached = "true";
                wrapper.style.position = "relative";

                const canvas = parentDoc.createElement('canvas');
                canvas.style.position = "absolute";
                canvas.style.top = "0";
                canvas.style.left = "0";
                canvas.style.width = "100%";
                canvas.style.height = "100%";
                canvas.style.pointerEvents = "none";
                canvas.style.zIndex = "9999";
                wrapper.appendChild(canvas);

                const ctx = canvas.getContext('2d');
                const procCanvas = parentDoc.createElement('canvas');
                const procCtx = procCanvas.getContext('2d', { willReadFrequently: true });
                const W = 64;
                const H = 48;
                procCanvas.width = W;
                procCanvas.height = H;

                let lastValidMask = null;

                function colorDist(r1, g1, b1, r2, g2, b2) {
                    return Math.sqrt((r1 - r2)**2 + (g1 - g2)**2 + (b1 - b2)**2);
                }

                function extractMainClothingMask(rawMask, w, h) {
                    const visited = new Uint8Array(w * h);
                    let bestComp = [];

                    for (let sy = Math.floor(h * 0.25); sy < Math.floor(h * 0.75); sy += 2) {
                        for (let sx = Math.floor(w * 0.28); sx < Math.floor(w * 0.72); sx += 2) {
                            const sIdx = sy * w + sx;
                            if (rawMask[sIdx] === 1 && visited[sIdx] === 0) {
                                const comp = [];
                                const stack = [[sx, sy]];
                                visited[sIdx] = 1;
                                let touchesOuterBorder = 0;

                                while (stack.length > 0) {
                                    const [cx, cy] = stack.pop();
                                    comp.push([cx, cy]);
                                    if (cx <= 2 || cx >= w - 3 || cy <= 2) {
                                        touchesOuterBorder++;
                                    }
                                    const dirs = [[-1,0],[1,0],[0,-1],[0,1]];
                                    for (const [dx, dy] of dirs) {
                                        const nx = cx + dx, ny = cy + dy;
                                        if (nx >= 2 && nx < w - 2 && ny >= 2 && ny < h - 2) {
                                            const nIdx = ny * w + nx;
                                            if (rawMask[nIdx] === 1 && visited[nIdx] === 0) {
                                                visited[nIdx] = 1;
                                                stack.push([nx, ny]);
                                            }
                                        }
                                    }
                                }
                                if (touchesOuterBorder < 16 && comp.length > bestComp.length) {
                                    bestComp = comp;
                                }
                            }
                        }
                    }

                    const cleanMask = new Uint8Array(w * h);
                    for (const [x, y] of bestComp) {
                        cleanMask[y * w + x] = 1;
                    }
                    return { mask: cleanMask, count: bestComp.length };
                }

                function smoothMask(src, w, h) {
                    const dil = new Uint8Array(w * h);
                    for (let y = 2; y < h - 2; y++) {
                        for (let x = 2; x < w - 2; x++) {
                            let any = 0;
                            for (let dy = -1; dy <= 1; dy++) {
                                for (let dx = -1; dx <= 1; dx++) {
                                    if (src[(y + dy) * w + (x + dx)] === 1) any = 1;
                                }
                            }
                            dil[y * w + x] = any;
                        }
                    }
                    const ero = new Uint8Array(w * h);
                    for (let y = 2; y < h - 2; y++) {
                        for (let x = 2; x < w - 2; x++) {
                            let all = 1;
                            for (let dy = -1; dy <= 1; dy++) {
                                for (let dx = -1; dx <= 1; dx++) {
                                    if (dil[(y + dy) * w + (x + dx)] === 0) all = 0;
                                }
                            }
                            ero[y * w + x] = all;
                        }
                    }
                    return ero;
                }

                function drawLoop() {
                    if (!parentDoc.body.contains(video)) return;

                    if (video.readyState === video.HAVE_ENOUGH_DATA && video.videoWidth > 0) {
                        if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
                            canvas.width = video.videoWidth;
                            canvas.height = video.videoHeight;
                        }

                        procCtx.drawImage(video, 0, 0, W, H);
                        const imgData = procCtx.getImageData(0, 0, W, H).data;

                        let sumR = 0, sumG = 0, sumB = 0, count = 0;
                        for (let y = Math.floor(H * 0.34); y < Math.floor(H * 0.66); y++) {
                            for (let x = Math.floor(W * 0.36); x < Math.floor(W * 0.64); x++) {
                                const idx = (y * W + x) * 4;
                                sumR += imgData[idx];
                                sumG += imgData[idx + 1];
                                sumB += imgData[idx + 2];
                                count++;
                            }
                        }
                        const tr = sumR / count;
                        const tg = sumG / count;
                        const tb = sumB / count;

                        const bgPoints = [
                            [2, 2], [W - 3, 2],
                            [2, Math.floor(H * 0.25)], [W - 3, Math.floor(H * 0.25)],
                            [2, Math.floor(H * 0.50)], [W - 3, Math.floor(H * 0.50)]
                        ];
                        let bgR = 0, bgG = 0, bgB = 0;
                        for (const [bx, by] of bgPoints) {
                            const bIdx = (by * W + bx) * 4;
                            bgR += imgData[bIdx];
                            bgG += imgData[bIdx + 1];
                            bgB += imgData[bIdx + 2];
                        }
                        bgR /= bgPoints.length;
                        bgG /= bgPoints.length;
                        bgB /= bgPoints.length;
                        const centerBgDiff = colorDist(tr, tg, tb, bgR, bgG, bgB);

                        const rawMask = new Uint8Array(W * H);
                        for (let y = 3; y < H - 3; y++) {
                            for (let x = 3; x < W - 3; x++) {
                                const idx = (y * W + x) * 4;
                                const r = imgData[idx], g = imgData[idx + 1], b = imgData[idx + 2];
                                const dCloth = colorDist(r, g, b, tr, tg, tb);
                                const dBg = colorDist(r, g, b, bgR, bgG, bgB);
                                if (dCloth < 50 && (dBg > 20 || centerBgDiff > 22)) {
                                    rawMask[y * W + x] = 1;
                                }
                            }
                        }

                        ctx.clearRect(0, 0, canvas.width, canvas.height);
                        const { mask: mainMask, count: fgCount } = extractMainClothingMask(rawMask, W, H);
                        const totalPixels = W * H;

                        ctx.strokeStyle = "rgba(80, 255, 150, 0.92)";
                        ctx.shadowColor = "rgba(0, 255, 130, 0.6)";
                        ctx.shadowBlur = 4;
                        ctx.lineWidth = 2.5;
                        ctx.lineCap = "round";

                        let activeMask = null;
                        if (fgCount >= totalPixels * 0.03 && fgCount <= totalPixels * 0.78) {
                            activeMask = smoothMask(mainMask, W, H);
                            lastValidMask = activeMask;
                        } else if (lastValidMask) {
                            activeMask = lastValidMask;
                        }

                        if (activeMask) {
                            const scaleX = canvas.width / W;
                            const scaleY = canvas.height / H;

                            ctx.beginPath();
                            for (let y = 3; y < H - 3; y++) {
                                for (let x = 3; x < W - 3; x++) {
                                    if (activeMask[y * W + x] === 1) {
                                        const px = x * scaleX;
                                        const py = y * scaleY;
                                        if (activeMask[(y - 1) * W + x] === 0) {
                                            ctx.moveTo(px, py);
                                            ctx.lineTo(px + scaleX, py);
                                        }
                                        if (activeMask[(y + 1) * W + x] === 0) {
                                            ctx.moveTo(px, py + scaleY);
                                            ctx.lineTo(px + scaleX, py + scaleY);
                                        }
                                        if (activeMask[y * W + (x - 1)] === 0) {
                                            ctx.moveTo(px, py);
                                            ctx.lineTo(px, py + scaleY);
                                        }
                                        if (activeMask[y * W + (x + 1)] === 0) {
                                            ctx.moveTo(px + scaleX, py);
                                            ctx.lineTo(px + scaleX, py + scaleY);
                                        }
                                    }
                                }
                            }
                            ctx.stroke();
                        } else {
                            const gx = canvas.width * 0.16;
                            const gy = canvas.height * 0.12;
                            const gw = canvas.width * 0.68;
                            const gh = canvas.height * 0.76;
                            ctx.strokeRect(gx, gy, gw, gh);
                        }
                    }
                    requestAnimationFrame(drawLoop);
                }
                requestAnimationFrame(drawLoop);
            });
        }

        setInterval(attachGreenLineToCamera, 300);
    })();
    </script>
    """
    components.html(html_code, height=0, width=0)

# --- 輪郭抽出＆形状解析用ヘルパー ---
def get_center_rgb(img):
    img_rgb = img.convert('RGB')
    w, h = img_rgb.size
    crop_img = img_rgb.crop((w * 0.30, h * 0.30, w * 0.70, h * 0.70))
    pixels = list(crop_img.getdata())[::4]
    if not pixels:
        return (128, 128, 128)
    r_sum = sum(p[0] for p in pixels)
    g_sum = sum(p[1] for p in pixels)
    b_sum = sum(p[2] for p in pixels)
    cnt = len(pixels)
    return (r_sum / cnt, g_sum / cnt, b_sum / cnt)

def is_skin_tone(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    hue_deg = h * 360.0
    return (0 <= hue_deg <= 42) and (0.14 <= s <= 0.58) and (0.38 <= v <= 0.96) and (r > g > b)

def draw_green_line_on_image(img):
    tr, tg, tb = get_center_rgb(img)
    orig_w, orig_h = img.size
    mask_w, mask_h = 90, 90

    small_rgb = img.convert("RGB").resize((mask_w, mask_h))
    s_pix = small_rgb.load()

    bg_points = [
        s_pix[2, 2], s_pix[mask_w - 3, 2],
        s_pix[2, int(mask_h * 0.25)], s_pix[mask_w - 3, int(mask_h * 0.25)],
        s_pix[2, int(mask_h * 0.50)], s_pix[mask_w - 3, int(mask_h * 0.50)]
    ]
    bg_r = sum(c[0] for c in bg_points) / len(bg_points)
    bg_g = sum(c[1] for c in bg_points) / len(bg_points)
    bg_b = sum(c[2] for c in bg_points) / len(bg_points)
    center_bg_diff = math.sqrt((tr - bg_r)**2 + (tg - bg_g)**2 + (tb - bg_b)**2)

    raw_cloth = [[False] * mask_w for _ in range(mask_h)]
    for y in range(4, mask_h - 4):
        for x in range(4, mask_w - 4):
            r, g, b = s_pix[x, y]
            dist_cloth = math.sqrt((r - tr)**2 + (g - tg)**2 + (b - tb)**2)
            dist_bg = math.sqrt((r - bg_r)**2 + (g - bg_g)**2 + (b - bg_b)**2)
            if dist_cloth < 50 and (dist_bg > 20 or center_bg_diff > 22):
                raw_cloth[y][x] = True

    visited = [[False] * mask_w for _ in range(mask_h)]
    best_component = []
    for sy in range(int(mask_h * 0.25), int(mask_h * 0.75), 3):
        for sx in range(int(mask_w * 0.28), int(mask_w * 0.72), 3):
            if raw_cloth[sy][sx] and not visited[sy][sx]:
                comp = []
                stack = [(sx, sy)]
                visited[sy][sx] = True
                touches_outer = 0
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    if cx <= 4 or cx >= mask_w - 5 or cy <= 4:
                        touches_outer += 1
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = cx + dx, cy + dy
                        if 4 <= nx < mask_w - 4 and 4 <= ny < mask_h - 4:
                            if raw_cloth[ny][nx] and not visited[ny][nx]:
                                visited[ny][nx] = True
                                stack.append((nx, ny))
                if touches_outer < 18 and len(comp) > len(best_component):
                    best_component = comp

    preview = img.convert("RGB").copy()
    total_area = mask_w * mask_h
    if len(best_component) < total_area * 0.03:
        draw = ImageDraw.Draw(preview)
        box = [int(orig_w * 0.16), int(orig_h * 0.12), int(orig_w * 0.84), int(orig_h * 0.88)]
        draw.rectangle(box, outline=(80, 255, 150), width=max(3, int(orig_w * 0.008)))
        return preview

    mask = Image.new("L", (mask_w, mask_h), 0)
    m_pix = mask.load()
    for (cx, cy) in best_component:
        m_pix[cx, cy] = 255

    closed = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    c_pix = closed.load()

    outline_mask = Image.new("L", (mask_w, mask_h), 0)
    o_pix = outline_mask.load()
    for y in range(4, mask_h - 4):
        for x in range(4, mask_w - 4):
            if c_pix[x, y] > 0:
                if (
                    c_pix[x - 1, y] == 0 or
                    c_pix[x + 1, y] == 0 or
                    c_pix[x, y - 1] == 0 or
                    c_pix[x, y + 1] == 0
                ):
                    o_pix[x, y] = 235

    full_outline = outline_mask.resize((orig_w, orig_h), Image.Resampling.BILINEAR)
    full_outline = full_outline.point(lambda p: 235 if p > 95 else 0)

    green_layer = Image.new("RGB", (orig_w, orig_h), (80, 255, 150))
    preview.paste(green_layer, mask=full_outline)
    return preview

def analyze_clothing_features(img):
    tr, tg, tb = get_center_rgb(img)
    w, h = img.size
    cropped = img.crop((int(w * 0.12), int(h * 0.08), int(w * 0.88), int(h * 0.92)))
    small_img = cropped.convert('RGB').resize((100, 100))
    pixels = small_img.load()

    corners = [pixels[2, 2], pixels[97, 2], pixels[2, 97], pixels[97, 97]]
    bg_r = sum(c[0] for c in corners) / 4.0
    bg_g = sum(c[1] for c in corners) / 4.0
    bg_b = sum(c[2] for c in corners) / 4.0

    def is_foreground(r, g, b):
        return math.sqrt((r - bg_r)**2 + (g - bg_g)**2 + (b - bg_b)**2) > 30

    def is_same_cloth_tone(r, g, b):
        return math.sqrt((r - tr)**2 + (g - tg)**2 + (b - tb)**2) < 55

    min_x, max_x, min_y, max_y = 100, 0, 100, 0
    fg_count = 0
    for y in range(5, 95):
        for x in range(5, 95):
            if is_foreground(*pixels[x, y]):
                fg_count += 1
                if x < min_x: min_x = x
                if x > max_x: max_x = x
                if y < min_y: min_y = y
                if y > max_y: max_y = y

    cw, ch = cropped.size
    if fg_count < 60 or max_x <= min_x or max_y <= min_y:
        true_aspect = ch / cw
    else:
        true_aspect = (max_y - min_y) / (max_x - min_x)

    arm_skin_count = 0
    sleeve_cloth_count = 0
    arm_samples = 0

    for y in range(52, 85):
        for x in list(range(8, 28)) + list(range(72, 92)):
            r, g, b = pixels[x, y]
            arm_samples += 1
            if is_skin_tone(r, g, b):
                arm_skin_count += 1
            elif is_foreground(r, g, b) and is_same_cloth_tone(r, g, b):
                sleeve_cloth_count += 1

    arm_skin_ratio = arm_skin_count / max(1, arm_samples)
    sleeve_continuity = sleeve_cloth_count / max(1, arm_samples)

    leg_skin_count = 0
    leg_cloth_count = 0
    leg_samples = 0
    for y in range(60, 92):
        for x in range(25, 75):
            r, g, b = pixels[x, y]
            leg_samples += 1
            if is_skin_tone(r, g, b):
                leg_skin_count += 1
            elif is_foreground(r, g, b) and is_same_cloth_tone(r, g, b):
                leg_cloth_count += 1

    leg_skin_ratio = leg_skin_count / max(1, leg_samples)
    full_leg_continuity = leg_cloth_count / max(1, leg_samples)

    crotch_region = cropped.convert('L').crop((cw * 0.42, ch * 0.55, cw * 0.58, ch * 0.90))
    edges = crotch_region.filter(ImageFilter.FIND_EDGES)
    edge_val = ImageStat.Stat(edges).mean[0]
    has_crotch_split = edge_val > 22

    return true_aspect, arm_skin_ratio, sleeve_continuity, leg_skin_ratio, full_leg_continuity, has_crotch_split

def predict_with_pytorch(img, target_category):
    MODEL_PATH = "closet_model.pth"
    if not HAS_TORCH or not os.path.exists(MODEL_PATH):
        return None

    try:
        checkpoint = torch.load(MODEL_PATH, map_location=torch.device('cpu'))
        classes = checkpoint['classes']
        
        model = models.mobilenet_v3_small(weights=None)
        num_ftrs = model.classifier[3].in_features
        model.classifier[3] = nn.Linear(num_ftrs, len(classes))
        model.load_state_dict(checkpoint['state_dict'])
        model.eval()

        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

        input_tensor = transform(img.convert('RGB')).unsqueeze(0)
        with torch.no_grad():
            outputs = model(input_tensor)
            _, preds = torch.max(outputs, 1)
            predicted_name = classes[preds[0]]

            if target_category == "ボトムス":
                if any(b_kw in predicted_name for b_kw in ["パンツ", "スラックス", "チノ", "デニム", "スカート", "ショーツ"]):
                    return predicted_name
                return None
            elif target_category == "トップス":
                if any(t_kw in predicted_name for t_kw in ["Tシャツ", "ロンT", "パーカー", "ブラウス", "カーディガン", "スウェット", "ニット", "シャツ"]):
                    return predicted_name
                return None

            return predicted_name
    except Exception:
        return None

# --- 服の種類（形状）のみ判定（色判別なし） ---
def analyze_clothing_type(img, selected_category):
    deep_pred = predict_with_pytorch(img, selected_category)
    if deep_pred:
        return deep_pred

    true_aspect, arm_skin_ratio, sleeve_continuity, leg_skin_ratio, full_leg_continuity, has_crotch_split = analyze_clothing_features(img)
    w, h = img.size

    if selected_category == "ボトムス":
        if leg_skin_ratio >= 0.10 or (true_aspect < 1.15 and full_leg_continuity < 0.35):
            return "ショートパンツ"
        elif not has_crotch_split and true_aspect < 1.35 and full_leg_continuity < 0.45:
            return "スカート"
        elif true_aspect > 1.65:
            return "スラックス"
        else:
            return "パンツ"

    top_center = img.convert('L').crop((w * 0.25, h * 0.08, w * 0.75, h * 0.38))
    edges = top_center.filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES)
    edge_val = ImageStat.Stat(edges).mean[0]

    if arm_skin_ratio >= 0.06:
        is_long_sleeve = False
    elif sleeve_continuity >= 0.26 or true_aspect >= 1.25:
        is_long_sleeve = True
    else:
        is_long_sleeve = False

    if edge_val > 52:
        return "パーカー"
    elif edge_val > 38:
        return "カーディガン" if is_long_sleeve else "ブラウス"
    elif is_long_sleeve:
        if true_aspect > 1.25 and sleeve_continuity >= 0.38:
            return "スウェット"
        else:
            return "ロンT"
    else:
        return "Tシャツ"

def is_valid_clothing_category(text, category_type):
    text_clean = text.strip()
    if not text_clean:
        return False, "文字を入力してください。"
    
    text_lower = text_clean.lower()

    for ng in EXPLICIT_NG_WORDS:
        if ng in text_lower:
            return False, f"「{ng}」は登録できません。"

    if category_type == "top":
        if any(b_kw in text_lower for b_kw in BOTTOM_KEYWORDS) and not any(t_kw in text_lower for t_kw in TOP_KEYWORDS):
            return False, f"「{text_clean}」はボトムスです！「ボトムス」に入力してください。"
        if not any(t_kw in text_lower for t_kw in TOP_KEYWORDS):
            return False, f"「{text_clean}」はトップスとして認識できませんでした。"

    elif category_type == "bottom":
        if any(t_kw in text_lower for t_kw in TOP_KEYWORDS) and not any(b_kw in text_lower for b_kw in BOTTOM_KEYWORDS):
            return False, f"「{text_clean}」はトップスです！「トップス」のエリアに入力してください。"
        if not any(b_kw in text_lower for b_kw in BOTTOM_KEYWORDS):
            return False, f"「{text_clean}」はボトムスとして認識できませんでした。"

    return True, ""

def add_top_item():
    val = st.session_state.get("input_top_val", "").strip()
    if val:
        valid, msg = is_valid_clothing_category(val, "top")
        if valid:
            if val not in st.session_state.tops_list:
                st.session_state.tops_list.append(val)
                st.session_state["input_top_val"] = ""
        else:
            st.toast(msg, icon="⚠️")

def add_bottom_item():
    val = st.session_state.get("input_bottom_val", "").strip()
    if val:
        valid, msg = is_valid_clothing_category(val, "bottom")
        if valid:
            if val not in st.session_state.bottoms_list:
                st.session_state.bottoms_list.append(val)
                st.session_state["input_bottom_val"] = ""
        else:
            st.toast(msg, icon="⚠️")

def delete_item(category, index):
    if category == "top" and index < len(st.session_state.tops_list):
        st.session_state.tops_list.pop(index)
    elif category == "bottom" and index < len(st.session_state.bottoms_list):
        st.session_state.bottoms_list.pop(index)

# --------------------------------------------------
# 2. 左サイドバー（すべて白カード × 黒文字に統一）
# --------------------------------------------------
st.sidebar.markdown("## 👕 服選ビーカー")
st.sidebar.caption("AIがあなたにぴったりのコーデを提案")
st.sidebar.markdown("---")

SCENE_OPTIONS = [
    "デート・記念日",
    "友達と遊びに行く",
    "カフェ・ランチ・街歩き",
    "普段のお出かけ・買い物",
    "仕事・オフィス（ビジネスカジュアル）",
    "面接・フォーマル・冠婚葬祭",
    "アウトドア・旅行・テーマパーク",
    "運動・スポーツ"
]

scene = st.sidebar.selectbox(
    "❤️ 出かける理由",
    SCENE_OPTIONS,
    key="select_scene"
)

all_prefectures = list(PREFECTURES.keys())
default_pref_idx = all_prefectures.index("東京都") if "東京都" in all_prefectures else 0

selected_city = st.sidebar.selectbox(
    "📍 都道府県",
    options=all_prefectures,
    index=default_pref_idx,
    key="pref_select_47_clean"
)

lat, lon = PREFECTURES[selected_city]
today_str = datetime.now().strftime("%Y-%m-%d")
auto_max, auto_min, auto_weather = get_weather_by_city(lat, lon, today_str)

weather_icon = "☀️" if auto_weather == "晴れ" else ("☁️" if auto_weather == "くもり" else ("☔" if auto_weather == "雨" else "☃️"))

st.sidebar.markdown(
    f"""
    <div class="weather-box">
        <div class="api-tag">外部の気象APIから自動取得</div>
        <div style="font-size:15px; font-weight:800; margin:4px 0 8px 0;">{selected_city}（今日）</div>
        <div style="display:flex; align-items:center; justify-content:space-between;">
            <div style="font-size:34px;">{weather_icon}</div>
            <div style="text-align:right;">
                <div>最高 <span class="temp-max">{auto_max}°C</span></div>
                <div>最低 <span class="temp-min">{auto_min}°C</span></div>
                <div style="font-size:13px; font-weight:700;">{auto_weather}</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar.expander("🌡️ 気温・天気を手動で微調整する"):
    max_temp = st.slider("最高気温 (°C)", -10, 45, int(auto_max), key=f"slider_max_{selected_city}")
    min_temp = st.slider("最低気温 (°C)", -15, 40, int(auto_min), key=f"slider_min_{selected_city}")
    weather_options = ["晴れ", "くもり", "雨", "雪", "風が強い"]
    default_w_idx = weather_options.index(auto_weather) if auto_weather in weather_options else 0
    weather = st.selectbox("天気", weather_options, index=default_w_idx, key=f"sel_w_{selected_city}")

if st.sidebar.button("🗑️ クローゼットを空にする", key="btn_clear_closet", use_container_width=True):
    st.session_state.tops_list = []
    st.session_state.bottoms_list = []
    st.rerun()

# --------------------------------------------------
# 3. メイン画面
# --------------------------------------------------
col_left, col_right = st.columns([1.05, 1.15], gap="large")

# --- 左カラム：服の登録 ＋ 最終手段カメラ ---
with col_left:
    st.markdown('<div class="section-heading"><span class="step-num">1.</span> 服の登録（クローゼット）</div>', unsafe_allow_html=True)
    st.caption("持っている「トップス」と「ボトムス」の名前を登録してください。")

    c_top, c_bot = st.columns(2)
    with c_top:
        st.markdown("**トップス**")
        st.text_input("トップス入力", key="input_top_val", on_change=add_top_item, label_visibility="collapsed", placeholder="例: Tシャツ、シャツ")
        if st.session_state.tops_list:
            for idx, item in enumerate(st.session_state.tops_list):
                r1, r2 = st.columns([4, 1])
                r1.markdown(f"**・{item}**")
                r2.button("✕", key=f"del_t_{idx}", on_click=delete_item, args=("top", idx))
        else:
            st.caption("※未登録")

    with c_bot:
        st.markdown("**ボトムス**")
        st.text_input("ボトムス入力", key="input_bottom_val", on_change=add_bottom_item, label_visibility="collapsed", placeholder="例: デニム、チノパン")
        if st.session_state.bottoms_list:
            for idx, item in enumerate(st.session_state.bottoms_list):
                r1, r2 = st.columns([4, 1])
                r1.markdown(f"**・{item}**")
                r2.button("✕", key=f"del_b_{idx}", on_click=delete_item, args=("bottom", idx))
        else:
            st.caption("※未登録")

    st.markdown("---")
    with st.expander("📷 カメラで撮影（最終手段：服の種類を自動判定）"):
        st.caption("名前がわからない・入力が面倒な場合は撮影して種類（形状）を特定します。")
        tab_cam, tab_file = st.tabs(["📷 カメラで撮影", "📁 画像を選択"])
        uploaded_photo = None

        with tab_cam:
            cam_input = st.camera_input("服を映して撮影してください", key="cam_in")
            render_realtime_green_line_overlay()
            if cam_input:
                uploaded_photo = cam_input

        with tab_file:
            file_input = st.file_uploader("画像ファイルを選択", type=["jpg", "jpeg", "png", "webp"], key="file_up")
            if file_input:
                uploaded_photo = file_input

        if uploaded_photo:
            img = Image.open(uploaded_photo)
            st.image(draw_green_line_on_image(img), caption="輪郭抽出プレビュー（緑の線）", width=220)
            category = st.selectbox("カテゴリを選択", ["トップス", "ボトムス"], key="select_photo_category")
            ai_detected_name = analyze_clothing_type(img, category)
            custom_item_name = st.text_input("自動判定結果（修正可能）:", value=ai_detected_name, key=f"ai_name_{category}")

            if st.button("この服を登録する", key="btn_add_ai_item", use_container_width=True):
                final_name = custom_item_name.strip()
                if category == "トップス" and final_name not in st.session_state.tops_list:
                    st.session_state.tops_list.append(final_name)
                elif category == "ボトムス" and final_name not in st.session_state.bottoms_list:
                    st.session_state.bottoms_list.append(final_name)
                st.success(f"「{final_name}」を登録しました！")
                st.rerun()

# --------------------------------------------------
# 4. 100点満点スコアリングロジック（目的50点 + 気温50点・配色なし）
# --------------------------------------------------
SCENE_RULES = {
    "面接・フォーマル・冠婚葬祭": {
        "top_prefer": ["スーツ", "ワイシャツ", "シャツ", "ジャケット", "ブラウス"],
        "top_avoid": ["tシャツ", "パーカー", "スウェット", "トレーナー", "ジャージ", "タンクトップ", "ラグラン"],
        "bottom_prefer": ["スラックス", "テーパードパンツ", "タイトスカート"],
        "bottom_avoid": ["デニム", "ジーンズ", "カーゴ", "短パン", "ハーフパンツ", "ショートパンツ", "ショーパン", "ジャージ", "スウェットパンツ", "ジョガー"]
    },
    "仕事・オフィス（ビジネスカジュアル）": {
        "top_prefer": ["シャツ", "ワイシャツ", "ジャケット", "ニット", "カーディガン", "ブラウス", "ポロシャツ", "バンドカラーシャツ", "セーター"],
        "top_avoid": ["パーカー", "ジャージ", "タンクトップ", "トレーナー"],
        "bottom_prefer": ["スラックス", "チノパン", "チノパンツ", "テーパードパンツ", "タイトスカート", "プリーツスカート"],
        "bottom_avoid": ["短パン", "ハーフパンツ", "ショートパンツ", "ショーパン", "ジャージ", "スウェットパンツ", "カーゴ"]
    },
    "デート・記念日": {
        "top_prefer": ["シャツ", "ニット", "カーディガン", "ブラウス", "ジャケット", "コート", "セーター", "バンドカラーシャツ", "オープンカラーシャツ", "ポロシャツ"],
        "top_avoid": ["ジャージ", "トレーナー", "タンクトップ", "ヒートテック"],
        "bottom_prefer": ["スラックス", "テーパードパンツ", "ワイドパンツ", "フレアパンツ", "プリーツスカート", "フレアスカート", "タイトスカート", "ロングスカート", "チノパン"],
        "bottom_avoid": ["ジャージ", "スウェットパンツ", "短パン", "ショーパン", "ハーフパンツ"]
    },
    "カフェ・ランチ・街歩き": {
        "top_prefer": ["シャツ", "ニット", "カーディガン", "ブラウス", "ロンt", "スウェット", "パーカー", "オープンカラーシャツ"],
        "top_avoid": ["ジャージ", "スーツ", "ワイシャツ"],
        "bottom_prefer": ["ワイドパンツ", "デニム", "ジーンズ", "チノパン", "テーパードパンツ", "ロングスカート", "フレアスカート", "スラックス"],
        "bottom_avoid": ["ジャージ", "短パン", "ショーパン"]
    },
    "普段のお出かけ・買い物": {
        "top_prefer": ["tシャツ", "ロンt", "パーカー", "スウェット", "シャツ", "カーディガン", "ニット", "ブルゾン"],
        "top_avoid": ["スーツ", "ワイシャツ"],
        "bottom_prefer": ["デニム", "ジーンズ", "チノパン", "ワイドパンツ", "カーゴパンツ", "ジョガーパンツ", "スカート"],
        "bottom_avoid": []
    },
    "アウトドア・旅行・テーマパーク": {
        "top_prefer": ["パーカー", "スウェット", "tシャツ", "ロンt", "ブルゾン", "ダウン", "ベスト", "トレーナー", "ラグラン"],
        "top_avoid": ["スーツ", "ワイシャツ", "ブラウス"],
        "bottom_prefer": ["デニム", "ジーンズ", "カーゴパンツ", "チノパン", "ジョガーパンツ", "ワイドパンツ", "ショートパンツ", "ハーフパンツ"],
        "bottom_avoid": ["タイトスカート", "スーツ", "スラックス"]
    },
    "運動・スポーツ": {
        "top_prefer": ["ジャージ", "tシャツ", "半袖tシャツ", "ロンt", "スウェット", "トレーナー", "タンクトップ", "ラグラン", "ポロシャツ"],
        "top_avoid": ["スーツ", "ワイシャツ", "シャツ", "ニット", "セーター", "コート", "ジャケット", "ブラウス", "カーディガン"],
        "bottom_prefer": ["ジャージ", "スウェットパンツ", "ジョガーパンツ", "短パン", "ハーフパンツ", "ショートパンツ", "ショーパン"],
        "bottom_avoid": ["デニム", "ジーンズ", "スラックス", "チノパン", "スカート", "タイトスカート", "プリーツスカート", "フレアスカート"]
    }
}

def calc_100_score(top_name, bottom_name, scene_name, max_t):
    t_low = top_name.lower()
    b_low = bottom_name.lower()
    rules = SCENE_RULES.get(scene_name, {"top_prefer": [], "top_avoid": [], "bottom_prefer": [], "bottom_avoid": []})

    scene_score = 30
    if any(kw in t_low for kw in rules["top_prefer"]):
        scene_score += 10
    if any(kw in b_low for kw in rules["bottom_prefer"]):
        scene_score += 10
    if any(kw in t_low for kw in rules["top_avoid"]):
        scene_score -= 20
    if any(kw in b_low for kw in rules["bottom_avoid"]):
        scene_score -= 20
    scene_score = max(0, min(50, scene_score))

    temp_score = 32
    is_short_sleeve = any(kw in t_low for kw in ["tシャツ", "半袖", "タンクトップ", "ポロシャツ"]) and "ロンt" not in t_low and "ロング" not in t_low
    is_warm_top = any(kw in t_low for kw in ["ニット", "セーター", "パーカー", "スウェット", "トレーナー", "コート", "ダウン", "ジャケット", "ブルゾン", "カーディガン", "ロンt"])
    is_short_bottom = any(kw in b_low for kw in ["短パン", "ハーフパンツ", "ショートパンツ", "ショーパン"])

    if max_t <= 14:
        if is_warm_top: temp_score += 18
        if is_short_sleeve: temp_score -= 25
        if is_short_bottom: temp_score -= 25
    elif max_t >= 25:
        if is_short_sleeve: temp_score += 18
        if any(kw in t_low for kw in ["ニット", "セーター", "ダウン", "コート", "パーカー", "スウェット"]): temp_score -= 25
    else:
        if not any(kw in t_low for kw in ["ダウン", "コート", "タンクトップ"]):
            temp_score += 14

    temp_score = max(0, min(50, temp_score))
    return scene_score + temp_score, scene_score, temp_score

# --- 右カラム：結果表示＆上位3パターン＆別候補切り替え ---
with col_right:
    st.markdown('<div class="section-heading"><span class="step-num">2.</span> コーデ決定・結果表示</div>', unsafe_allow_html=True)

    condition_key = (
        scene,
        selected_city,
        max_temp,
        min_temp,
        weather,
        tuple(st.session_state.tops_list),
        tuple(st.session_state.bottoms_list),
    )

    if st.session_state.get("last_condition_key") != condition_key:
        st.session_state.last_condition_key = condition_key
        st.session_state.fixed_candidates = []
        st.session_state.coord_roll_count = 0

    def generate_candidates():
        if not st.session_state.tops_list or not st.session_state.bottoms_list:
            return
        rules = SCENE_RULES.get(scene, {"top_prefer": [], "top_avoid": [], "bottom_prefer": [], "bottom_avoid": []})
        valid_tops = [t for t in st.session_state.tops_list if not any(kw in t.lower() for kw in rules["top_avoid"])] or st.session_state.tops_list
        valid_bottoms = [b for b in st.session_state.bottoms_list if not any(kw in b.lower() for kw in rules["bottom_avoid"])] or st.session_state.bottoms_list

        scored = []
        for t in valid_tops:
            for b in valid_bottoms:
                total_sc, s_sc, t_sc = calc_100_score(t, b, scene, max_temp)
                scored.append((total_sc, s_sc, t_sc, t, b))

        random.shuffle(scored)
        scored.sort(key=lambda x: x[0], reverse=True)
        st.session_state.fixed_candidates = scored[:3]
        st.session_state.coord_roll_count = 1

    if st.button("🎲 コーデを決める！", type="primary", use_container_width=True, key="btn_decide"):
        if not st.session_state.tops_list or not st.session_state.bottoms_list:
            st.error("「トップス」と「ボトムス」をそれぞれ1つ以上登録してください。")
        else:
            if not st.session_state.fixed_candidates:
                generate_candidates()
            elif st.session_state.coord_roll_count < len(st.session_state.fixed_candidates):
                st.session_state.coord_roll_count += 1

    if st.session_state.get("fixed_candidates"):
        cands = st.session_state.fixed_candidates
        roll_num = st.session_state.coord_roll_count
        idx = min(roll_num - 1, len(cands) - 1)
        total_sc, s_sc, t_sc, chosen_top, chosen_bottom = cands[idx]

        st.markdown(
            f"""
            <div class="result-banner">👕 服選ビーカー ｜ 👑 おすすめコーデ（{idx + 1}位）</div>
            <div class="result-body">
                <div class="outfit-title">{chosen_top} ＋ {chosen_bottom}</div>
                <div class="score-badge">{total_sc}点</div>
                <div class="score-sub">（目的との相性 {s_sc}/50点 ＋ 気温との相性 {t_sc}/50点）</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        temp_diff = max_temp - min_temp
        st.markdown("**💡 このコーデを選んだ理由**")
        st.markdown(f"- **【{scene}】** に適した組み合わせとして選定（NG服は自動除外済み）")
        st.markdown(f"- **最高気温 {max_temp}°C** にちょうどよい服装バランス")

        st.markdown("**🏆 候補の例（上位3パターン）**")
        for r_i, (r_tot, _, _, r_t, r_b) in enumerate(cands):
            active_bg = "border: 2px solid #1d4ed8; background-color: #eff6ff;" if r_i == idx else ""
            st.markdown(
                f"""
                <div class="rank-row" style="{active_bg}">
                    <div class="rank-text"><span class="rank-num">{r_i + 1}</span><b>{r_t} ＋ {r_b}</b></div>
                    <div class="rank-score">{r_tot}点</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("---")
        st.markdown("**🌡️ 今日の天気・寒暖差へのアドバイス**")
        if temp_diff >= 10:
            st.info(f"朝晩は冷え込み、寒暖差が **{temp_diff}°C** あります。羽織りもので調整しましょう。")
        else:
            st.info(f"寒暖差は **{temp_diff}°C** です。{weather}の天候に合わせて快適にお出かけできます。")

        max_rolls = min(3, len(cands))
        if roll_num < max_rolls:
            rem = max_rolls - roll_num
            if st.button(f"🔄 別のコーデをみる（あと{rem}回）", type="primary", use_container_width=True, key="btn_next_cand"):
                st.session_state.coord_roll_count += 1
                st.rerun()
        else:
            st.button("🔒 3回目以降は結果が固定されます", disabled=True, use_container_width=True, key="btn_locked")
