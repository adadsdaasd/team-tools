# 任务/日程管理功能实现计划

## 📋 功能概述

### 核心需求

1. **个人版**：每个人可以增加要干的事的时间（任务/日程）
2. **数据同步**：个人版的任务自动同步到多人版中
3. **多人版日历**：
   - 根据系统当前时间显示一个月的时间线
   - 显示哪个月有人有事（可视化标记）
   - 可以点开任意一天，查看详细的：都有谁有事，在什么时候有事

---

## 🎯 设计原则

- **分层设计**：遵循现有架构（Store → Models → UI）
- **数据统一**：个人版任务 = 多人版中"我自己"的任务
- **事件模型**：参考 `performance` 的设计，采用事件列表结构
- **可扩展**：未来支持任务分类、优先级、提醒等功能

---

## 📊 数据模型设计

### 1. Schema 版本升级

- **当前版本**：`SCHEMA_VERSION = 3`（绩效功能）
- **新版本**：`SCHEMA_VERSION = 4`（任务/日程功能）

### 2. Person 数据结构扩展

在 `store_org.py` 的 `people[]` 每个 `person` 中新增 `tasks` 字段：

```json
{
  "id": "p1",
  "name": "张三",
  "phone": "138...",
  "profile": { "...": "..." },
  "memberships": [ ... ],
  "performance": { ... },
  "tasks": {
    "events": [
      {
        "id": "t_abc123",
        "title": "项目评审会议",
        "description": "讨论Q1项目进展",
        "start_time": "2025-02-15 14:00:00",
        "end_time": "2025-02-15 16:00:00",
        "all_day": false,
        "created_at": "2025-02-10 10:00:00",
        "updated_at": "2025-02-10 10:00:00"
      },
      {
        "id": "t_def456",
        "title": "出差北京",
        "description": "参加技术大会",
        "start_time": "2025-02-20 00:00:00",
        "end_time": "2025-02-22 23:59:59",
        "all_day": true,
        "created_at": "2025-02-08 15:00:00",
        "updated_at": "2025-02-08 15:00:00"
      }
    ],
    "updated_at": "2025-02-10 10:00:00"
  }
}
```

### 3. 任务事件字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `id` | string | ✅ | 唯一标识（格式：`t_` + 8位hex） |
| `title` | string | ✅ | 任务/事件标题 |
| `description` | string | ❌ | 详细描述（可选） |
| `start_time` | string | ✅ | 开始时间（格式：`YYYY-MM-DD HH:MM:SS`） |
| `end_time` | string | ✅ | 结束时间（格式：`YYYY-MM-DD HH:MM:SS`） |
| `all_day` | boolean | ✅ | 是否全天事件（true=全天，false=具体时间） |
| `created_at` | string | ✅ | 创建时间 |
| `updated_at` | string | ✅ | 最后更新时间 |

**未来扩展字段**（v4.1+）：
- `category`: 分类（工作/个人/会议/出差等）
- `priority`: 优先级（高/中/低）
- `reminder`: 提醒时间
- `group_id`: 关联的小组（可选）

---

## 🏗️ 架构设计

### 文件结构

```
vibecoding/
  task_models.py          # 🆕 任务模型层（纯函数，数据结构/计算/过滤）
  task_models.py          # 🆕 任务模型层（纯函数，数据结构/计算/过滤）
  ui_tasks.py             # 🆕 个人版任务管理 UI
  ui_calendar.py          # 🆕 多人版日历 UI
  store_org.py            # ✏️ 扩展：任务 CRUD API + Schema v4 迁移
  ui_data_management.py   # ✏️ 扩展：嵌入任务管理面板
  self_config.py          # ✏️ 无需修改（个人版同步逻辑已存在）
```

### 模块关系图

```mermaid
flowchart TD
    App[app.py<br/>主入口] --> DataMgmt[ui_data_management.py<br/>数据管理]
    App --> CalendarTab[ui_calendar.py<br/>团队日程 Tab]
    
    DataMgmt --> TasksUI[ui_tasks.py<br/>任务管理面板]
    DataMgmt --> StoreOrg[store_org.py<br/>存储层]
    
    TasksUI --> TaskModels[task_models.py<br/>任务模型]
    TasksUI --> StoreOrg
    
    CalendarTab --> TaskModels
    CalendarTab --> StoreOrg
    
    StoreOrg --> TaskModels
    
    SelfConfig[self_config.py<br/>个人版绑定] --> StoreOrg
    
    style TasksUI fill:#e1f5ff
    style CalendarTab fill:#e1f5ff
    style TaskModels fill:#fff4e1
    style StoreOrg fill:#ffe1f5
```

### 数据流图

```mermaid
sequenceDiagram
    participant User as 用户（个人版）
    participant TasksUI as ui_tasks.py
    participant StoreOrg as store_org.py
    participant OrgStore as user_profiles_multi.json
    participant CalendarUI as ui_calendar.py
    participant Viewer as 用户（多人版）
    
    User->>TasksUI: 添加任务
    TasksUI->>StoreOrg: add_person_task(self_person_id, ...)
    StoreOrg->>OrgStore: 更新 person.tasks
    OrgStore-->>StoreOrg: 保存成功
    
    Viewer->>CalendarUI: 查看日历
    CalendarUI->>StoreOrg: get_all_tasks_by_month(year, month)
    StoreOrg->>OrgStore: 读取所有 person.tasks
    OrgStore-->>StoreOrg: 返回任务数据
    StoreOrg-->>CalendarUI: 返回聚合任务
    CalendarUI-->>Viewer: 显示日历视图
```

### 分层职责

```
┌─────────────────────────────────────────┐
│ UI Layer (Streamlit)                    │
│  - ui_tasks.py: 个人版任务管理          │
│  - ui_calendar.py: 多人版日历视图       │
│  - ui_data_management.py: 嵌入任务面板   │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│ Store Layer (JSON 读写)                 │
│  - store_org.py: 任务 CRUD API          │
│  - self_config.py: 个人版同步逻辑       │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│ Models Layer (纯函数)                    │
│  - task_models.py: 数据结构/计算/过滤   │
└──────────────────────────────────────────┘
```

---

## 📝 详细实现计划

### Phase 1: 数据模型层 (`task_models.py`)

#### 1.1 常量定义

```python
# 任务 ID 前缀
TASK_ID_PREFIX = "t_"

# 时间格式
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
```

#### 1.2 数据结构函数

- `empty_tasks()` → 返回空的 tasks 结构
- `ensure_tasks(person)` → 确保 person 有合法的 tasks 字段

#### 1.3 时间处理函数

- `parse_datetime(value)` → 解析时间字符串
- `format_datetime(dt)` → 格式化时间
- `is_all_day_task(start, end)` → 判断是否全天事件
- `get_date_range(start_time, end_time)` → 获取日期范围列表

#### 1.4 查询/过滤函数

- `get_tasks_by_date(tasks, date)` → 获取某一天的所有任务
- `get_tasks_by_month(tasks, year, month)` → 获取某个月的所有任务
- `get_tasks_in_range(tasks, start_date, end_date)` → 获取日期范围内的任务
- `filter_tasks_by_person(people, date)` → 获取某一天所有人的任务

#### 1.5 计算函数

- `count_tasks_by_month(tasks, year, month)` → 统计某个月的任务数
- `get_busy_days(tasks, year, month)` → 获取某个月有任务的日期列表
- `has_conflict(task1, task2)` → 检查两个任务是否时间冲突

---

### Phase 2: 存储层扩展 (`store_org.py`)

#### 2.1 Schema 版本升级

- `SCHEMA_VERSION = 4`
- `_migrate_v3_to_v4()` → 为所有 person 添加 `tasks` 字段

#### 2.2 任务 CRUD API

```python
# 获取任务
get_person_tasks(person_id: str) -> Dict
  → 返回 person.tasks 字段

# 添加任务
add_person_task(
    person_id: str,
    title: str,
    description: str,
    start_time: str,
    end_time: str,
    all_day: bool = False
) -> Optional[str]
  → 返回 task_id

# 更新任务
update_person_task(
    person_id: str,
    task_id: str,
    updates: Dict
) -> bool

# 删除任务
delete_person_task(person_id: str, task_id: str) -> bool

# 批量查询（日历用）
get_all_tasks_by_date(date: str) -> List[Dict]
  → 返回 [{person_id, person_name, task}, ...]

get_all_tasks_by_month(year: int, month: int) -> Dict[str, List[Dict]]
  → 返回 {date: [{person_id, person_name, task}, ...]}
```

#### 2.3 个人版同步逻辑（`self_config.py`）

- `save_self_profile()` 已存在，**无需修改**
- 个人版保存时，任务会自动同步（因为个人版 = OrgStore 中的 person）

---

### Phase 3: UI 层 - 个人版任务管理 (`ui_tasks.py`)

#### 3.1 主入口函数

```python
def render_tasks_panel(person_id: str, context: str = "default"):
    """
    渲染任务管理面板
    - person_id: 人员 ID（个人版传入 self_person_id）
    - context: 上下文标识（用于生成唯一 key）
    """
```

#### 3.2 子组件

- `_render_task_list(person_id, date=None)` → 任务列表（可选日期过滤）
- `_render_add_task_form(person_id, context)` → 添加任务表单
- `_render_task_item(task, person_id, context)` → 单个任务项（编辑/删除）

#### 3.3 UI 布局

```
┌─────────────────────────────────────┐
│ 📅 我的任务                          │
├─────────────────────────────────────┤
│ [今天] [本周] [本月] [全部]         │ ← 筛选标签
├─────────────────────────────────────┤
│ 📌 项目评审会议                      │
│   2025-02-15 14:00 - 16:00          │
│   讨论Q1项目进展                     │
│   [编辑] [删除]                      │
├─────────────────────────────────────┤
│ ➕ 添加新任务                        │
│   标题: [___________]                │
│   描述: [___________]                │
│   开始: [日期选择] [时间选择]        │
│   结束: [日期选择] [时间选择]        │
│   ☑️ 全天事件                        │
│   [添加任务]                         │
└─────────────────────────────────────┘
```

#### 3.4 表单字段

- **标题**：`st.text_input`（必填）
- **描述**：`st.text_area`（可选）
- **开始时间**：
  - `st.date_input`（日期）
  - `st.time_input`（时间，如果非全天）
- **结束时间**：
  - `st.date_input`（日期）
  - `st.time_input`（时间，如果非全天）
- **全天事件**：`st.checkbox`
- **提交按钮**：`st.form_submit_button`

---

### Phase 4: UI 层 - 多人版日历 (`ui_calendar.py`)

#### 4.1 主入口函数

```python
def render_calendar_view():
    """
    渲染多人版日历视图
    - 显示当前月份
    - 标记有任务的日期
    - 点击日期查看详情
    """
```

#### 4.2 子组件

- `_render_month_header(year, month)` → 月份标题 + 切换按钮
- `_render_calendar_grid(year, month)` → 日历网格（7列 × 5-6行）
- `_render_day_cell(date, tasks_count, is_today)` → 单个日期单元格
- `_render_day_detail(date)` → 日期详情弹窗/展开区

#### 4.3 UI 布局

```
┌─────────────────────────────────────────────────────────┐
│ 📅 团队日程日历                    [◀ 上月] [下月 ▶]   │
├─────────────────────────────────────────────────────────┤
│ 日  一  二  三  四  五  六                              │
├─────────────────────────────────────────────────────────┤
│    1   2   3   4   5   6                                │
│  7   8  [9] 10  11  12  13                              │ ← [9] 有任务
│ 14  15  16  17  18  19  20                              │
│ 21  22  23  24  25  26  27                              │
│ 28                                                      │
└─────────────────────────────────────────────────────────┘

点击 [9] 后展开：
┌─────────────────────────────────────────────────────────┐
│ 📅 2025-02-09 的任务                                    │
├─────────────────────────────────────────────────────────┤
│ 👤 张三                                                 │
│   📌 项目评审会议                                        │
│      14:00 - 16:00 | 讨论Q1项目进展                     │
│                                                         │
│ 👤 李四                                                 │
│   📌 出差北京                                            │
│      全天 | 参加技术大会                                 │
└─────────────────────────────────────────────────────────┘
```

#### 4.4 日历实现方案

**方案 A：使用 Streamlit 原生组件**

- `st.columns` 创建网格
- `st.button` 作为日期单元格
- `st.expander` 或 `st.session_state` 控制详情展开

**方案 B：使用第三方库**

- `streamlit-calendar`（如果可用）
- 或自定义 HTML/CSS（`st.markdown(unsafe_allow_html=True)`）

**推荐**：方案 A（纯 Streamlit，无额外依赖）

#### 4.5 日期标记逻辑

- **有任务**：单元格背景色不同（如浅蓝色）
- **今天**：边框加粗或特殊颜色
- **任务数量**：在单元格内显示数字徽章（如 `[3]`）

---

### Phase 5: 集成到现有 UI

#### 5.1 个人版集成 (`ui_data_management.py`)

在 `render_single_mode()` 中：

```python
# 在绩效面板之后添加任务面板
render_tasks_panel(self_person_id, context="single_mode")
```

#### 5.2 多人版集成

**选项 A：新增 Tab**

在 `app.py` 的 `func_tab` 中添加：

```python
func_tab1, func_tab2, func_tab3, func_tab4 = st.tabs([
    "📋 数据管理", 
    "🪄 智能填表", 
    "📚 科研表单",
    "📅 团队日程"  # 🆕
])
```

**选项 B：嵌入到数据管理**

在 `ui_data_management.py` 的 `render_multi_mode()` 中添加日历视图。

**推荐**：选项 A（独立 Tab，功能清晰）

#### 5.3 人员详情页集成

在 `_render_person_detail_org_view()` 和 `_render_person_detail_group_view()` 中：

```python
# 在绩效面板之后添加任务面板
render_tasks_panel(person_id, context=f"person_detail_{person_id}")
```

---

## 🔄 数据同步流程

### 个人版 → 多人版

```
用户操作（个人版）
    ↓
ui_tasks.py: add_person_task()
    ↓
store_org.py: add_person_task(self_person_id, ...)
    ↓
OrgStore 更新（user_profiles_multi.json）
    ↓
多人版日历自动显示（实时同步）
```

**关键点**：
- 个人版使用 `self_person_id`（从 `self_config.json` 读取）
- 保存到 OrgStore 的对应 person
- 无需额外同步逻辑（因为数据源统一）

---

## 🎨 UI/UX 设计细节

### 1. 时间选择器

**全天事件**：
- 勾选后，时间选择器隐藏
- `start_time = "YYYY-MM-DD 00:00:00"`
- `end_time = "YYYY-MM-DD 23:59:59"`

**具体时间事件**：
- 显示日期 + 时间选择器
- 验证：`end_time > start_time`

### 2. 日历视图

**月份切换**：
- `st.session_state["calendar_year"]` 和 `st.session_state["calendar_month"]`
- 左右箭头按钮切换

**日期点击**：
- 使用 `st.session_state["selected_date"]` 存储选中日期
- 点击日期后，下方展开详情区

**任务标记**：
- 使用 `st.markdown` + CSS 改变单元格背景色
- 或使用 `st.button` 的 `use_container_width=True` + 自定义样式

### 3. 响应式设计

- **桌面端**：日历网格 7 列，每列宽度适中
- **移动端**：日历网格可能需要调整（参考 `app.py` 的移动端 CSS）

---

## 📦 依赖项

### 新增依赖

**无需新增**：使用 Streamlit 原生组件即可

### 可选依赖（未来）

- `streamlit-calendar`：如果社区有更好的日历组件
- `pandas`：已存在，用于数据处理

---

## 🧪 测试数据

### 测试场景

1. **个人版添加任务**
   - 全天事件
   - 具体时间事件
   - 跨天事件（如出差）

2. **多人版日历**
   - 单人有多个任务
   - 多人同一天有任务
   - 跨月任务显示

3. **数据同步**
   - 个人版添加 → 多人版立即显示
   - 个人版删除 → 多人版立即消失

---

## 🚀 实施步骤（按优先级）

### Step 1: 数据模型层 ✅
1. 创建 `task_models.py`
2. 实现数据结构函数
3. 实现时间处理函数
4. 实现查询/过滤函数

### Step 2: 存储层扩展 ✅
1. 升级 `SCHEMA_VERSION = 4`
2. 实现 `_migrate_v3_to_v4()`
3. 实现任务 CRUD API

### Step 3: 个人版任务管理 UI ✅
1. 创建 `ui_tasks.py`
2. 实现任务列表
3. 实现添加/编辑/删除表单
4. 集成到 `ui_data_management.py`

### Step 4: 多人版日历 UI ✅
1. 创建 `ui_calendar.py`
2. 实现月份切换
3. 实现日历网格
4. 实现日期详情
5. 集成到 `app.py`（新 Tab）

### Step 5: 测试与优化 ✅
1. 测试个人版任务管理
2. 测试多人版日历
3. 测试数据同步
4. 优化 UI/UX

---

## 📋 代码改动清单

### 新建文件

- [ ] `task_models.py`（~300 行）
- [ ] `ui_tasks.py`（~400 行）
- [ ] `ui_calendar.py`（~500 行）

### 修改文件

- [ ] `store_org.py`
  - [ ] `SCHEMA_VERSION = 4`
  - [ ] `_migrate_v3_to_v4()`
  - [ ] `get_person_tasks()`
  - [ ] `add_person_task()`
  - [ ] `update_person_task()`
  - [ ] `delete_person_task()`
  - [ ] `get_all_tasks_by_date()`
  - [ ] `get_all_tasks_by_month()`
  - [ ] `upsert_person()` 初始化 `tasks` 字段

- [ ] `ui_data_management.py`
  - [ ] `render_single_mode()` 添加任务面板
  - [ ] `_render_person_detail_org_view()` 添加任务面板
  - [ ] `_render_person_detail_group_view()` 添加任务面板

- [ ] `app.py`
  - [ ] 添加 "📅 团队日程" Tab
  - [ ] 调用 `render_calendar_view()`

### 无需修改

- ✅ `self_config.py`（个人版同步逻辑已存在）
- ✅ `store_single.py`（个人版数据已统一到 OrgStore）

---

## 🎯 验收标准

### 功能验收

- [ ] 个人版可以添加/编辑/删除任务
- [ ] 任务包含标题、描述、开始时间、结束时间、全天标记
- [ ] 个人版任务自动同步到多人版
- [ ] 多人版日历显示当前月份
- [ ] 日历标记有任务的日期
- [ ] 点击日期可以查看详细任务列表（谁、什么时候、什么事）
- [ ] 支持月份切换（上月/下月）

### 技术验收

- [ ] Schema v4 迁移成功（旧数据自动补齐 `tasks`）
- [ ] 代码符合现有架构（分层清晰）
- [ ] 无循环依赖
- [ ] UI 组件 key 唯一（避免 Streamlit 错误）
- [ ] 移动端适配（日历网格可滚动）

---

## 🔮 未来扩展（v4.1+）

### 功能扩展

1. **任务分类**
   - 工作/个人/会议/出差等
   - 日历按分类颜色标记

2. **优先级**
   - 高/中/低
   - 任务列表排序

3. **提醒功能**
   - 提前 N 分钟/小时提醒
   - 集成系统通知（如果 Streamlit 支持）

4. **任务关联**
   - 关联到小组（`group_id`）
   - 小组日历视图（只看某个小组的任务）

5. **重复任务**
   - 每天/每周/每月重复
   - 周期性任务模板

6. **任务统计**
   - 个人任务统计（本月任务数、平均时长等）
   - 团队任务统计（最忙的人、最忙的日期等）

---

## 📚 参考设计

### 参考文件

- `performance_models.py`：事件模型设计
- `ui_performance.py`：面板 UI 设计
- `store_org.py`：CRUD API 设计

### 设计模式

- **事件模型**：任务 = 事件列表（类似绩效）
- **统一数据源**：个人版 = 多人版中的 person
- **分层架构**：Models → Store → UI

---

## ✅ 总结

本计划遵循现有代码架构，采用分层设计，确保：
- **可维护性**：代码结构清晰，职责分明
- **可扩展性**：未来功能扩展不影响现有代码
- **一致性**：与绩效功能设计模式一致
- **用户体验**：个人版和多人版无缝同步

实施时按步骤进行，每个阶段完成后进行测试，确保功能稳定。
