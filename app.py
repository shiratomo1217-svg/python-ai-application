import streamlit as st
import os
from dotenv import load_dotenv
import google.generativeai as genai
from typing import Optional

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #1e1e2e; }
    [data-testid="stSidebar"] * { color: #cdd6f4; }
    .metric-row { display: flex; gap: 1rem; margin-top: 1rem; }
    .stDownloadButton button { border: 1px solid #89b4fa; color: #89b4fa; }
</style>
""", unsafe_allow_html=True)


def get_model(api_key: str, model_name: str) -> genai.GenerativeModel:
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)


def generate(model: genai.GenerativeModel, prompt: str) -> Optional[str]:
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"エラーが発生しました: {e}")
        return None


# ─── Tool UIs ────────────────────────────────────────────────────────────────

def blog_writer_ui(model: genai.GenerativeModel):
    st.header("📝 ブログ記事生成")
    st.caption("テーマやキーワードを入力して、完成度の高いブログ記事を自動生成します。")

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input("記事のテーマ ＊", placeholder="例: Pythonで作るAIアプリの始め方")
        keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: Python, AI, 初心者")
        target = st.text_input("ターゲット読者", placeholder="例: プログラミング初心者")
    with col2:
        length = st.selectbox("記事の長さ", ["短め（約500文字）", "普通（約1000文字）", "長め（約2000文字）"])
        tone = st.selectbox("文章のトーン", ["丁寧でわかりやすい", "フレンドリー・カジュアル", "プロフェッショナル", "エンタメ・軽快"])
        include_headings = st.checkbox("見出し（H2/H3）を含める", value=True)

    additional = st.text_area("追加の要望（任意）", placeholder="例: 実際のコード例を含めてください", height=80)

    if st.button("記事を生成", type="primary", use_container_width=True):
        if not topic:
            st.warning("記事のテーマを入力してください。")
            return

        length_map = {
            "短め（約500文字）": "約500文字",
            "普通（約1000文字）": "約1000文字",
            "長め（約2000文字）": "約2000文字",
        }
        prompt = f"""あなたはプロのブログライターです。以下の条件で魅力的なブログ記事を日本語で書いてください。

テーマ: {topic}
{"キーワード: " + keywords if keywords else ""}
{"ターゲット読者: " + target if target else ""}
文字数の目安: {length_map[length]}
文章のトーン: {tone}
{"見出し（H2/H3形式）を適切に使ってください。" if include_headings else "見出しは使わず段落のみで構成してください。"}
{"追加要望: " + additional if additional else ""}

魅力的なタイトル、導入文、本文、まとめを含む完成した記事をMarkdown形式で出力してください。"""

        with st.spinner("記事を生成中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 生成された記事")
            st.markdown(result)
            st.download_button("記事をダウンロード (.txt)", result, file_name=f"blog_{topic[:20]}.txt", mime="text/plain")


def email_reply_ui(model: genai.GenerativeModel):
    st.header("📧 メール返信案")
    st.caption("受信メールを貼り付けると、状況に合った返信文を自動生成します。")

    original_email = st.text_area("返信したいメールの本文 ＊", placeholder="ここにメールの本文を貼り付けてください...", height=200)

    col1, col2 = st.columns(2)
    with col1:
        tone = st.selectbox("返信のトーン", ["丁寧・ビジネス", "カジュアル・フレンドリー", "フォーマル・格式ばった", "簡潔・要点のみ"])
        sender_name = st.text_input("差出人名（任意）", placeholder="例: 田中様")
    with col2:
        key_points = st.text_area("含めたい要点（任意）", placeholder="例: 来週の会議は参加可能、資料は木曜に送付", height=100)
        your_name = st.text_input("自分の名前・署名（任意）", placeholder="例: 山田太郎")

    if st.button("返信案を生成", type="primary", use_container_width=True):
        if not original_email:
            st.warning("返信したいメールの本文を入力してください。")
            return

        prompt = f"""あなたはビジネスライターです。以下の受信メールへの返信文を日本語で作成してください。

【受信メール】
{original_email}

【条件】
- トーン: {tone}
{"- 差出人名: " + sender_name if sender_name else ""}
{"- 含める要点: " + key_points if key_points else ""}
{"- 署名: " + your_name if your_name else ""}

件名（Re:形式）、挨拶、本文、結び、署名を含む完成した返信メールを出力してください。"""

        with st.spinner("返信案を生成中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 生成された返信案")
            st.text_area("返信文", result, height=350)
            st.download_button("返信文をダウンロード (.txt)", result, file_name="email_reply.txt", mime="text/plain")


def summarizer_ui(model: genai.GenerativeModel):
    st.header("📋 文章要約")
    st.caption("長い文章を指定の形式・長さで簡潔に要約します。")

    text = st.text_area("要約したい文章 ＊", placeholder="ここに文章を貼り付けてください...", height=280)

    col1, col2 = st.columns(2)
    with col1:
        length = st.selectbox("要約の長さ", ["3行以内（超簡潔）", "5〜7行（簡潔）", "10行程度（詳細）"])
        format_type = st.selectbox("出力形式", ["箇条書き", "文章（段落）", "箇条書き＋まとめ文"])
    with col2:
        focus = st.text_input("重点を置く観点（任意）", placeholder="例: コスト、リスク、メリット")
        language = st.selectbox("出力言語", ["日本語", "英語", "元の言語を維持"])

    if st.button("要約する", type="primary", use_container_width=True):
        if not text:
            st.warning("要約したい文章を入力してください。")
            return

        length_map = {"3行以内（超簡潔）": "3行以内", "5〜7行（簡潔）": "5〜7行", "10行程度（詳細）": "10行程度"}
        format_map = {
            "箇条書き": "箇条書き形式",
            "文章（段落）": "文章（段落）形式",
            "箇条書き＋まとめ文": "箇条書きで重要点を列挙し、最後に1〜2文のまとめを添える形式",
        }
        lang_map = {"日本語": "日本語で", "英語": "英語で", "元の言語を維持": "元の文章と同じ言語で"}

        prompt = f"""以下の文章を{lang_map[language]}、{length_map[length]}で要約してください。

出力形式: {format_map[format_type]}
{"重点を置く観点: " + focus if focus else ""}

【要約対象】
{text}

重要な情報を漏らさず、わかりやすく要約してください。"""

        with st.spinner("要約中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 要約結果")
            st.markdown(result)

            original_chars = len(text)
            result_chars = len(result)
            compression = round((1 - result_chars / original_chars) * 100) if original_chars > 0 else 0

            c1, c2, c3 = st.columns(3)
            c1.metric("元の文字数", f"{original_chars:,} 文字")
            c2.metric("要約後の文字数", f"{result_chars:,} 文字")
            c3.metric("圧縮率", f"{compression}%")


def sns_writer_ui(model: genai.GenerativeModel):
    st.header("📱 SNS投稿生成")
    st.caption("各プラットフォームの特性に合わせた投稿文を生成します。")

    col1, col2 = st.columns(2)
    with col1:
        platform = st.selectbox("プラットフォーム", ["Twitter / X", "Instagram", "LinkedIn", "Facebook", "note"])
        topic = st.text_input("投稿テーマ ＊", placeholder="例: 新しいカフェをオープンしました")
    with col2:
        tone = st.selectbox("トーン", ["カジュアル・フレンドリー", "プロフェッショナル", "エンタメ・面白い", "感動・共感を呼ぶ", "情報提供・教育的"])
        include_hashtags = st.checkbox("ハッシュタグを含める", value=True)

    details = st.text_area("詳細・補足（任意）", placeholder="例: 場所は渋谷、コーヒーとスイーツが自慢", height=80)
    num_variations = st.slider("生成するバリエーション数", 1, 3, 2)

    if st.button("投稿文を生成", type="primary", use_container_width=True):
        if not topic:
            st.warning("投稿テーマを入力してください。")
            return

        char_hints = {
            "Twitter / X": "140文字以内",
            "Instagram": "最初の125文字が特に重要",
            "LinkedIn": "プロフェッショナルで300〜500文字程度",
            "Facebook": "500文字程度が最適",
            "note": "読みやすい自由な長さ",
        }

        prompt = f"""あなたはSNSマーケターです。{platform}の投稿文を{num_variations}パターン作成してください。

テーマ: {topic}
{"詳細: " + details if details else ""}
トーン: {tone}
文字数の目安: {char_hints[platform]}
{"ハッシュタグを適切に含めてください。" if include_hashtags else "ハッシュタグは不要です。"}

「【パターン1】」「【パターン2】」のように区切って出力してください。
エンゲージメントを高める{platform}らしい投稿文を作成してください。"""

        with st.spinner("投稿文を生成中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 生成された投稿文")
            st.markdown(result)


def rewriter_ui(model: genai.GenerativeModel):
    st.header("✏️ 文章リライト")
    st.caption("既存の文章を目的・スタイルに合わせて書き直します。")

    original_text = st.text_area("リライトしたい文章 ＊", placeholder="ここに文章を入力してください...", height=200)

    col1, col2 = st.columns(2)
    with col1:
        style = st.selectbox("リライトのスタイル", [
            "丁寧・フォーマルに",
            "カジュアル・親しみやすく",
            "簡潔・わかりやすく",
            "専門的・プロフェッショナルに",
            "読みやすく（文章構成を改善）",
            "説得力を高める",
            "SEO最適化（読みやすく・検索向け）",
        ])
    with col2:
        preserve_length = st.selectbox("文章量", ["元の長さを維持", "短くする", "詳しく・長くする"])
        purpose = st.text_input("用途・目的（任意）", placeholder="例: ブログ掲載用、社内報告書用")

    if st.button("リライトする", type="primary", use_container_width=True):
        if not original_text:
            st.warning("リライトしたい文章を入力してください。")
            return

        length_instruction = {
            "元の長さを維持": "元の文章とほぼ同じ長さに",
            "短くする": "より短く簡潔に",
            "詳しく・長くする": "より詳しく丁寧に",
        }

        prompt = f"""あなたはプロのライター・エディターです。以下の文章を指定のスタイルでリライトしてください。

【元の文章】
{original_text}

【条件】
- スタイル: {style}
- 文章量: {length_instruction[preserve_length]}
{"- 用途・目的: " + purpose if purpose else ""}

元の内容・意味を保ちながら、自然な日本語でリライトしてください。
リライト後の文章のみを出力してください（説明文は不要）。"""

        with st.spinner("リライト中..."):
            result = generate(model, prompt)

        if result:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### 元の文章")
                st.text_area("元", original_text, height=300, disabled=True, label_visibility="collapsed")
            with c2:
                st.markdown("### リライト後")
                st.text_area("後", result, height=300, label_visibility="collapsed")
            st.download_button("リライト文をダウンロード (.txt)", result, file_name="rewritten.txt", mime="text/plain")


def catchcopy_ui(model: genai.GenerativeModel):
    st.header("💡 キャッチコピー生成")
    st.caption("商品・サービスの魅力を一言で伝えるキャッチコピーを生成します。")

    col1, col2 = st.columns(2)
    with col1:
        product = st.text_input("商品・サービス名 ＊", placeholder="例: オーガニックコーヒー、英会話スクール")
        target = st.text_input("ターゲット層", placeholder="例: 30代働く女性、健康意識が高い人")
    with col2:
        appeal = st.text_area("アピールポイント・特徴", placeholder="例: 有機栽培、送料無料、1ヶ月で話せる", height=100)
        style = st.selectbox("スタイル", ["インパクト重視", "感情に訴える", "論理的・機能訴求", "ユーモア・遊び心", "高級感・プレミアム", "親しみやすさ・温かみ"])

    num_copies = st.slider("生成する数", 3, 10, 5)

    if st.button("キャッチコピーを生成", type="primary", use_container_width=True):
        if not product:
            st.warning("商品・サービス名を入力してください。")
            return

        prompt = f"""あなたはクリエイティブディレクターです。以下の商品・サービスのキャッチコピーを{num_copies}個作成してください。

商品・サービス名: {product}
{"ターゲット層: " + target if target else ""}
{"特徴・アピールポイント: " + appeal if appeal else ""}
スタイル: {style}

各コピーは10〜30文字程度で簡潔に。番号付きリストで出力し、各コピーの後に意図を1行で添えてください。
記憶に残り、購買意欲を高めるオリジナルなコピーを作成してください。"""

        with st.spinner("キャッチコピーを生成中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 生成されたキャッチコピー")
            st.markdown(result)


def proofreader_ui(model: genai.GenerativeModel):
    st.header("🔍 文章校正")
    st.caption("誤字脱字・文法ミス・不自然な表現をチェックして修正します。")

    text = st.text_area("校正したい文章 ＊", placeholder="ここに文章を入力してください...", height=250)

    col1, col2 = st.columns(2)
    with col1:
        check_types = st.multiselect(
            "チェック項目",
            ["誤字脱字", "文法・助詞の誤り", "敬語・丁寧語の統一", "句読点・記号の適切な使用", "文体の統一（です・ます調）", "不自然な言い回し"],
            default=["誤字脱字", "文法・助詞の誤り", "不自然な言い回し"],
        )
    with col2:
        output_format = st.selectbox("出力形式", ["修正後の文章のみ", "修正箇所の説明付き", "修正前後の比較"])

    if st.button("校正する", type="primary", use_container_width=True):
        if not text:
            st.warning("校正したい文章を入力してください。")
            return
        if not check_types:
            st.warning("チェック項目を選択してください。")
            return

        format_instructions = {
            "修正後の文章のみ": "修正後の完成した文章のみを出力してください。",
            "修正箇所の説明付き": "修正箇所とその理由を説明した後、修正後の完全な文章を出力してください。",
            "修正前後の比較": "修正箇所を表形式（修正前 → 修正後 | 理由）でリストアップし、その後に修正後の完全な文章を出力してください。",
        }

        prompt = f"""あなたはプロの校正者です。以下の文章を校正してください。

【チェック項目】
{chr(10).join("・" + item for item in check_types)}

【出力形式】
{format_instructions[output_format]}

【校正対象の文章】
{text}

問題がない場合は「校正不要: 文章に問題は見当たりませんでした。」と出力してください。"""

        with st.spinner("校正中..."):
            result = generate(model, prompt)

        if result:
            st.markdown("### 校正結果")
            st.markdown(result)


def translation_ui(model: genai.GenerativeModel):
    st.header("🌐 翻訳")
    st.caption("文章を指定の言語に自然に翻訳します。")

    text = st.text_area("翻訳したい文章 ＊", placeholder="ここに翻訳したい文章を入力してください...", height=250)

    col1, col2 = st.columns(2)
    with col1:
        target_lang = st.selectbox("翻訳先の言語", ["英語", "日本語", "中国語（簡体）", "韓国語", "フランス語", "スペイン語", "ドイツ語", "ポルトガル語"])
    with col2:
        translation_style = st.selectbox("翻訳スタイル", ["自然な表現を優先", "原文に忠実", "ビジネス向け", "カジュアル"])

    if st.button("翻訳する", type="primary", use_container_width=True):
        if not text:
            st.warning("翻訳したい文章を入力してください。")
            return

        prompt = f"""以下の文章を{target_lang}に翻訳してください。

翻訳スタイル: {translation_style}

【翻訳対象】
{text}

翻訳後のテキストのみを出力してください（説明文は不要）。"""

        with st.spinner("翻訳中..."):
            result = generate(model, prompt)

        if result:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("### 元の文章")
                st.text_area("元", text, height=300, disabled=True, label_visibility="collapsed")
            with c2:
                st.markdown(f"### {target_lang}訳")
                st.text_area("訳", result, height=300, label_visibility="collapsed")
            st.download_button("翻訳文をダウンロード (.txt)", result, file_name="translation.txt", mime="text/plain")


# ─── Main ────────────────────────────────────────────────────────────────────

TOOLS = {
    "📝 ブログ記事生成": blog_writer_ui,
    "📧 メール返信案": email_reply_ui,
    "📋 文章要約": summarizer_ui,
    "📱 SNS投稿生成": sns_writer_ui,
    "✏️ 文章リライト": rewriter_ui,
    "💡 キャッチコピー生成": catchcopy_ui,
    "🔍 文章校正": proofreader_ui,
    "🌐 翻訳": translation_ui,
}


def main():
    with st.sidebar:
        st.title("✍️ AI Writing Tool")
        st.markdown("---")

        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            st.subheader("🔑 API設定")
            api_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...")
            if not api_key:
                st.info("APIキーを入力してください。\n\nhttps://aistudio.google.com/apikey")
        else:
            st.success("✅ APIキー設定済み")

        st.markdown("---")

        model_name = st.selectbox(
            "モデル",
            ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"],
            help="高品質な出力が必要な場合は Pro を選択",
        )

        st.markdown("---")
        st.subheader("🛠️ ツール選択")
        tool = st.radio("ツール", list(TOOLS.keys()), label_visibility="collapsed")

        st.markdown("---")
        st.caption("Powered by Google Gemini")

    if not api_key:
        st.title("✍️ AI ライティングツール")
        st.warning("サイドバーから Gemini API キーを入力してください。")
        st.markdown("""
### このツールでできること

| ツール | 機能 |
|---|---|
| 📝 ブログ記事生成 | テーマ・キーワードから記事を自動作成 |
| 📧 メール返信案 | 受信メールへの返信文を生成 |
| 📋 文章要約 | 長文を簡潔に要約 |
| 📱 SNS投稿生成 | 各プラットフォーム向けの投稿文を作成 |
| ✏️ 文章リライト | 文章をスタイル・目的に合わせて書き直し |
| 💡 キャッチコピー生成 | 商品・サービスのコピーを作成 |
| 🔍 文章校正 | 誤字脱字・文法ミスをチェック・修正 |
| 🌐 翻訳 | 8言語への自然な翻訳 |
""")
        return

    try:
        model = get_model(api_key, model_name)
    except Exception as e:
        st.error(f"モデルの初期化に失敗しました: {e}")
        return

    TOOLS[tool](model)


if __name__ == "__main__":
    main()
