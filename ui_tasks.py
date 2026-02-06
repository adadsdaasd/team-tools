"""
任务管理面板 UI (Task Management Panel)
========================================
独立 UI 组件，嵌入到 ui_data_management 的人员详情中。
不直接操作文件——通过 store_org 的 API 读写。
"""

from __future__ import annotations

import streamlit as st
from datetime import datetime, timedelta
from typing import Optional

from task_models import (
    get_tasks_by_date,
    get_tasks_in_range,
    parse_datetime,
    format_datetime,
    format_date,
    extract_date,
    get_task_summary,
)
from store_org import (
    get_person_tasks,
    add_person_task,
    update_person_task,
    delete_person_task,
)


# ==================== 任务列表 ====================


def _render_task_list(person_id: str, date_filter: Optional[str] = None, context: str = "default"):
    """渲染任务列表"""
    tasks = get_person_tasks(person_id)
    events = tasks.get("events", [])
    
    if date_filter:
        if date_filter == "today":
            today = datetime.now().strftime("%Y-%m-%d")
            events = get_tasks_by_date(tasks, today)
        elif date_filter == "this_week":
            today = datetime.now()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            events = get_tasks_in_range(
                tasks,
                week_start.strftime("%Y-%m-%d"),
                week_end.strftime("%Y-%m-%d"),
            )
        elif date_filter == "this_month":
            today = datetime.now()
            month_start = today.replace(day=1)
            if today.month == 12:
                month_end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                month_end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            events = get_tasks_in_range(
                tasks,
                month_start.strftime("%Y-%m-%d"),
                month_end.strftime("%Y-%m-%d"),
            )
        # "all" 或其他情况，显示全部
    
    # 按开始时间排序
    events.sort(key=lambda e: parse_datetime(e.get("start_time", "")) or datetime.min)
    
    if not events:
        st.caption("暂无任务")
        return
    
    for task in events:
        _render_task_item(task, person_id, context)


def _render_task_item(task: dict, person_id: str, context: str = "default"):
    """渲染单个任务项"""
    task_id = task.get("id", "")
    title = task.get("title", "未命名")
    description = task.get("description", "")
    start_time = task.get("start_time", "")
    end_time = task.get("end_time", "")
    all_day = task.get("all_day", False)
    
    # 格式化时间显示
    start_dt = parse_datetime(start_time)
    end_dt = parse_datetime(end_time)
    
    time_display = ""
    if all_day and start_dt:
        time_display = f"{format_date(start_dt)} 全天"
        if end_dt and format_date(end_dt) != format_date(start_dt):
            time_display += f" - {format_date(end_dt)}"
    elif start_dt and end_dt:
        if format_date(start_dt) == format_date(end_dt):
            time_display = f"{format_date(start_dt)} {start_dt.strftime('%H:%M')} - {end_dt.strftime('%H:%M')}"
        else:
            time_display = f"{format_datetime(start_dt)} - {format_datetime(end_dt)}"
    else:
        time_display = f"{start_time} - {end_time}"
    
    # 任务卡片
    with st.expander(f"📌 {title} | {time_display}", expanded=False):
        if description:
            st.text(f"描述：{description}")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑 删除", key=f"del_task_{person_id}_{task_id}_{context}"):
                if delete_person_task(person_id, task_id):
                    st.success("已删除")
                    st.rerun()
                else:
                    st.error("删除失败")
        
        with col2:
            # 编辑功能（简化版：只允许编辑描述）
            new_description = st.text_area(
                "编辑描述",
                value=description,
                key=f"edit_desc_{person_id}_{task_id}_{context}",
                height=60,
            )
            if new_description != description:
                if st.button("💾 保存", key=f"save_desc_{person_id}_{task_id}_{context}"):
                    if update_person_task(person_id, task_id, {"description": new_description}):
                        st.success("已保存")
                        st.rerun()
                    else:
                        st.error("保存失败")


# ==================== 添加任务表单 ====================


def _render_add_task_form(person_id: str, context: str = "default"):
    """渲染添加任务表单"""
    st.markdown("---")
    st.markdown("###### ➕ 添加新任务")
    
    with st.form(key=f"add_task_form_{person_id}_{context}"):
        title = st.text_input("任务标题", placeholder="例：项目评审会议", key=f"task_title_{person_id}_{context}")
        
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("开始日期", value=datetime.now(), key=f"task_start_date_{person_id}_{context}")
        with col2:
            end_date = st.date_input("结束日期", value=datetime.now(), key=f"task_end_date_{person_id}_{context}")
        
        all_day = st.checkbox("全天事件", value=False, key=f"task_all_day_{person_id}_{context}")
        
        start_time = None
        end_time = None
        
        if not all_day:
            col3, col4 = st.columns(2)
            with col3:
                start_time_input = st.time_input("开始时间", value=datetime.now().time(), key=f"task_start_time_{person_id}_{context}")
                start_time = datetime.combine(start_date, start_time_input)
            with col4:
                end_time_input = st.time_input("结束时间", value=(datetime.now() + timedelta(hours=2)).time(), key=f"task_end_time_{person_id}_{context}")
                end_time = datetime.combine(end_date, end_time_input)
        else:
            # 全天事件：开始时间 00:00:00，结束时间 23:59:59
            start_time = datetime.combine(start_date, datetime.min.time())
            end_time = datetime.combine(end_date, datetime.max.time())
        
        description = st.text_area("任务描述（可选）", placeholder="详细说明...", height=80, key=f"task_desc_{person_id}_{context}")
        
        submitted = st.form_submit_button("➕ 添加任务", use_container_width=True)
    
    if submitted:
        if not title.strip():
            st.warning("⚠️ 请输入任务标题")
            return
        
        if start_time and end_time and end_time < start_time:
            st.warning("⚠️ 结束时间不能早于开始时间")
            return
        
        start_time_str = format_datetime(start_time) if start_time else ""
        end_time_str = format_datetime(end_time) if end_time else ""
        
        task_id = add_person_task(
            person_id=person_id,
            title=title.strip(),
            start_time=start_time_str,
            end_time=end_time_str,
            description=description.strip(),
            all_day=all_day,
        )
        
        if task_id:
            st.success("✅ 任务已添加")
            st.rerun()
        else:
            st.error("❌ 添加失败")


# ==================== 主入口 ====================


def render_tasks_panel(person_id: str, context: str = "default"):
    """
    渲染任务管理面板
    
    Args:
        person_id: 人员 ID（个人版传入 self_person_id）
        context: 上下文标识（用于生成唯一 key）
    """
    st.markdown("---")
    st.markdown("##### 📅 我的任务")
    
    # 任务摘要
    tasks = get_person_tasks(person_id)
    summary = get_task_summary(tasks)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总任务数", summary["total_count"])
    with col2:
        st.metric("全天事件", summary["all_day_count"])
    with col3:
        st.metric("定时任务", summary["timed_count"])
    
    # 筛选标签
    st.markdown("---")
    filter_options = {
        "today": "今天",
        "this_week": "本周",
        "this_month": "本月",
        "all": "全部",
    }
    
    selected_filter = st.radio(
        "筛选",
        options=list(filter_options.keys()),
        format_func=lambda x: filter_options[x],
        horizontal=True,
        key=f"task_filter_{person_id}_{context}",
    )
    
    # 任务列表
    st.markdown("---")
    _render_task_list(
        person_id,
        date_filter=selected_filter if selected_filter != "all" else None,
        context=context,
    )
    
    # 添加任务表单
    _render_add_task_form(person_id, context)
