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

# ふわっとカラフルなパステルクリスマスCSS
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* 全体の背景：パステルグラデーション＋雪のドット */
    .stApp {
        background-color: #fff6f9;
        background-image:
            radial-gradient(#ffffff 2.5px, transparent 2.5px),
            radial-gradient(rgba(255, 255, 255, 0.8) 2px, transparent 2px),
            linear-gradient(160deg, #ffeef4 0%, #fffbe8 45%, #eafaf5 78%, #edf5ff 100%);
        background-size: 36px 36px, 52px 52px, 100% 100%;
        background-position: 0 0, 18px 18px, 0 0;
        color: #5c4749;
        font-family: "Hiragino Maru Gothic ProN", "Yu Gothic", "Meiryo", sans-serif;
    }

    /* パステルキャンディライン */
    .candy-bar {
        height: 12px;
        width: 100%;
        border-radius: 999px;
        margin-bottom: 1.1rem;
        background: repeating-linear-gradient(
            -45deg,
            #ff8fab,
            #ff8fab 14px,
            #ffffff 14px,
            #ffffff 24px,
            #80ed99 24px,
            #80ed99 38px,
            #ffffff 38px,
            #ffffff 48px,
            #ffd166 48px,
            #ffd166 62px,
            #ffffff 62px,
            #ffffff 72px,
            #8ecae6 72px,
            #8ecae6 86px,
            #ffffff 86px,
            #ffffff 96px
        );
        box-shadow: 0 3px 10px rgba(255, 143, 171, 0.25);
    }

    /* ヘッダー：ふわっと明るいコーラル〜いちごピンク */
    .santa-header {
        text-align: center;
        padding: 1.6rem 1.2rem;
        border-radius: 28px;
        background: linear-gradient(135deg, #ff758f 0%, #ff8fab 50%, #ffb3c6 100%);
        color: #ffffff;
        border: 4px solid #ffffff;
        box-shadow: 0 10px 24px rgba(255, 117, 143, 0.22);
        margin-bottom: 1.2rem;
    }
    .santa-emoji {
        font-size: 2.7rem;
        line-height: 1.15;
        margin-bottom: 0.35rem;
        filter: drop-shadow(0 3px 4px rgba(255, 255, 255, 0.4));
    }
    .santa-header h1 {
        font-size: 1.4rem;
        margin: 0;
        color: #ffffff;
        letter-spacing: 0.05em;
        text-shadow: 0 2px 6px rgba(200, 60, 90, 0.25);
    }
    .santa-header p {
        font-size: 0.88rem;
        margin: 0.45rem 0 0 0;
        color: #fff5f8;
        font-weight: 600;
    }

    /* 案内カード：パステルミント＆イエローのふんわりボックス */
    .notice-card {
        background: linear-gradient(135deg, #ffffff 0%, #f3fff8 100%);
        border: 2.5px solid #a3e4c2;
        border-radius: 22px;
        padding: 1rem 1.15rem;
        color: #466656;
        font-size: 0.92rem;
        line-height: 1.65;
        margin-bottom: 1.2rem;
        box-shadow: 0 6px 16px rgba(128, 237, 153, 0.16);
    }

    /* フォーム全体：半透明の白いクラウド風カード */
    [data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.92);
        border: 3px dashed #ffb3c6;
        border-radius: 28px;
        padding: 1.4rem 1.2rem;
        box-shadow: 0 10px 28px rgba(255, 143, 171, 0.14);
    }

    /* ラベルの色 */
    [data-testid="stForm"] label,
    [data-testid="stForm"] label p {
        color: #6b4c57 !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
    }

    /* Streamlit標準の黒い二重枠を消し、パステル枠に統一 */
    [data-testid="stForm"] [data-baseweb="input"],
    [data-testid="stForm"] [data-baseweb="textarea"],
    [data-testid="stForm"] [data-baseweb="base-input"] {
        background-color: #fffafd !important;
        border: 2px solid #f7cad0 !important;
        border-radius: 16px !important;
        box-shadow: none !important;
    }
    [data-testid="stForm"] [data-baseweb="input"]:focus-within,
    [data-testid="stForm"] [data-baseweb="textarea"]:focus-within {
        border-color: #8ecae6 !important;
        box-shadow: 0 0 0 3px rgba(142, 202, 230, 0.25) !important;
    }
    [data-testid="stForm"] input,
    [data-testid="stForm"] textarea {
        background-color: transparent !important;
        color: #4a3a3f !important;
        border: none !important;
        caret-color: #ff758f !important;
    }
    [data-testid="stForm"] input::placeholder,
    [data-testid="stForm"] textarea::placeholder {
        color: #b59aa2 !important;
    }

    /* 送信ボタン：ポップでふんわりしたグラデーション */
    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #ff758f 0%, #ff9f68 55%, #ffd166 100%) !important;
        color: #ffffff !important;
        border: 3px solid #ffffff !important;
        border-radius: 999px !important;
        padding: 0.7rem 1.2rem !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        text-shadow: 0 1px 3px rgba(180, 60, 60, 0.25) !important;
        box-shadow: 0 6px 16px rgba(255, 130, 120, 0.3) !important;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        filter: brightness(1.04);
    }

    /* 受付完了カード */
    .receipt-box {
        padding: 1.6rem 1.2rem;
        border-radius: 28px;
        background: linear-gradient(180deg, #ffffff 0%, #fffdf2 100%);
        border: 3px solid #a3e4c2;
        color: #3d6350;
        text-align: center;
        box-shadow: 0 10px 26px rgba(163, 228, 194, 0.28);
    }
    .receipt-id {
        display: inline-block;
        background: linear-gradient(135deg, #fff3b0 0%, #ffe5ec 100%);
        color: #7a4b58;
        border: 2px dashed #ff9ebb;
        border-radius: 14px;
        padding: 0.4rem 1rem;
        font-weight: 700;
        font-size: 1.05rem;
        margin: 0.5rem 0;
    }

    /* 別の人の手紙を書くボタン */
    [data-testid="stButton"] button {
        background-color: #ffffff !important;
        color: #52997a !important;
        border: 2.5px solid #a3e4c2 !important;
        border-radius: 999px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(163, 228, 194, 0.2) !important;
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
                "color": 0xFF758F,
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
            <div class="santa-emoji">🎅❄️🎁🎄✨</div>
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
                <div style="font-size: 2.6rem;">🎁🦌🔔✨</div>
                <h3 style="margin: 0.4rem 0; color: #ff758f;">サンタさんへ届いたよ！</h3>
                <p><strong>{st.session_state.submitted_name}</strong> さんの手紙を、ほっきょくの工場でうけつけました。</p>
                <div class="receipt-id">うけつけ番号：{st.session_state.receipt_id}</div>
                <p style="margin-top: 0.8rem;">12月25日の朝を楽しみにしていてね！🎄</p>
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
            おうちの人には見られないひみつの暗号で、ほっきょくのサンタさんの工場へ直接とどきます 🌟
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
