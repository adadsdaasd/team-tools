# team-tools# 🧠 Digital Twin - 数字分身

> 基于 LLM 的智能表单填写与人员管理系统

一个功能完整的 Python Web 应用，帮助个人和团队管理数字档案、智能填写表单、追踪绩效贡献、管理任务日程。通过 AI 技术自动识别表单字段、生成专业答案，并支持团队日程日历视图，提升协作效率。

---

## ✨ 核心功能

### 📋 数据管理
- **个人版**：管理个人数字档案，支持多种导入方式（CSV/Excel/PDF/文本分析）
- **多人版**：组织级人员管理，支持小组分组、成员去重、组内信息管理
- **统一数据源**：个人版与多人版数据统一存储（OrgStore），个人版自动同步到组织库

### 🪄 智能填表
- **多格式支持**：Excel、Word、纯文本问题列表
- **AI 字段识别**：自动识别表单中的字段名称
- **智能填充**：基于个人档案自动生成专业答案
- **批量处理**：支持多人批量填写，可选择「每人一份」或「汇总对照表」模式
- **语言润色**：支持专业、学术、友好三种风格

### 📚 科研表单
- **科研档案管理**：专门的科研人员信息模型（论文数、项目数等）
- **批量生成**：支持批量生成科研项目申报书
- **汇总生成**：将多人信息汇总到一张表格
- **预算校验**：自动检查项目预算是否合理

### 📅 任务与团队日程（新增）
- **个人任务**：每人可添加多个要办事项（标题、描述、开始/结束时间、全天事件）
- **自动同步**：个人版添加的任务自动出现在多人版日历中
- **团队日历**：按系统当前时间显示当月日历，标记有任务的日期
- **日期详情**：点击任意日期查看「谁在什么时候有什么事」

### 📈 绩效与贡献管理
- **绩效追踪**：记录基准分、贡献分、手动调整
- **贡献管理**：记录主要贡献及对应分值
- **事件历史**：完整的绩效变化审计日志
- **团队排行榜**：可视化团队绩效对比（柱状图 + 表格）
- **导入支持**：从 CSV/Excel 导入绩效和贡献数据

---

## 🛠️ 技术栈

- **Web 框架**：Streamlit 1.28+
- **数据处理**：Pandas 2.0+
- **AI 服务**：DeepSeek API / OpenAI API（兼容）
- **文件处理**：
  - Excel：openpyxl
  - Word：python-docx
  - PDF：PyMuPDF + EasyOCR（OCR 支持）
- **数据存储**：JSON（本地文件）

---

## 📦 安装与运行

### 环境要求
- Python 3.9+
- 网络连接（用于调用 AI API）

### 安装步骤

1. **进入项目目录**
   ```bash
   cd vibecoding
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **运行应用**
   ```bash
   streamlit run app.py
   ```
   或使用脚本：`start_app.bat`（Windows）/ `start_app.sh`（Linux/Mac）

4. **访问应用**
   - 浏览器自动打开，或手动访问：http://localhost:8501

### 首次使用

1. **配置 API Key**  
   在左侧边栏输入 DeepSeek API Key 或 OpenAI API Key（仅保存在当前会话，刷新需重新输入）。

2. **选择模式**  
   **个人版**：管理个人数字档案与任务。  
   **多人版**：管理团队人员、绩效与团队日程。

3. **导入数据**  
   支持 CSV/Excel 上传、PDF 简历（含 OCR）、文本 AI 分析。

---

## 📖 使用指南

### 个人版

1. **导入个人信息**：CSV/Excel、PDF 简历或粘贴文本由 AI 分析。
2. **查看档案**：在「数据管理」页查看完整性、原始 JSON。
3. **我的任务**：添加/编辑/删除任务，支持按今天/本周/本月/全部筛选。
4. **智能填表**：上传空白表单或问题列表，AI 识别字段并生成答案，可编辑后导出。
5. **绩效管理**：查看绩效、贡献、手动调整与事件历史。

### 多人版

1. **创建小组**：在数据管理的小组视图中创建新小组。
2. **导入成员**：上传多人 CSV/Excel，系统按电话/邮箱去重，可导入绩效与贡献。
3. **管理成员**：组织视角查看所有人，小组视角查看组内成员及组内信息。
4. **团队日程**：在「团队日程」Tab 查看当月日历，有任务的日期会标记，点击日期查看当天所有人的任务明细。
5. **人员任务**：在人员详情页可查看并管理该成员的任务。
6. **智能填表（多人）**：选择单人/多人/团队，生成每人一份或汇总对照表。
7. **绩效管理**：人员详情中的绩效面板、团队绩效排行榜及 CSV 导出。

---

## 📁 项目结构

```
vibecoding/
├── app.py                      # Streamlit 主入口（页面编排与 Tab）
├── smart_form_filler.py        # 智能填表功能
├── research_extension.py       # 科研表单功能
├── form_generator.py           # 模板填充引擎
├── pdf_resume_import.py        # PDF 简历提取（含 OCR）
│
├── store_single.py             # 个人版存储层
├── store_org.py                # 多人版存储层（OrgStore v4：含 tasks）
├── self_config.py              # 身份绑定层（个人版 ↔ 多人版）
├── performance_models.py      # 绩效与贡献模型层
├── task_models.py              # 任务/日程模型层
├── research_models.py         # 科研档案模型层
├── profile_validation.py       # 信息完整性校验
├── ai_services.py              # AI 服务封装
│
├── ui_sidebar.py               # 侧边栏（模式/API/导入）
├── ui_import.py                # 导入流程（CSV/Excel/PDF/文本）
├── ui_data_management.py      # 数据管理页（个人/多人 + 绩效 + 任务）
├── ui_performance.py           # 绩效面板
├── ui_tasks.py                 # 任务管理面板
├── ui_calendar.py              # 团队日程日历
├── ui_profile.py               # 档案展示
├── ui_common.py                # 通用组件
├── ui_state.py                 # session_state 初始化
│
├── config_paths.py             # 部署路径配置
├── deploy_setup.py             # 部署初始化脚本
├── user_profile.json           # 个人版数据（兼容镜像）
├── user_profiles_multi.json    # 多人版主数据（OrgStore v4）
├── self_config.json            # 身份绑定配置
│
├── test_data/                  # 测试数据与脚本
│   ├── team_5_members.xlsx     # 团队示例
│   ├── init_test_data_with_tasks.py  # 初始化带任务的测试数据
│   ├── generate_test_data.py  # 生成 Excel 测试文件
│   └── ...
│
├── requirements.txt
├── CODE_STRUCTURE.md           # 代码架构说明
├── TASK_SCHEDULE_PLAN.md       # 任务/日程功能设计文档
├── PERFORMANCE_CONTRIBUTION_PLAN.md
└── README.md                   # 本文件
```

---

## 🎯 主要特性

### 1. 统一数据模型
- **个人版 = 多人版中的「我」**：个人版数据与任务自动同步到组织库。
- **去重机制**：按电话（优先）/ 邮箱（兜底）自动去重。
- **Schema 版本管理**：v1→v2→v3→v4 自动迁移（含绩效、任务）。

### 2. 任务与日程
- **每人多任务**：支持多个事项，可设具体时间或全天事件。
- **日历视图**：按当前月显示，有任务日期可点击查看详情。
- **同步**：个人版新增任务即时体现在多人版日历与人员详情中。

### 3. 智能填表与绩效
- **AI 字段识别**：中英文表单字段识别，事实类/主观类区分。
- **批量 AI 生成**：一次请求生成多字段答案，支持多人、多输出模式。
- **绩效事件模型**：基准分 + 贡献 + 手动调整，可追溯、多维度视图。

### 4. 信息完整性校验
- **必填检查**：通用档案与科研档案两套规则，电话必填（用于去重）。
- **阻断机制**：信息不完整时阻止表单生成，并提示缺失项。

---

## 💾 数据模型概要

### OrgStore v4

- **org**：组织信息  
- **groups**：小组列表  
- **people**：人员列表；每人包含：
  - **profile**：档案
  - **memberships**：所属小组及组内信息
  - **performance**：绩效（base_score + events）
  - **tasks**：任务列表（events：id、title、description、start_time、end_time、all_day 等）

### 任务结构示例

```json
"tasks": {
  "events": [
    {
      "id": "t_abc123",
      "title": "项目评审会议",
      "description": "讨论Q1进展",
      "start_time": "2025-02-15 14:00:00",
      "end_time": "2025-02-15 16:00:00",
      "all_day": false,
      "created_at": "...",
      "updated_at": "..."
    }
  ],
  "updated_at": "..."
}
```

### 绩效计算

- **当前绩效** = `base_score` + `sum(events[].delta)`
- **贡献累计** = `sum(type=contribution 的 events[].delta)`

---

## 📝 测试数据

- `test_data/team_5_members.xlsx`：5 人团队（含绩效/贡献）
- `test_data/个人档案_李明.csv`、`test_data/科研团队表_3人.csv`：个人与科研示例
- `test_data/blank_job_application.xlsx`、`test_data/blank_team_summary.xlsx` 等：空白表单

**初始化带任务的测试数据**（用于测试日历与任务功能）：

```bash
cd test_data
python init_test_data_with_tasks.py
```

会创建小组、若干人员及每人多条示例任务，便于在「团队日程」与「我的任务」中验证。

---

## 🔧 开发与部署

- **架构说明**：见 [CODE_STRUCTURE.md](CODE_STRUCTURE.md)  
- **任务/日程设计**：见 [TASK_SCHEDULE_PLAN.md](TASK_SCHEDULE_PLAN.md)  
- **本地/公网部署**：见项目内 `DEPLOYMENT_PLAN.md`、`免费公网部署指南.md`、`Streamlit_Cloud_自动部署说明.md` 等。

常见修改：
- 必填字段：`profile_validation.py`
- 去重策略：`store_org.py` 中 `_compute_dedup_key`
- AI 模型：`ai_services.py` 的 `DEFAULT_MODEL`
- 绩效规则：`performance_models.py`
- 任务逻辑：`task_models.py`、`store_org.py` 任务 API

---

## ⚠️ 注意事项

1. **API Key**：仅保存在当前会话，不写入文件；生产环境建议使用环境变量或 Streamlit Secrets。
2. **数据备份**：定期备份 `user_profiles_multi.json`（及部署时的共享数据目录）。
3. **必填字段**：电话为必填（用于去重），导入数据需包含。
4. **文件编码**：CSV/Excel 建议 UTF-8。
5. **PDF**：扫描版需 OCR，依赖 PyMuPDF（及可选 EasyOCR），参见下方故障排除。

---

## 🔧 故障排除

### PDF 导入失败（缺少 PyMuPDF）

```bash
pip install pymupdf
```

仍异常时可运行 `python test_pdf_import.py` 做依赖与功能检查。

### 其他

- **CSV/Excel 导入失败**：检查编码，尝试另存为 UTF-8。
- **AI 分析失败**：确认 API Key 与网络。
- **任务/日历不显示**：确认已运行 `init_test_data_with_tasks.py` 或已在应用中添加任务。

---

## 📄 许可证与联系方式

本项目为内部使用项目。如有问题或建议，请通过仓库 Issue 反馈。

---

**最后更新**：2025-02  
**版本**：v4.0（含任务/团队日程、绩效与贡献、智能填表、科研表单）
