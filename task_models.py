"""
任务/日程模型层 (Task & Schedule Models)
=========================================
纯函数，不依赖 Streamlit / 不做文件读写。
职责：数据结构定义、时间处理、查询过滤、计算。
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple


# ==================== 常量 ====================

# 任务 ID 前缀
TASK_ID_PREFIX = "t_"

# 时间格式
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
DATE_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


# ==================== 工具函数 ====================

def _now() -> str:
    """当前时间戳"""
    return datetime.now().strftime(TIME_FORMAT)


def _today() -> str:
    """今天的日期"""
    return datetime.now().strftime(DATE_FORMAT)


def _new_task_id() -> str:
    """生成新的任务 ID"""
    return f"{TASK_ID_PREFIX}{uuid.uuid4().hex[:8]}"


# ==================== 数据结构 ====================

def empty_tasks() -> Dict[str, Any]:
    """创建空的 tasks 结构"""
    return {
        "events": [],
        "updated_at": _now(),
    }


def ensure_tasks(person: Dict[str, Any]) -> Dict[str, Any]:
    """
    确保 person 拥有合法的 tasks 字段。
    若缺失/格式异常则补齐，返回 person（原地修改）。
    """
    tasks = person.get("tasks")
    if not isinstance(tasks, dict):
        person["tasks"] = empty_tasks()
    else:
        if not isinstance(tasks.get("events"), list):
            tasks["events"] = []
        if "updated_at" not in tasks:
            tasks["updated_at"] = _now()
    return person


# ==================== 时间处理 ====================

def parse_datetime(value: Any) -> Optional[datetime]:
    """
    解析时间字符串为 datetime 对象。
    支持格式：
    - "YYYY-MM-DD HH:MM:SS"
    - "YYYY-MM-DD"
    """
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        # 尝试完整格式
        try:
            return datetime.strptime(s, TIME_FORMAT)
        except ValueError:
            pass
        # 尝试日期格式
        try:
            return datetime.strptime(s, DATE_FORMAT)
        except ValueError:
            pass
    return None


def format_datetime(dt: datetime) -> str:
    """格式化 datetime 为字符串"""
    return dt.strftime(TIME_FORMAT)


def format_date(dt: datetime) -> str:
    """格式化 datetime 为日期字符串"""
    return dt.strftime(DATE_FORMAT)


def is_all_day_task(start_time: str, end_time: str) -> bool:
    """
    判断是否全天事件。
    规则：开始时间为 00:00:00，结束时间为 23:59:59，且在同一天。
    """
    start_dt = parse_datetime(start_time)
    end_dt = parse_datetime(end_time)
    if not start_dt or not end_dt:
        return False
    
    start_date = start_dt.date()
    end_date = end_dt.date()
    
    if start_date != end_date:
        return False
    
    return (
        start_dt.hour == 0 and start_dt.minute == 0 and start_dt.second == 0
        and end_dt.hour == 23 and end_dt.minute == 59 and end_dt.second == 59
    )


def get_date_range(start_time: str, end_time: str) -> List[str]:
    """
    获取任务覆盖的日期范围列表。
    返回: ["YYYY-MM-DD", ...]
    """
    start_dt = parse_datetime(start_time)
    end_dt = parse_datetime(end_time)
    if not start_dt or not end_dt:
        return []
    
    dates = []
    current = start_dt.date()
    end_date = end_dt.date()
    
    while current <= end_date:
        dates.append(current.strftime(DATE_FORMAT))
        current += timedelta(days=1)
    
    return dates


def extract_date(datetime_str: str) -> str:
    """从日期时间字符串中提取日期部分"""
    dt = parse_datetime(datetime_str)
    if dt:
        return format_date(dt)
    return ""


# ==================== 查询/过滤 ====================

def get_tasks_by_date(tasks: Dict[str, Any], date: str) -> List[Dict[str, Any]]:
    """
    获取某一天的所有任务。
    date: "YYYY-MM-DD"
    """
    events = tasks.get("events", [])
    if not events:
        return []
    
    target_date = date
    result = []
    
    for event in events:
        start_time = event.get("start_time", "")
        end_time = event.get("end_time", "")
        
        # 获取任务覆盖的日期范围
        date_range = get_date_range(start_time, end_time)
        if target_date in date_range:
            result.append(event)
    
    return result


def get_tasks_by_month(tasks: Dict[str, Any], year: int, month: int) -> List[Dict[str, Any]]:
    """
    获取某个月的所有任务。
    year: 年份（如 2025）
    month: 月份（1-12）
    """
    events = tasks.get("events", [])
    if not events:
        return []
    
    result = []
    target_start = datetime(year, month, 1)
    if month == 12:
        target_end = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        target_end = datetime(year, month + 1, 1) - timedelta(days=1)
    
    for event in events:
        start_time = event.get("start_time", "")
        end_time = event.get("end_time", "")
        
        start_dt = parse_datetime(start_time)
        end_dt = parse_datetime(end_time)
        
        if not start_dt or not end_dt:
            continue
        
        # 检查任务是否与目标月份有重叠
        if start_dt <= target_end and end_dt >= target_start:
            result.append(event)
    
    return result


def get_tasks_in_range(tasks: Dict[str, Any], start_date: str, end_date: str) -> List[Dict[str, Any]]:
    """
    获取日期范围内的所有任务。
    start_date, end_date: "YYYY-MM-DD"
    """
    events = tasks.get("events", [])
    if not events:
        return []
    
    start_dt = parse_datetime(start_date)
    end_dt = parse_datetime(end_date)
    if not start_dt or not end_dt:
        return []
    
    # end_date 应该是当天的结束时间
    end_dt = datetime.combine(end_dt.date(), datetime.max.time())
    
    result = []
    for event in events:
        event_start = parse_datetime(event.get("start_time", ""))
        event_end = parse_datetime(event.get("end_time", ""))
        
        if not event_start or not event_end:
            continue
        
        # 检查任务是否与日期范围有重叠
        if event_start <= end_dt and event_end >= start_dt:
            result.append(event)
    
    return result


def filter_tasks_by_person(people: List[Dict[str, Any]], date: str) -> List[Dict[str, Any]]:
    """
    获取某一天所有人的任务。
    返回: [{person_id, person_name, task}, ...]
    """
    result = []
    for person in people:
        person_id = person.get("id", "")
        person_name = person.get("name", "未知")
        tasks = person.get("tasks", {})
        
        day_tasks = get_tasks_by_date(tasks, date)
        for task in day_tasks:
            result.append({
                "person_id": person_id,
                "person_name": person_name,
                "task": task,
            })
    
    return result


# ==================== 计算 ====================

def count_tasks_by_month(tasks: Dict[str, Any], year: int, month: int) -> int:
    """统计某个月的任务数"""
    return len(get_tasks_by_month(tasks, year, month))


def get_busy_days(tasks: Dict[str, Any], year: int, month: int) -> List[str]:
    """
    获取某个月有任务的日期列表。
    返回: ["YYYY-MM-DD", ...]
    """
    month_tasks = get_tasks_by_month(tasks, year, month)
    busy_dates = set()
    
    for task in month_tasks:
        start_time = task.get("start_time", "")
        end_time = task.get("end_time", "")
        date_range = get_date_range(start_time, end_time)
        
        # 只保留目标月份的日期
        for date_str in date_range:
            dt = parse_datetime(date_str)
            if dt and dt.year == year and dt.month == month:
                busy_dates.add(date_str)
    
    return sorted(list(busy_dates))


def has_conflict(task1: Dict[str, Any], task2: Dict[str, Any]) -> bool:
    """
    检查两个任务是否时间冲突。
    冲突定义：时间有重叠。
    """
    start1 = parse_datetime(task1.get("start_time", ""))
    end1 = parse_datetime(task1.get("end_time", ""))
    start2 = parse_datetime(task2.get("start_time", ""))
    end2 = parse_datetime(task2.get("end_time", ""))
    
    if not all([start1, end1, start2, end2]):
        return False
    
    # 检查是否有重叠
    return start1 < end2 and start2 < end1


def get_task_summary(tasks: Dict[str, Any], date: Optional[str] = None) -> Dict[str, Any]:
    """
    任务摘要统计。
    date: 如果提供，只统计该日期的任务；否则统计全部。
    """
    events = tasks.get("events", [])
    
    if date:
        events = get_tasks_by_date(tasks, date)
    
    all_day_count = sum(1 for e in events if e.get("all_day", False))
    timed_count = len(events) - all_day_count
    
    return {
        "total_count": len(events),
        "all_day_count": all_day_count,
        "timed_count": timed_count,
        "last_updated": tasks.get("updated_at", ""),
    }


# ==================== 任务构建 ====================

def build_task(
    title: str,
    start_time: str,
    end_time: str,
    description: str = "",
    all_day: bool = False,
) -> Dict[str, Any]:
    """
    构建一个任务事件。
    """
    # 如果是全天事件，确保时间格式正确
    if all_day:
        start_dt = parse_datetime(start_time)
        end_dt = parse_datetime(end_time)
        if start_dt and end_dt:
            # 设置为当天的开始和结束
            start_time = datetime.combine(start_dt.date(), datetime.min.time()).strftime(TIME_FORMAT)
            end_time = datetime.combine(end_dt.date(), datetime.max.time()).strftime(TIME_FORMAT)
    
    return {
        "id": _new_task_id(),
        "title": title,
        "description": description,
        "start_time": start_time,
        "end_time": end_time,
        "all_day": all_day,
        "created_at": _now(),
        "updated_at": _now(),
    }
