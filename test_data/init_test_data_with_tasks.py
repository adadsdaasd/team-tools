# -*- coding: utf-8 -*-
"""
初始化测试数据（包含任务）
运行: python init_test_data_with_tasks.py
"""

import sys
import os
import json
from datetime import datetime, timedelta

# 添加父目录到路径
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from store_org import (
    upsert_person,
    create_group,
    add_person_to_group,
    add_person_task,
)
from task_models import format_datetime

print("=" * 60)
print("初始化测试数据（包含任务）")
print("=" * 60)

# 创建测试小组
print("\n1. 创建测试小组...")
group_id = create_group("测试团队", "用于功能测试的虚拟团队")
print(f"   [OK] 小组创建成功 (ID: {group_id})")

# 测试人员数据
test_people = [
    {
        "姓名": "李明",
        "电话": "13812345678",
        "邮箱": "liming@example.com",
        "学历": "硕士",
        "学校": "清华大学",
        "专业": "计算机科学与技术",
        "工作经历": "阿里巴巴高级算法工程师(2019-至今)",
        "工作年限": "5年",
        "技能特长": "Python, 机器学习, 推荐系统, TensorFlow, Spark",
        "个人优势": "扎实的算法基础和丰富的工业界经验，推荐系统领域专家",
        "未来规划": "成为AI算法领域技术专家，带领更大团队",
    },
    {
        "姓名": "王芳",
        "电话": "13611112222",
        "邮箱": "wangfang@tencent.com",
        "学历": "本科",
        "学校": "北京大学",
        "专业": "软件工程",
        "工作经历": "腾讯前端开发工程师(2021-至今)",
        "工作年限": "3年",
        "技能特长": "React, Vue, TypeScript, 微信小程序, CSS",
        "个人优势": "精通现代前端框架，良好的用户体验意识，快速学习能力强",
        "未来规划": "成为前端技术专家并探索全栈发展",
    },
    {
        "姓名": "张伟",
        "电话": "13987654321",
        "邮箱": "zhangwei@cas.cn",
        "学历": "博士",
        "学校": "中国科学院",
        "专业": "人工智能",
        "工作经历": "华为AI研究院副教授(2018-至今)",
        "工作年限": "8年",
        "技能特长": "深度学习, NLP, PyTorch, 论文写作, 科研项目管理",
        "个人优势": "NLP领域深厚积累，高水平论文发表能力，科研项目管理经验丰富",
        "未来规划": "在学术领域继续深耕并培养优秀学生",
    },
]

print("\n2. 导入人员数据...")
person_ids = []
for profile in test_people:
    person_id, is_new = upsert_person(
        profile_data=profile,
        source="test_init",
        group_id=group_id,
        membership_fields={"role": "成员"},
    )
    person_ids.append(person_id)
    person_name = profile["姓名"]
    status = "新建" if is_new else "更新"
    print(f"   [OK] {person_name} ({status}, ID: {person_id})")

print("\n3. 添加示例任务...")
today = datetime.now()

# 为每个人添加不同的任务
tasks_per_person = [
    [
        {
            "title": "项目评审会议",
            "description": "讨论Q1项目进展和下一步计划",
            "days_offset": 1,
            "duration_hours": 2,
            "all_day": False,
        },
        {
            "title": "技术分享会",
            "description": "分享推荐系统最新实践",
            "days_offset": 3,
            "duration_hours": 1.5,
            "all_day": False,
        },
        {
            "title": "出差杭州",
            "description": "参加技术大会",
            "days_offset": 7,
            "duration_days": 2,
            "all_day": True,
        },
    ],
    [
        {
            "title": "前端技术评审",
            "description": "评审新组件库设计方案",
            "days_offset": 2,
            "duration_hours": 1.5,
            "all_day": False,
        },
        {
            "title": "团队聚餐",
            "description": "月度团队聚餐活动",
            "days_offset": 5,
            "duration_hours": 2,
            "all_day": False,
        },
        {
            "title": "小程序上线",
            "description": "新版本小程序正式上线",
            "days_offset": 8,
            "duration_hours": 0,
            "all_day": True,
        },
    ],
    [
        {
            "title": "学术会议",
            "description": "参加NLP领域国际会议",
            "days_offset": 4,
            "duration_days": 3,
            "all_day": True,
        },
        {
            "title": "论文评审",
            "description": "评审学生提交的论文初稿",
            "days_offset": 6,
            "duration_hours": 3,
            "all_day": False,
        },
        {
            "title": "项目汇报",
            "description": "向领导汇报项目进展",
            "days_offset": 10,
            "duration_hours": 1,
            "all_day": False,
        },
    ],
]

for i, person_id in enumerate(person_ids):
    person_name = test_people[i]["姓名"]
    tasks = tasks_per_person[i]
    
    for task_template in tasks:
        title = task_template["title"]
        description = task_template["description"]
        days_offset = task_template["days_offset"]
        
        start_date = today + timedelta(days=days_offset)
        
        if task_template.get("all_day") or "duration_days" in task_template:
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
        
        task_id = add_person_task(
            person_id=person_id,
            title=title,
            start_time=start_time_str,
            end_time=end_time_str,
            description=description,
            all_day=all_day,
        )
        
        if task_id:
            print(f"   [OK] {person_name}: {title} ({start_time_str[:10]})")

print("\n" + "=" * 60)
print("初始化完成！")
print("=" * 60)
print("\n测试数据概览：")
print(f"  - 小组: 1 个（测试团队）")
print(f"  - 人员: {len(test_people)} 人")
print(f"  - 任务: 每人 3 个任务，共 {len(test_people) * 3} 个任务")
print("\n现在可以测试以下功能：")
print("1. 个人版 - 数据管理 Tab - 查看'我的任务'（需要先绑定身份）")
print("2. 多人版 - 团队日程 Tab - 查看日历")
print("3. 多人版 - 数据管理 Tab - 查看人员详情中的任务面板")
