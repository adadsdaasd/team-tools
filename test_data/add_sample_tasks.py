# -*- coding: utf-8 -*-
"""
为测试数据添加示例任务
运行: python add_sample_tasks.py
"""

import sys
import os
from datetime import datetime, timedelta

# 添加父目录到路径，以便导入模块
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from store_org import load_org_store, get_person_by_id, add_person_task
from task_models import format_datetime

print("=" * 60)
print("为测试数据添加示例任务")
print("=" * 60)

# 加载 OrgStore
store = load_org_store()
people = store.get("people", [])

if not people:
    print("\n[WARN] 没有找到人员数据，请先导入数据！")
    print("建议步骤：")
    print("1. 运行应用")
    print("2. 切换到多人版模式")
    print("3. 在侧边栏导入 test_data/team_5_members.xlsx")
    print("4. 然后重新运行此脚本")
    sys.exit(1)

print(f"\n找到 {len(people)} 个人员")

# 为每个人添加一些示例任务
today = datetime.now()

sample_tasks = [
    {
        "title": "项目评审会议",
        "description": "讨论Q1项目进展和下一步计划",
        "days_offset": 2,  # 2天后
        "duration_hours": 2,
        "all_day": False,
    },
    {
        "title": "技术分享会",
        "description": "分享最新的技术趋势和实践经验",
        "days_offset": 5,
        "duration_hours": 1.5,
        "all_day": False,
    },
    {
        "title": "团队聚餐",
        "description": "月度团队聚餐活动",
        "days_offset": 7,
        "duration_hours": 2,
        "all_day": False,
    },
    {
        "title": "出差北京",
        "description": "参加技术大会和客户拜访",
        "days_offset": 10,
        "duration_days": 3,  # 持续3天
        "all_day": True,
    },
    {
        "title": "月度总结",
        "description": "整理本月工作总结和下月计划",
        "days_offset": 15,
        "duration_hours": 0,
        "all_day": True,
    },
]

added_count = 0

for person in people:
    person_id = person.get("id")
    person_name = person.get("name", "未知")
    
    print(f"\n处理: {person_name} (ID: {person_id})")
    
    # 为每个人添加示例任务
    for i, task_template in enumerate(sample_tasks):
        title = task_template["title"]
        description = task_template["description"]
        days_offset = task_template["days_offset"]
        
        # 计算开始时间
        start_date = today + timedelta(days=days_offset)
        
        if task_template.get("all_day"):
            # 全天事件
            start_time = datetime.combine(start_date.date(), datetime.min.time())
            duration_days = task_template.get("duration_days", 1)
            end_time = datetime.combine(
                (start_date + timedelta(days=duration_days - 1)).date(),
                datetime.max.time()
            )
            all_day = True
        else:
            # 定时事件
            start_time = datetime.combine(start_date.date(), datetime(2025, 1, 1, 14, 0).time())
            duration_hours = task_template.get("duration_hours", 2)
            end_time = start_time + timedelta(hours=duration_hours)
            all_day = False
        
        start_time_str = format_datetime(start_time)
        end_time_str = format_datetime(end_time)
        
        # 添加任务
        task_id = add_person_task(
            person_id=person_id,
            title=title,
            start_time=start_time_str,
            end_time=end_time_str,
            description=description,
            all_day=all_day,
        )
        
        if task_id:
            added_count += 1
            print(f"  [OK] 添加任务: {title} ({start_time_str[:10]})")
        else:
            print(f"  [ERROR] 添加任务失败: {title}")

print("\n" + "=" * 60)
print(f"完成！共添加 {added_count} 个任务")
print("=" * 60)
print("\n现在可以测试以下功能：")
print("1. 个人版 - 数据管理 Tab - 查看'我的任务'")
print("2. 多人版 - 团队日程 Tab - 查看日历")
print("3. 多人版 - 数据管理 Tab - 查看人员详情中的任务面板")
