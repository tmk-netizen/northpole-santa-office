import json
import os
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

import streamlit as st

st.set_page_config(
    page_title="サンタさんへのプレゼント受付 | North Pole 2026",
    page_icon="🎅",
    layout="centered",
)

# 可愛くサンタっぽくするCSS（ダークモード端末でも明るく見やすく固定）
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* 全体の背景を暖かい雪色＋丸ゴシック寄りのフォントに */
    .stApp {
        background: linear-gradient(180deg, #fff5f5 0%, #fffdf9 50%, #f3fbf6 100%);
        color: #4a2c2a;
        font-family: "Hiragino Maru Gothic ProN", "Yu Gothic", "Meiryo", sans-serif;
    }

    /* キャンディケイン風の上部ライン＋サンタヘッダー */
    .santa-header {
        text-align: center;
        padding: 1.5rem 1.2rem;
        border-radius: 20px;
        background: linear-gradient(135deg, #d62828 0%, #b71c1c 100%);
        color: #ffffff;
        border: 4px solid #ffffff;
        box-shadow: 0 8px 20px rgba(183, 28, 28, 0.2);
        margin-bottom: 1.2rem;
        position: relative;
        overflow: hidden;
    }
    .candy-bar {
        height: 10px;
        width: 100%;
        border-radius: 10px;
        margin-bottom: 1rem;
        background: repeating-linear-gradient(
            -45deg,
            #d62828,
            #d62828 12px,
            #ffffff 12px,
            #ffffff 24px,
            #2e7d32 24px,
            #2e7d32 36px,
            #ffffff 36px,
            #ffffff 48px
        );
    }
    .santa-emoji {
        font-size: 2.8rem;
        line-height: 1.1;
        margin-bottom: 0.3rem;
    }
    .santa-header h1 {
        font-size: 1.45rem;
        margin: 0;
        color: #ffffff;
        letter-spacing: 0.04em;
    }
    .santa-header p {
        font-size: 0.88rem;
        margin: 0.45rem 0 0 0;
        color: #ffe8e8;
    }

    /* 案内メッセージカード */
    .notice-card {
        background-color: #ffffff;
        border: 2px solid #2e7d32;
        border-left: 8px solid #2e7d32;
        border-radius: 14px;
        padding: 0.9rem 1rem;
        color: #2c4a32;
        font-size: 0.92rem;
        line-height: 1.6;
        margin-bottom: 1.2rem;
        box-shadow: 0 3px 10px rgba(46, 125, 50, 0.08);
    }

    /* フォームを「サンタへの手紙」風のカードに */
    [data-testid="stForm"] {
        background-color: #ffffff;
        border: 2.5px dashed #e57373;
        border-radius: 20px;
        padding: 1.3rem 1.2rem;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.05);
    }

    /* 入力欄のラベルと文字色を明示（ダークモード対策） */
    [data-testid="stForm"] label,
    [data-testid="stForm"] label p {
        color: #5d3a3a !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
    }
    [data-testid="stForm"] input,
    [data-testid="stForm"] textarea {
        background-color: #fffafa !important;
        color: #333333 !important;
        border: 1.5px solid #f2c6c6 !important;
        border-radius: 12px !important;
        caret-color: #d62828 !important;
    }
    [data-testid="stForm"] input::placeholder,
    [data-testid="stForm"] textarea::placeholder {
        color: #9e8a8a !important;
    }

    /* 送信ボタンを可愛いサンタレッドに */
    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #e53935 0%, #c62828 100%) !important;
        color: #ffffff !important;
        border: 2px solid #ffd54f !important;
        border-radius: 999px !important;
        padding: 0.65rem 1.2rem !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        box-shadow: 0 4px 12px rgba(214, 40, 40, 0.25) !important;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        background: linear-gradient(135deg, #c62828 0%, #b71c1c 100%) !important;
    }

    /* 受付完了カード */
    .receipt-box {
        padding: 1.5rem 1.2rem;
        border-radius: 20px;
        background-color: #ffffff;
        border: 3px solid #2e7d32;
        color: #1b5e20;
        text-align: center;
        box-shadow: 0 8px 20px rgba(46, 125, 50, 0.12);
    }
    .receipt-id {
        display: inline-block;
        background-color: #fff3cd;
        color: #856404;
        border: 1.5px dashed #f0ad4e;
        border-radius: 10px;
        padding: 0.35rem 0.9rem;
        font-weight: 700;
        font-size: 1.05rem;
        margin: 0.4rem 0;
    }

    /* 別の人の申請ボタン */
    [data-testid="stButton"] button {
        background-color: #ffffff !important;
        color: #2e7d32 !important;
        border: 2px solid #2e7d32 !important;
        border-radius: 999px !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_webhook_url() -> str:
    """Secrets または環境変数から Discord Webhook URL を取得する。"""
    try:
        url = st.secrets.get("DISCORD_WEBHOOK_URL", "")
        if url:
            return str(url).strip()
    except Exception:
        pass
    return os.environ.get("DISCORD_WEBHOOK_URL", "").strip()


def send_to_discord(
    webhook_url: str,
    receipt_id: str,
    name: str,
    first_choice: str,
    second_choice: str,
    message: str,
) -> tuple[bool, str]:
    """申請内容を Discord Webhook へ送信する。"""
    if not webhook_url:
        return False, "Webhook URL is not configured."

    jst = timezone(timedelta(hours=9))
    now_str = datetime.now(jst).strftime("%Y-%m-%d %H:%M:%S JST")

    payload = {
        "username": "North Pole Santa Office",
        "embeds": [
            {
                "title": f"🎁 新しいプレゼント申請 ({receipt_id})",
                "color": 0xD62828,
                "fields": [
                    {"name": "おなまえ", "value": name, "inline": True},
                    {"name": "受付日時", "value": now_str, "inline": True},
                    {"name": "第1希望", "value": first_choice, "inline": False},
                    {
                        "name": "第2希望",
                        "value": second_choice if second_choice else "（記入なし）",
                        "inline": False,
                    },
                    {
                        "name": "今年がんばったこと / メッセージ",
                        "value": message if message else "（記入なし）",
                        "inline": False,
                    },
                ],
            }
        ],
    }

    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "NorthPoleSantaOffice/1.0",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            if 200 <= res.status < 300:
                return True, ""
            return False, f"Unexpected HTTP status: {res.status}"
    except urllib.error.URLError as e:
        return False, str(e)


def main() -> None:
    st.markdown(
        """
        <div class="candy-bar"></div>
        <div class="santa-header">
            <div class="santa-emoji">🎅✨🎄</div>
            <h1>NORTH POLE SANTA OFFICE</h1>
            <p>ほっきょく サンタクロース国際配送事務局 2026</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "submitted" not in st.session_state:
        st.session_state.submitted = False
        st.session_state.receipt_id = ""
        st.session_state.submitted_name = ""

    if st.session_state.submitted:
        st.snow()
        st.markdown(
            f"""
            <div class="receipt-box">
                <div style="font-size: 2.5rem;">🎁🦌🔔</div>
                <h3 style="margin: 0.4rem 0; color: #2e7d32;">サンタさんへ届いたよ！</h3>
                <p><strong>{st.session_state.submitted_name}</strong> さんの手紙を、ほっきょくの工場でうけつけました。</p>
                <div class="receipt-id">うけつけ番号：{st.session_state.receipt_id}</div>
                <p style="margin-top: 0.8rem;">12月25日の朝を楽しみにしていてね！✨</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("✉️ べつの人の手紙を書く / New Letter", use_container_width=True):
            st.session_state.submitted = False
            st.session_state.receipt_id = ""
            st.session_state.submitted_name = ""
            st.rerun()
        return

    st.markdown(
        """
        <div class="notice-card">
            ❄️ ほしいプレゼントを書いて送ってね！<br>
            おうちの人には見られないひみつの暗号で、ほっきょくのサンタさんの工場へ直接とどきます。
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("santa_request_form"):
        name = st.text_input("🎀 おなまえ / Name *", max_chars=50, placeholder="おなまえを入力してね")
        first_choice = st.text_area(
            "🎁 ほしいプレゼント（第1きぼう） / 1st Choice *",
            max_chars=300,
            height=90,
            placeholder="商品名・色・サイズなど、サンタさんが間違えないようにくわしく書いてね",
        )
        second_choice = st.text_area(
            "🌟 第2きぼう（売り切れのとき用） / 2nd Choice",
            max_chars=300,
            height=70,
            placeholder="もし第1きぼうが手に入らなかったとき用（なくてもOK）",
        )
        message = st.text_area(
            "💌 今年がんばったこと・サンタさんへのメッセージ",
            max_chars=400,
            height=90,
            placeholder="今年がんばったことや、サンタさんに伝えたいことを書いてね",
        )

        submitted = st.form_submit_button("🛷 サンタさんへ送信する！ / Send to Santa", use_container_width=True)

    if submitted:
        name_clean = name.strip()
        first_clean = first_choice.strip()
        second_clean = second_choice.strip()
        message_clean = message.strip()

        if not name_clean or not first_clean:
            st.warning("「おなまえ」と「ほしいプレゼント（第1きぼう）」は必ず入力してね！")
            return

        receipt_id = f"NP-2026-{random.randint(1000, 9999)}"
        webhook_url = get_webhook_url()

        with st.spinner("🦌 トナカイがほっきょく工場へ届け中... (Sending to North Pole...)"):
            time.sleep(1.5)
            ok, err = send_to_discord(
                webhook_url=webhook_url,
                receipt_id=receipt_id,
                name=name_clean,
                first_choice=first_clean,
                second_choice=second_clean,
                message=message_clean,
            )

        if ok:
            st.session_state.submitted = True
            st.session_state.receipt_id = receipt_id
            st.session_state.submitted_name = name_clean
            st.rerun()
        else:
            print(f"[SantaApp Error] {err}")
            st.error("いま北極のサーバーがこみあっているみたい！少し待ってからもう一度おしてね。")


if __name__ == "__main__":
    main()
