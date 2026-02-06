"""
团队日程日历 UI (Team Calendar View)
=====================================
多人版日历视图，显示团队成员的日程安排。
"""

from __future__ import annotations

import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from task_models import parse_datetime, format_date, format_datetime
from store_org import (
    get_all_tasks_by_date,
    get_all_tasks_by_month,
    load_people,
)


# ==================== 日历网格 ====================


def _get_calendar_days(year: int, month: int) -> List[Optional[datetime]]:
    """
    获取某个月的所有日期（包括前后空白）。
    返回: [None, None, datetime(2025, 2, 1), ..., datetime(2025, 2, 28), None, ...]
    """
    # 当月第一天
    first_day = datetime(year, month, 1)
    # 当月最后一天
    if month == 12:
        last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = datetime(year, month + 1, 1) - timedelta(days=1)
    
    # 当月第一天是星期几（0=周一，6=周日）
    first_weekday = first_day.weekday()
    
    # 构建日历数组
    days = []
    
    # 前面的空白
    for _ in range(first_weekday):
        days.append(None)
    
    # 当月的日期
    current = first_day
    while current <= last_day:
        days.append(current)
        current += timedelta(days=1)
    
    # 补齐到 7 的倍数（6 行 × 7 列 = 42）
    while len(days) < 42:
        days.append(None)
    
    return days


def _render_calendar_grid(year: int, month: int, tasks_by_date: Dict[str, List[Dict]]):
    """渲染日历网格"""
    days = _get_calendar_days(year, month)
    today = datetime.now()
    
    # 星期标题
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    cols = st.columns(7)
    for i, col in enumerate(cols):
        with col:
            st.markdown(f"**{weekdays[i]}**")
    
    # 日期网格
    for week_start in range(0, len(days), 7):
        week_days = days[week_start:week_start + 7]
        cols = st.columns(7)
        
        for i, day in enumerate(week_days):
            with cols[i]:
                if day is None:
                    st.write("")
                else:
                    day_str = format_date(day)
                    is_today = day.date() == today.date()
                    task_count = len(tasks_by_date.get(day_str, []))
                    
                    # 日期按钮文案（Streamlit button 不渲染 Markdown，用纯文本）
                    if is_today:
                        day_label = f"[今天] {day.day}"
                    else:
                        day_label = str(day.day)
                    
                    # 有任务时在按钮上显示标记
                    if task_count > 0:
                        day_label += f" ({task_count})"
                    
                    # 日期按钮
                    button_key = f"day_{day_str}_{year}_{month}"
                    if st.button(
                        day_label,
                        key=button_key,
                        use_container_width=True,
                        help=f"{day_str}\n{task_count} 个任务" if task_count > 0 else day_str,
                    ):
                        st.session_state["selected_date"] = day_str
                        st.rerun()


def _render_month_header(year: int, month: int):
    """渲染月份标题和切换按钮"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("◀ 上月", key=f"prev_month_{year}_{month}"):
            if month == 1:
                st.session_state["calendar_year"] = year - 1
                st.session_state["calendar_month"] = 12
            else:
                st.session_state["calendar_month"] = month - 1
            st.rerun()
    
    with col2:
        month_names = ["一月", "二月", "三月", "四月", "五月", "六月",
                      "七月", "八月", "九月", "十月", "十一月", "十二月"]
        st.markdown(f"### 📅 {year}年{month_names[month - 1]}")
    
    with col3:
        if st.button("下月 ▶", key=f"next_month_{year}_{month}"):
            if month == 12:
                st.session_state["calendar_year"] = year + 1
                st.session_state["calendar_month"] = 1
            else:
                st.session_state["calendar_month"] = month + 1
            st.rerun()


def _render_day_detail(date: str):
    """渲染某一天的详细任务列表"""
    st.markdown("---")
    st.markdown(f"##### 📅 {date} 的任务")
    
    tasks = get_all_tasks_by_date(date)
    
    if not tasks:
        st.info("这一天没有任务安排")
        return
    
    # 按人员分组
    tasks_by_person: Dict[str, List[Dict]] = {}
    for item in tasks:
        person_name = item.get("person_name", "未知")
        if person_name not in tasks_by_person:
            tasks_by_person[person_name] = []
        tasks_by_person[person_name].append(item)
    
    # 显示每个人的任务
    for person_name, person_tasks in tasks_by_person.items():
        st.markdown(f"**👤 {person_name}**")
        
        for item in person_tasks:
            task = item.get("task", {})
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
                time_display = "全天"
            elif start_dt and end_dt:
                if format_date(start_dt) == format_date(end_dt):
                    time_display = f"{start_dt.strftime('%H:%M')} - {end_dt.strftime('%H:%M')}"
                else:
                    time_display = f"{format_datetime(start_dt)} - {format_datetime(end_dt)}"
            else:
                time_display = f"{start_time} - {end_time}"
            
            # 任务卡片
            with st.expander(f"📌 {title} | {time_display}", expanded=False):
                if description:
                    st.text(f"描述：{description}")
                st.caption(f"开始：{start_time}")
                st.caption(f"结束：{end_time}")
        
        st.markdown("---")


# ==================== 主入口 ====================


def render_calendar_view():
    """
    渲染多人版日历视图
    - 显示当前月份
    - 标记有任务的日期
    - 点击日期查看详情
    """
    st.header("📅 团队日程日历")
    st.markdown("查看团队成员的日程安排")
    
    # 初始化月份状态
    today = datetime.now()
    if "calendar_year" not in st.session_state:
        st.session_state["calendar_year"] = today.year
    if "calendar_month" not in st.session_state:
        st.session_state["calendar_month"] = today.month
    
    year = st.session_state["calendar_year"]
    month = st.session_state["calendar_month"]
    
    # 获取当月的所有任务
    tasks_by_date = get_all_tasks_by_month(year, month)
    
    # 月份标题和切换
    _render_month_header(year, month)
    
    # 日历网格
    st.markdown("---")
    _render_calendar_grid(year, month, tasks_by_date)
    
    # 日期详情
    selected_date = st.session_state.get("selected_date")
    if selected_date:
        _render_day_detail(selected_date)
    else:
        # 默认显示今天的任务
        today_str = format_date(today)
        if today_str in tasks_by_date:
            st.markdown("---")
            st.markdown("##### 📅 今天的任务")
            _render_day_detail(today_str)
