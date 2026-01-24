import streamlit as st
from supabase import create_client
from postgrest.exceptions import APIError


st.set_page_config(page_title="Supabase Todo", page_icon="✅", layout="centered")

@st.cache_resource



def get_supabase():
    # Streamlit公式チュートリアルの secrets 構造に合わせる
    # [connections.supabase] SUPABASE_URL / SUPABASE_KEY を読む
    cfg = st.secrets["connections"]["supabase"]
    supabase_url = cfg["SUPABASE_URL"]
    supabase_key = cfg["SUPABASE_KEY"]
    return create_client(supabase_url, supabase_key)

supabase = get_supabase()

st.title("✅ Supabase Todo（永続DB）")

# --- 追加 ---
with st.form("add_todo", clear_on_submit=True):
    task = st.text_input("新しいタスク", placeholder="例：DSP の課題を30分やる")
    submitted = st.form_submit_button("追加")
    if submitted:
        if not task.strip():
            st.warning("タスクが空です。")
        else:
            try:
                supabase.table("todos").insert({"task": task.strip()}).execute()
                st.success("追加しました")
                st.rerun()
            except APIError as e:
                st.error("追加に失敗")
                st.code(str(e))


st.divider()

# --- 一覧取得 ---
try:
    res = (
        supabase
        .table("todos")
        .select("id, task, is_done, created_at")
        .order("created_at", desc=True)
        .execute()
    )
except APIError as e:
    st.error("Supabase APIError（ここが本当の原因）")
    st.code(str(e))
    st.stop()

todos = res.data or []


if not todos:
    st.info("まだタスクがありません。上で追加してみてください。")
    st.stop()

# --- 表示 & 操作 ---
st.subheader("タスク一覧")

for t in todos:
    col1, col2, col3 = st.columns([0.10, 0.75, 0.15], vertical_alignment="center")

    # 完了トグル（checkbox）
    with col1:
        new_done = st.checkbox(
            "done",
            value=bool(t["is_done"]),
            key=f"done_{t['id']}",
            label_visibility="collapsed",
        )

    # タスク表示
    with col2:
        if new_done:
            st.write(f"~~{t['task']}~~")
        else:
            st.write(t["task"])

    # 削除ボタン
    with col3:
        if st.button("削除", key=f"del_{t['id']}"):
            try:
                supabase.table("todos").delete().eq("id", t["id"]).execute()
                st.rerun()
            except APIError as e:
                st.error("削除に失敗")
                st.code(str(e))

    # チェック状態が変わったら UPDATE（with の外！）
    if new_done != bool(t["is_done"]):


    # タスク表示
    with col2:
        if new_done:
            st.write(f"~~{t['task']}~~")
        else:
            st.write(t["task"])

    # 削除ボタン
    with col3:
        if st.button("削除", key=f"del_{t['id']}"):
            try:
                supabase.table("todos").delete().eq("id", t["id"]).execute()
                st.rerun()
            except APIError as e:
                st.error("削除に失敗")
                st.code(str(e))


    # チェック状態が変わったら UPDATE
       if new_done != bool(t["is_done"]):
        try:
            supabase.table("todos").update({"is_done": new_done}).eq("id", t["id"]).execute()
            st.rerun()
        except APIError as e:
            st.error("更新に失敗")
            st.code(str(e))
            
        if getattr(up_res, "error", None):
            st.error(f"更新に失敗: {up_res.error}")
        else:
            st.rerun()
