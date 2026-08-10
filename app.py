import json
import uuid
from datetime import date, datetime, time
from pathlib import Path

import streamlit as st

DATA_FILE = Path(__file__).parent / "todos.json"
CATEGORIES = ["업무", "개인", "기타"]
CATEGORY_COLORS = {
    "업무": ("#3d6b8a", "#e5eef3", "#7fb1d6", "#1c2a35"),
    "개인": ("#7a5a8a", "#efe7f3", "#c39fd6", "#2a2032"),
    "기타": ("#8a7a3d", "#f3efe0", "#d6c37f", "#2f2a1c"),
}
CATEGORY_KEYWORDS = {
    "업무": ["회의", "보고서", "프로젝트", "미팅", "발표", "계약", "출장", "이메일", "기획", "제출", "클라이언트"],
    "개인": ["가족", "친구", "병원", "운동", "쇼핑", "생일", "여행", "취미", "약속", "데이트", "공부", "독서", "청소", "빨래"],
}


def suggest_category(title):
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in title for kw in keywords):
            return cat
    return None


def load_todos():
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_todos(todos):
    DATA_FILE.write_text(json.dumps(todos, ensure_ascii=False, indent=2), encoding="utf-8")


def add_todo(title, category, due_at):
    title = title.strip()
    if not title:
        return False
    todos = load_todos()
    now = datetime.now().isoformat(timespec="seconds")
    todos.append(
        {
            "id": uuid.uuid4().hex,
            "title": title,
            "category": category or "기타",
            "dueAt": due_at,
            "completed": False,
            "createdAt": now,
            "updatedAt": now,
        }
    )
    save_todos(todos)
    return True


def update_todo(todo_id, changes):
    todos = load_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        return False
    title = changes.get("title", "").strip()
    if not title:
        return False
    todo["title"] = title
    todo["category"] = changes.get("category", todo["category"])
    todo["dueAt"] = changes.get("dueAt")
    todo["updatedAt"] = datetime.now().isoformat(timespec="seconds")
    save_todos(todos)
    return True


def delete_todo(todo_id):
    todos = [t for t in load_todos() if t["id"] != todo_id]
    save_todos(todos)


def toggle_completed(todo_id):
    todos = load_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if not todo:
        return
    todo["completed"] = not todo["completed"]
    todo["updatedAt"] = datetime.now().isoformat(timespec="seconds")
    save_todos(todos)


def format_due(due_at):
    if not due_at:
        return None
    try:
        d = datetime.fromisoformat(due_at)
    except ValueError:
        return None
    return f"{d.month}월 {d.day}일 {d.hour:02d}:{d.minute:02d}"


def is_overdue(todo):
    if not todo["dueAt"] or todo["completed"]:
        return False
    try:
        d = datetime.fromisoformat(todo["dueAt"])
    except ValueError:
        return False
    return d < datetime.now()


def compute_progress(todos):
    total = len(todos)
    completed = sum(1 for t in todos if t["completed"])
    percent = round((completed / total) * 100) if total else 0
    return {"total": total, "completed": completed, "percent": percent}


st.set_page_config(page_title="할 일 관리", page_icon="✅", layout="centered")

st.markdown(
    """
    <style>
      .cat-badge {
        font-family: ui-monospace, Consolas, monospace;
        font-size: 11px;
        letter-spacing: 0.03em;
        padding: 3px 9px;
        border-radius: 999px;
      }
      .todo-due { font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: #66726f; }
      .todo-due.overdue { color: #a13e33; font-weight: 600; }
      .todo-title.completed { text-decoration: line-through; opacity: 0.6; }
      @media (prefers-color-scheme: dark) {
        .todo-due { color: #93a09c; }
        .todo-due.overdue { color: #e0847a; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

if "filter" not in st.session_state:
    st.session_state.filter = "전체"
if "editing_id" not in st.session_state:
    st.session_state.editing_id = None

st.title("할 일 관리")
st.caption("오늘 할 일을 정리하고 진행 상황을 확인하세요.")

todos = load_todos()
overall = compute_progress(todos)
st.progress(overall["percent"] / 100)
st.caption(f"완료 **{overall['completed']}** / 전체 **{overall['total']}** ({overall['percent']}%)")

filter_options = ["전체"] + CATEGORIES
counts = {
    c: compute_progress(todos if c == "전체" else [t for t in todos if t["category"] == c])
    for c in filter_options
}
# key="filter" ties the widget directly to session_state so the selection
# survives even though the displayed label text (counts) changes every rerun.
st.radio(
    "카테고리 필터",
    filter_options,
    format_func=lambda c: f"{c} ({counts[c]['completed']}/{counts[c]['total']})",
    horizontal=True,
    key="filter",
    label_visibility="collapsed",
)

# The add fields live outside st.form so the title input reruns the script on every
# change (blur/Enter), letting the category suggestion update live as you type.
# clear_on_submit isn't available outside a form, so clearing after a successful add
# is done manually below via the "clear_new_entry" flag, checked before any of these
# keyed widgets are (re)created.
if st.session_state.get("clear_new_entry"):
    for _key in ("new_title", "new_category", "new_use_due", "new_due_date", "new_due_time"):
        st.session_state.pop(_key, None)
    st.session_state.new_category_touched = False
    st.session_state.clear_new_entry = False

if "new_category_touched" not in st.session_state:
    st.session_state.new_category_touched = False
if "new_category" not in st.session_state:
    st.session_state.new_category = CATEGORIES[-1]


def _mark_new_category_touched():
    st.session_state.new_category_touched = True


new_title = st.text_input("할 일", placeholder="할 일을 입력하세요", key="new_title", label_visibility="collapsed")

if not st.session_state.new_category_touched:
    suggested_category = suggest_category(new_title)
    if suggested_category:
        st.session_state.new_category = suggested_category
        st.caption(f"💡 키워드로 \"{suggested_category}\" 카테고리가 자동 선택되었습니다.")

c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
new_category = c1.selectbox(
    "카테고리", CATEGORIES, key="new_category", on_change=_mark_new_category_touched, label_visibility="collapsed"
)
use_due = c2.checkbox("마감 설정", key="new_use_due")
due_date = c3.date_input("마감 날짜", value=date.today(), key="new_due_date", label_visibility="collapsed")
due_time = c4.time_input("마감 시간", value=time(9, 0), key="new_due_time", label_visibility="collapsed")

if st.button("추가", use_container_width=True):
    due_at = datetime.combine(due_date, due_time).isoformat(timespec="minutes") if use_due else None
    if add_todo(new_title, new_category, due_at):
        st.session_state.clear_new_entry = True
        st.rerun()
    else:
        st.warning("할 일 제목을 입력해주세요.")

st.divider()

todos = load_todos()
filtered = todos if st.session_state.filter == "전체" else [t for t in todos if t["category"] == st.session_state.filter]

if not filtered:
    message = (
        "할 일이 없습니다. 새로운 할 일을 추가해보세요."
        if not todos
        else f'"{st.session_state.filter}" 카테고리에 해당하는 할 일이 없습니다.'
    )
    st.info(message)

for todo in filtered:
    with st.container(border=True):
        if st.session_state.editing_id == todo["id"]:
            edit_title = st.text_input(
                "할 일 제목 수정", value=todo["title"], key=f"edit_title_{todo['id']}", label_visibility="collapsed"
            )
            c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
            edit_category = c1.selectbox(
                "카테고리 선택",
                CATEGORIES,
                index=CATEGORIES.index(todo["category"]),
                key=f"edit_cat_{todo['id']}",
                label_visibility="collapsed",
            )
            had_due = todo["dueAt"] is not None
            edit_use_due = c2.checkbox("마감 설정", value=had_due, key=f"edit_use_due_{todo['id']}")
            prev_due = datetime.fromisoformat(todo["dueAt"]) if had_due else datetime.combine(date.today(), time(9, 0))
            edit_date = c3.date_input(
                "마감 날짜 수정", value=prev_due.date(), key=f"edit_date_{todo['id']}", label_visibility="collapsed"
            )
            edit_time = c4.time_input(
                "마감 시간 수정", value=prev_due.time(), key=f"edit_time_{todo['id']}", label_visibility="collapsed"
            )

            save_col, cancel_col = st.columns(2)
            if save_col.button("저장", key=f"save_{todo['id']}", use_container_width=True):
                due_at = datetime.combine(edit_date, edit_time).isoformat(timespec="minutes") if edit_use_due else None
                if update_todo(todo["id"], {"title": edit_title, "category": edit_category, "dueAt": due_at}):
                    st.session_state.editing_id = None
                    st.rerun()
                else:
                    st.warning("할 일 제목을 입력해주세요.")
            if cancel_col.button("취소", key=f"cancel_{todo['id']}", use_container_width=True):
                st.session_state.editing_id = None
                st.rerun()
        else:
            cols = st.columns([0.06, 0.46, 0.18, 0.12, 0.09, 0.09])

            completed = cols[0].checkbox(
                "완료 체크", value=todo["completed"], key=f"chk_{todo['id']}", label_visibility="collapsed"
            )
            if completed != todo["completed"]:
                toggle_completed(todo["id"])
                st.rerun()

            title_class = "todo-title completed" if todo["completed"] else "todo-title"
            cols[1].markdown(f'<span class="{title_class}">{todo["title"]}</span>', unsafe_allow_html=True)

            due_str = format_due(todo["dueAt"])
            if due_str:
                overdue_class = " overdue" if is_overdue(todo) else ""
                suffix = " (지남)" if is_overdue(todo) else ""
                cols[2].markdown(
                    f'<span class="todo-due{overdue_class}">마감 {due_str}{suffix}</span>', unsafe_allow_html=True
                )

            text_c, bg_c, text_dark, bg_dark = CATEGORY_COLORS[todo["category"]]
            cols[3].markdown(
                f'<span class="cat-badge" style="color:{text_c};background:{bg_c};">{todo["category"]}</span>',
                unsafe_allow_html=True,
            )

            if cols[4].button("수정", key=f"edit_{todo['id']}", use_container_width=True):
                st.session_state.editing_id = todo["id"]
                st.rerun()

            with cols[5]:
                with st.popover("삭제", use_container_width=True):
                    st.write(f'"{todo["title"]}" 항목을 삭제할까요?')
                    if st.button("삭제 확인", key=f"confirm_delete_{todo['id']}", use_container_width=True):
                        delete_todo(todo["id"])
                        st.rerun()
