import json
import os
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

import streamlit as st

st.set_page_config(
    page_title="North Pole Santa Office | 2026",
    page_icon="🎅",
    layout="centered",
)

# Streamlitのツール感（右上メニュー・フッター等）を隠す
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .office-header {
        text-align: center;
        padding: 1.2rem 1rem;
        border-radius: 12px;
        background: linear-gradient(135deg, #8b0000 0%, #b22222 100%);
        color: #ffffff;
        margin-bottom: 1.5rem;
    }
    .office-header h1 {
        font-size: 1.6rem;
        margin: 0;
        color: #ffffff;
    }
    .office-header p {
        font-size: 0.9rem;
        margin: 0.4rem 0 0 0;
        opacity: 0.9;
    }
    .receipt-box {
        padding: 1.2rem;
        border-radius: 10px;
        background-color: #f0f7f4;
        border: 2px solid #2e7d32;
        color: #1b5e20;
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
                "color": 0xB22222,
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
        <div class="office-header">
            <h1>🎅 NORTH POLE SANTA OFFICE</h1>
            <p>サンタクロース国際配送事務局 — 2026年クリスマスプレゼント申請窓口</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "submitted" not in st.session_state:
        st.session_state.submitted = False
        st.session_state.receipt_id = ""
        st.session_state.submitted_name = ""

    if st.session_state.submitted:
        st.markdown(
            f"""
            <div class="receipt-box">
                <h3>✅ 申請を受け付けました（Registration Complete）</h3>
                <p><strong>{st.session_state.submitted_name}</strong> さんの希望を北極の配送リストに登録しました。</p>
                <p>受付番号：<code>{st.session_state.receipt_id}</code></p>
                <p>12月25日の朝を楽しみにしていてね！</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("別の人の申請をする / New Application"):
            st.session_state.submitted = False
            st.session_state.receipt_id = ""
            st.session_state.submitted_name = ""
            st.rerun()
        return

    st.info(
        "ほしいプレゼントを入力して送信してください。"
        "おうちの人には見られない暗号化通信で、直接サンタさんの工場へ送られます。"
    )

    with st.form("santa_request_form"):
        name = st.text_input("おなまえ / Name *", max_chars=50, placeholder="おなまえを入力してね")
        first_choice = st.text_area(
            "ほしいプレゼント（第1希望） / 1st Choice *",
            max_chars=300,
            height=90,
            placeholder="商品名・色・サイズなど、サンタさんが間違えないように詳しく書いてね",
        )
        second_choice = st.text_area(
            "第2希望（売り切れ・在庫不足のとき用） / 2nd Choice",
            max_chars=300,
            height=70,
            placeholder="もし第1希望が手に入らなかったとき用（なくてもOK）",
        )
        message = st.text_area(
            "今年がんばったこと・サンタさんへのメッセージ / Message",
            max_chars=400,
            height=90,
            placeholder="今年がんばったことや、サンタさんに伝えたいこと",
        )

        submitted = st.form_submit_button("🎄 北極事務局へ送信する / Submit", use_container_width=True)

    if submitted:
        name_clean = name.strip()
        first_clean = first_choice.strip()
        second_clean = second_choice.strip()
        message_clean = message.strip()

        if not name_clean or not first_clean:
            st.warning("「おなまえ」と「ほしいプレゼント（第1希望）」は必ず入力してください。")
            return

        receipt_id = f"NP-2026-{random.randint(1000, 9999)}"
        webhook_url = get_webhook_url()

        with st.spinner("北極サーバーへ暗号化送信中... (Connecting to North Pole...)"):
            time.sleep(1.2)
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
            st.error("現在、北極サーバーが大変混み合っています。少し待ってからもう一度送信ボタンを押してください。")


if __name__ == "__main__":
    main()
