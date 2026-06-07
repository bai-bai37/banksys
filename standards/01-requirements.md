# 01 · 需求 / 活 PRD 〔本项目活记忆 · AI 维护〕

> **作用**:这是本项目唯一的需求文档。所有新功能、缺陷、技术债都追加到这里,不要另起多个 PRD 文件。
> **更新时机**:每次有新需求、需求变更、验收标准变化时更新。

---

## 1. 需求来源

| 类型 | 来源 | 进入方式 |
|---|---|---|
| 功能需求 Feature | 用户 / 课程目标 | 写成用户故事 |
| 缺陷 Bug | 测试 / 线上日志 / 用户反馈 | 写复现步骤和期望结果 |
| 技术债 Tech Debt | 开发 / Review / CI 故障 | 写影响和修复目标 |

---

## 2. Issue 生命周期

| 阶段 | 状态 | 动作 |
|---|---|---|
| 提出 | Open | 写清场景、目标、验收标准 |
| 排期 | Backlog / Todo | 决定优先级和负责人 |
| 开发 | In Progress | 从 main 开 feature 分支 |
| 评审 | In Review | 提 PR,等待 CI 和 Review |
| 合并 | Done | PR 合并 main,自动关闭 Issue |
| 验收 | Verified | 按验收标准确认(含本地运行验证) |

**追踪规则**:分支名带 Issue 号,PR 描述写 `closes #<编号>`。

---

## 3. 用户故事模板

```text
### US-<编号> <一句话标题> · 状态: Backlog
作为 <角色>,
我想要 <能力>,
以便 <价值>。

验收标准:
- AC1: Given <前提>,When <动作>,Then <可验证结果>。
- AC2: <补充标准>

技术备注:
- <可选:约束、边界、风险>
```

---

## 4. 需求清单

### US-1 初始化项目工程化与 CI · 状态: Backlog

作为 **项目开发者**,
我想要 项目具备基础工程结构、测试与 GitHub Actions CI,
以便 每次 PR 自动检查代码质量,并在本地完成部署验证。

验收标准:
- AC1: Given 空仓库或最小 main,When 从 `main` 开 `feature/<issue>-init` 分支完成初始化,Then 不在 main 上直接提交业务代码。
- AC2: Given 推送 feature 分支并创建 PR,When GitHub Actions CI 运行,Then 至少包含 `ruff format --check`、`ruff check`、`pytest --cov --cov-fail-under=80`、`docker build` 且全部通过。
- AC3: Given PR CI 全绿且人工 Review 通过,When 合并到 main,Then **不触发 CD**(本项目无远程部署)。
- AC4: Given README 已更新,When 开发者按文档在本地执行训练 + 启动命令,Then 可在 `http://localhost:8004` 访问应用。
- AC5: Given 初始化完成,When 查看 `standards/PROGRESS.md`,Then 记录仓库地址、模块进度与 ADR。

技术备注:
- **不配置** `SSH_PRIVATE_KEY` / `SSH_HOST` / `SSH_USER`;**不创建** `cd.yml`。
- 本地不强制 Docker;镜像构建在 CI 执行,本地可选 `docker run`。

---

### US-2 数据分析交互页面 · 状态: Backlog

作为 **业务分析人员**,
我想要 在 Web 上交互式探索银行营销训练数据,
以便 快速了解客户画像、特征分布与认购率等关键指标。

验收标准:
- AC1: Given 应用已启动且 `data/train.csv` 存在,When 打开「数据分析」页面,Then 页面成功加载并展示数据行数、列信息及 `subscribe` 正样本占比等摘要统计。
- AC2: Given 数据分析页已加载,When 用户选择分类字段(如 `job`、`marital`、`education`)或数值字段(如 `age`、`duration`),Then 页面展示对应分布图或分组统计(至少 2 类可视化:分类计数/占比 + 数值直方或箱线)。
- AC3: Given 数据分析页已加载,When 用户设置筛选条件(如 `month`、`contact`、`housing`),Then 表格或统计结果随筛选条件联动更新,且空筛选时不报错。
- AC4: Given 单元测试运行,When 执行 `pytest`,Then 数据加载、摘要统计、筛选逻辑有对应测试且通过。
- AC5: Given 本地应用已启动,When 浏览器访问数据分析页,Then 行为与 PR 合并前本地验证一致。

技术备注:
- 分析逻辑放在 `src/analysis/` 等业务模块,Streamlit 层只做 UI 编排。
- 默认只读 `train.csv`;不在此页修改原始数据。

---

### US-3 离线模型训练与产物管理 · 状态: Backlog

作为 **数据科学开发者**,
我想要 用训练集离线训练认购预测模型并保存标准化产物,
以便 在线预测页可稳定加载同一版本模型推理。

验收标准:
- AC1: Given `data/train.csv` 可读,When 运行 `python scripts/train_model.py`(或 README 等价命令),Then 在 `artifacts/` 生成模型文件(如 `model.joblib`)及可读的训练指标输出(至少 Accuracy、F1 for `yes`)。
- AC2: Given 训练脚本执行,When 使用固定随机种子重复训练,Then 指标在可接受浮动范围内可复现(同一环境两次 F1 差异 ≤ 0.01,阈值可在 ADR 调整)。
- AC3: Given 特征含类别与数值混合,When 训练流水线执行,Then 预处理(编码/缩放/缺失处理)与模型一并序列化,避免训练-Serving 不一致。
- AC4: Given `pytest` 运行,When 执行模型相关测试,Then 覆盖特征校验、训练最小样本路径或 mock 训练、加载推理 smoke test。
- AC5: Given `.gitignore` 已配置,When 提交代码,Then `artifacts/` 下大文件不被纳入 Git;README 说明如何本地训练生成产物。

技术备注:
- 初版算法建议 scikit-learn Pipeline(如预处理 + 分类器);复杂模型后续迭代。
- CI 中可在 `docker build` 前执行训练,保证镜像内含模型产物。

---

### US-4 在线认购预测页面 · 状态: Backlog

作为 **营销一线人员**,
我想要 输入单个客户特征后即时获得是否会认购的预测结果,
以便 在联系客户前做优先级判断。

验收标准:
- AC1: Given 本地已训练模型且 `artifacts/` 存在,When 打开「在线预测」页面,Then 展示与训练特征一致的输入表单(类别下拉/数值输入),必填项缺失时有明确校验提示。
- AC2: Given 用户填写完整合法特征,When 点击「预测」,Then 页面显示预测类别(`yes`/`no` 或中文「会认购/不会认购」)及正类概率或置信度。
- AC3: Given 用户输入非法值(如年龄负数、未知枚举),When 提交预测,Then 不崩溃,返回可读错误信息,不调用底层模型或安全降级。
- AC4: Given 单元/集成测试,When `pytest` 执行预测模块测试,Then 覆盖正常输入、边界输入、缺模型文件时的错误处理。
- AC5: Given 本地应用已启动,When 在预测页完成一次预测,Then 端到端返回结果且响应时间在可接受范围(单次 < 3s,教学演示级)。

技术备注:
- 推理逻辑在 `src/model/`,与 Streamlit UI 分离便于测试。
- 可选:提供「加载示例客户」一键填充,便于演示。

---

### US-5 Streamlit 多页面应用壳与本地运行 · 状态: Backlog

作为 **开发者/演示人员**,
我想要 单一 Streamlit 应用整合数据分析与在线预测,并支持本地/Docker 启动,
以便 在无服务器环境下完成演示与验收。

验收标准:
- AC1: Given 应用启动,When 访问根路径,Then 可导航至「数据分析」与「在线预测」两个页面(侧边栏或 Tab)。
- AC2: Given README 命令,When 执行 `streamlit run src/app.py --server.port 8004`,Then `http://localhost:8004` 可访问。
- AC3: Given `Dockerfile` 构建成功,When 本地 `docker run -p 8004:8501 banksys`,Then 主机 8004 可访问 Web(可选验证 `/_stcore/health` 返回 200)。
- AC4: Given README,When 新同学按文档本地训练 + 启动,Then 无需额外手工步骤即可打开两功能页。

---

### US-6 模型阈值调优 · 状态: Done

作为 **数据科学开发者**,
我想要 训练时自动搜索最优决策阈值以提升正类 F1,
以便 在不平衡数据上获得更实用的预测结果。

验收标准:
- AC1: Given 训练完成,When 查看 `artifacts/metrics.json`,Then 包含 `decision_threshold` 与 `f1_yes`。
- AC2: Given 在线/批量预测,When 输出结果,Then 使用保存的阈值而非固定 0.5。

---

### US-7 数据分析增强 · 状态: Done

作为 **业务分析人员**,
我想要 更多筛选维度与数值相关性热力图,
以便 更深入理解特征关系。

验收标准:
- AC1: Given 数据分析页,When 使用 job/marital/education 等筛选,Then 图表与统计联动更新。
- AC2: Given 数据分析页,When 查看相关性区块,Then 展示数值字段 Pearson 热力图。

---

### US-8 批量 CSV 预测 · 状态: Done

作为 **营销人员**,
我想要 上传 CSV 批量预测认购结果,
以便 快速处理 test.csv 等无标签数据。

验收标准:
- AC1: Given 预测页批量 Tab,When 上传含特征列的 CSV,Then 展示 `predicted_subscribe` 与 `yes_probability`。
- AC2: Given 批量预测完成,When 点击下载,Then 获得完整结果 CSV。

---

### US-9 SMOTE + HistGradientBoosting · 状态: Done (v0.3)

作为 **数据科学开发者**,
我想要 使用 SMOTE 过采样与 HistGradientBoosting 训练,
以便 提升不平衡数据上的 F1。

验收标准:
- AC1: `metrics.json` 含 `model_name=hist_gradient_boosting_smote`。
- AC2: 训练后 F1(阈值调优)不低于 v0.2 RandomForest 基线。

---

### US-10 分析页深度图表 · 状态: Done (v0.3)

作为 **业务分析人员**,
我想要 认购分布、特征-认购相关性、分组箱线图与认购率柱状图,
以便 更全面理解数据。

验收标准:
- AC1: 数据分析页展示 subscribe 分布与数值特征-认购相关性 Top 图。
- AC2: 可选数值字段按 subscribe 展示箱线图与分组统计。

---

### US-11 批量预测进度与错误报告 · 状态: Done (v0.3)

作为 **营销人员**,
我想要 批量预测显示进度,并将非法行单独列出可下载,
以便 处理大规模 CSV 时掌握质量。

验收标准:
- AC1: 批量预测过程展示进度条(已处理 x/总数)。
- AC2: 非法行生成错误报告 DataFrame,可下载 `prediction_errors.csv`。

---

## 5. 非功能需求

- **安全**:无远程部署,不配置 SSH Secrets;预测页仅做推理。
- **可维护**:一需求一分支一 PR,单 PR 尽量 < 400 行;业务逻辑与 UI 分离。
- **可测试**:核心逻辑(数据、分析、训练、推理)必须有单元测试;覆盖率 ≥ 80%。
- **可部署(本地)**:README 提供 Streamlit 与可选 Docker 本地启动说明;端口 **8004**。
- **CI**:PR 触发 GitHub Actions;红灯不合并;**无 CD**。
- **性能**:分析页对 2 万级数据应可用(必要时缓存 `st.cache_data`);预测为单条实时推理。
- **可观测**:训练脚本打印指标;CI 日志可查看构建与测试结果。
