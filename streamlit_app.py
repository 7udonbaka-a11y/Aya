"""課文分詞・標音分析器（華語備課百寶箱・自創工具 D）

貼上課文 → 自動分詞、標注拼音／注音、統計詞頻，
產出可下載的生詞表（CSV）與可列印的標音課文。
"""
import html
import re
from collections import Counter, OrderedDict

import jieba
import pandas as pd
import streamlit as st
from opencc import OpenCC
from pypinyin import Style, pinyin

HOME_URL = "https://7udonbaka-a11y.github.io/Aya/"

st.set_page_config(page_title="課文分詞・標音分析器｜華語備課百寶箱", page_icon="🔤", layout="wide")

SAMPLE = (
    "我下個月要搬家了。新房子離捷運站很近，走路只要五分鐘，交通很方便。"
    "房租一個月一萬兩千塊，雖然有點貴，但是附近很安靜。"
    "房東說房子裡有冷氣、洗衣機和冰箱。你週末有空嗎？可以來幫我搬東西嗎？"
)
HAN = re.compile(r"[\u3400-\u9fff]")
SENT_SPLIT = re.compile(r"(?<=[。？！?!])")


@st.cache_resource
def get_tools():
    jieba.setLogLevel(60)
    jieba.initialize()
    return OpenCC("t2s")


def segment(text: str, cc: OpenCC):
    """正體字先轉簡體分詞（jieba 詞典以簡體為主），再依長度切回原文，確保輸出仍是正體字。"""
    simp = cc.convert(text)
    if len(simp) != len(text):  # 極少數轉換長度不同時，退回直接分詞
        return jieba.lcut(text)
    out, i = [], 0
    for w in jieba.lcut(simp):
        out.append(text[i:i + len(w)])
        i += len(w)
    return out


def read(word: str, cc: OpenCC, style):
    return " ".join(x[0] for x in pinyin(cc.convert(word), style=style))


cc = get_tools()

# ---------- 頁首 ----------
st.markdown(
    f"<div style='font-size:14px'><a href='{HOME_URL}' target='_self'>← 回到華語備課百寶箱首頁</a></div>",
    unsafe_allow_html=True,
)
st.title("🔤 課文分詞・標音分析器")
st.caption("自創工具 D ・ Python／Streamlit")
st.markdown(
    "**痛點：** 拿到一篇新課文時，老師要自己斷詞、查拼音或注音、整理生詞表，非常耗時；"
    "華語書寫又沒有空格，學生也常常看不出詞的界線。"
    "貼上課文，系統用 Python 自動 **分詞、標音、統計詞頻**，一鍵下載生詞表與標音課文。"
)

# ---------- 輸入 ----------
left, right = st.columns([3, 2])
with left:
    text = st.text_area("貼上課文", value=SAMPLE, height=220)
with right:
    mode = st.radio("標音方式", ["漢語拼音", "注音符號", "拼音＋注音"], horizontal=True)
    drop_single = st.checkbox("生詞表不列入單字詞（如：我、很、了）", value=True)
    known_raw = st.text_area(
        "學生已經學過的詞（選填，會從生詞表中排除）",
        placeholder="用空白、逗號或換行分隔，例如：我 你 很 方便",
        height=90,
    )

if not text.strip():
    st.info("請先貼上課文。")
    st.stop()

known = {w for w in re.split(r"[\s,，、]+", known_raw) if w}
tokens = segment(text.strip(), cc)
words = [t for t in tokens if HAN.search(t)]
sentences = [s.strip() for s in SENT_SPLIT.split(text.strip()) if s.strip()]

freq = Counter(words)
first_sent = OrderedDict()
for w in words:
    if w not in first_sent:
        first_sent[w] = next((s for s in sentences if w in s), "")

rows = []
for w, sent in first_sent.items():
    if drop_single and len(w) == 1:
        continue
    if w in known:
        continue
    row = {"詞語": w}
    if mode in ("漢語拼音", "拼音＋注音"):
        row["拼音"] = read(w, cc, Style.TONE)
    if mode in ("注音符號", "拼音＋注音"):
        row["注音"] = read(w, cc, Style.BOPOMOFO)
    row["出現次數"] = freq[w]
    row["例句（課文原句）"] = sent
    rows.append(row)
df = pd.DataFrame(rows)

# ---------- 統計 ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("漢字數", len(HAN.findall(text)))
c2.metric("詞數（含重複）", len(words))
c3.metric("相異詞數", len(freq))
c4.metric("句數", len(sentences))

tab1, tab2, tab3 = st.tabs(["📋 生詞表", "📖 標音課文", "🔗 送到其他備課工具"])

with tab1:
    st.markdown("**分詞結果：** " + " ／ ".join(t for t in tokens if t.strip()))
    if df.empty:
        st.warning("排除條件後沒有剩下的詞，請調整右上方的設定。")
    else:
        st.dataframe(df, width="stretch", hide_index=True)
        st.download_button(
            "⬇ 下載生詞表（CSV，可用 Excel 開啟）",
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="課文生詞表.csv",
            mime="text/csv",
        )
    st.caption("標音依 pypinyin 詞典產生，多音字與臺灣讀音（例如「和」讀 hàn、「垃圾」讀 lèsè）請老師再確認。")

with tab2:
    def ruby(word: str) -> str:
        if not HAN.search(word):
            return html.escape(word)
        if mode == "注音符號":
            style = Style.BOPOMOFO
        else:
            style = Style.TONE
        parts = []
        for ch in word:
            if HAN.match(ch):
                rt = pinyin(cc.convert(ch), style=style)[0][0]
                parts.append(f"<ruby>{html.escape(ch)}<rt>{html.escape(rt)}</rt></ruby>")
            else:
                parts.append(html.escape(ch))
        return "".join(parts)

    # 逐詞標音（以詞為單位查讀音，多音字較準確），詞與詞之間留小空隙，方便學生看出詞的界線
    def ruby_word(word: str) -> str:
        if not HAN.search(word):
            return html.escape(word)
        style = Style.BOPOMOFO if mode == "注音符號" else Style.TONE
        reads = [x[0] for x in pinyin(cc.convert(word), style=style)]
        if len(reads) != len(word):
            return ruby(word)
        return "".join(
            f"<ruby>{html.escape(ch)}<rt>{html.escape(r)}</rt></ruby>" if HAN.match(ch) else html.escape(ch)
            for ch, r in zip(word, reads)
        )

    gap = st.checkbox("詞與詞之間留空隙（幫助學生看出詞的界線）", value=True)
    sep = "<span style='display:inline-block;width:.45em'></span>" if gap else ""
    body = sep.join(ruby_word(t) for t in tokens if t.strip())
    page = (
        "<div style='font-size:28px;line-height:2.6;font-family:\"Noto Sans TC\",\"PingFang TC\",\"Microsoft JhengHei\",sans-serif'>"
        "<style>rt{font-size:.45em;color:#145c5a}</style>" + body + "</div>"
    )
    st.markdown(page, unsafe_allow_html=True)
    st.download_button(
        "⬇ 下載標音課文（HTML，可直接列印）",
        ("<!DOCTYPE html><html lang='zh-Hant-TW'><head><meta charset='UTF-8'><title>標音課文</title></head><body>"
         + page + "</body></html>").encode("utf-8"),
        file_name="標音課文.html",
        mime="text/html",
    )

with tab3:
    st.markdown("把下面的生詞清單複製後，貼到百寶箱的其他工具，就能接著製作簡報、示意圖或練習。")
    if not df.empty:
        col = "拼音" if "拼音" in df.columns else None
        listing = "\n".join(f"{r['詞語']} {r[col]}".strip() if col else r["詞語"] for _, r in df.iterrows())
        st.code(listing, language=None)
    st.markdown(
        f"- [01 生詞簡報製作提示詞生成器]({HOME_URL}vocab.html)\n"
        f"- [03 生詞示意表徵圖／影片生成器]({HOME_URL}visual.html)\n"
        f"- [08 生詞聽寫與聽辨練習器]({HOME_URL}listen.html)\n"
        f"- [04 教材比對資料庫]({HOME_URL}compare.html)"
    )
