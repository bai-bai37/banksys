# 00 · 项目上下文 〔本项目活记忆 · AI 维护〕

> **作用**:这是项目的“身份档案”。AI 接管项目时先读这里,了解项目目标、技术栈、目录、部署取值。
> **更新时机**:架构、技术栈、目录结构、端口、部署目录、重要约束变化时更新。

---

## 1. 项目是什么

- **项目名称**:`banksys`（银行营销数据分析与认购预测 Web 应用）
- **一句话目标**:基于银行营销数据集,提供可交互的数据探索分析与在线认购预测能力,并通过完整 CI/CD 自动部署。
- **使用者/受益者**:
  - 业务/运营人员:查看营销数据分布与关键指标,辅助决策。
  - 数据/算法同学:离线训练模型并在线验证预测效果。
  - 课程/演示场景:展示从数据 → 模型 → Web → CI/CD 的工程闭环。
- **核心功能**:
  - **数据分析页**:加载 `data/train.csv`,提供筛选、统计摘要、分布/相关性等交互式可视化与探索。
  - **在线预测页**:加载离线训练产物,用户输入客户特征,输出是否会认购(`subscribe`: yes/no)及置信度/概率。
- **输入/数据**:
  - 来源:项目内 `data/` 目录,银行营销 CSV(公开教学数据)。
  - 规模:`train.csv` 约 2.25 万行(含标签 `subscribe`);`test.csv` 约 0.75 万行(无标签,可用于批量预测演示)。
  - 特征列(21 维):`id, age, job, marital, education, default, housing, loan, contact, month, day_of_week, duration, campaign, pdays, previous, poutcome, emp_var_rate, cons_price_index, cons_conf_index, lending_rate3m, nr_employed`;目标列 `subscribe`(yes/no)。
  - 敏感性:非敏感教学数据;**原始 CSV 可进 Git**;**模型产物(`.pkl`/`.joblib` 等)与大型中间文件不进 Git**,由离线训练脚本生成并在 CD 部署时随镜像或挂载目录提供。

## 2. 技术栈

| 层 | 选型 | 理由 |
|---|---|---|
| 语言/运行时 | Python 3.11 | 课程统一版本;ML 与 Streamlit 生态成熟 |
| Web 框架 | Streamlit | 快速构建数据分析与表单预测双页面,适合教学演示 |
| 数据处理/ML | pandas, scikit-learn(及可视化库如 plotly/matplotlib) | 与银行营销表格数据匹配;训练与推理链路清晰 |
| 测试 | pytest + pytest-cov | 规范要求;便于单元/集成测试与覆盖率门禁 |
| 格式/静态检查 | ruff(format + check) | 规范要求;速度快、配置简单 |
| 打包/运行 | Docker | CD 标准部署方式;环境可复现 |
| CI/CD | GitHub Actions | 通用、可视化;PR 触发 CI,合并 main 触发 CD |

## 3. 目录地图

```text
banksys/
├── standards/                      # AI 项目记忆与通用规范
├── data/                           # 银行营销 CSV(已入库)
│   ├── train.csv                   # 带 subscribe 标签
│   └── test.csv                    # 无标签,可选批量预测
├── src/                            # 应用与业务逻辑(规划)
│   ├── __init__.py
│   ├── config.py                   # 路径、端口、模型路径等配置
│   ├── data/                       # 数据加载与清洗
│   ├── analysis/                   # 分析页统计与图表逻辑
│   ├── model/                      # 特征工程、训练、加载、推理
│   └── app.py                      # Streamlit 入口(多页面路由)
├── scripts/                        # 离线训练等 CLI 脚本(规划)
│   └── train_model.py
├── tests/                          # pytest 测试
├── artifacts/                      # 训练产物目录(不进 Git,见 .gitignore)
│   └── model.joblib                # 示例命名,以实际为准
├── requirements.txt                # 生产/镜像运行依赖
├── requirements-dev.txt            # 本地与 CI 检查依赖(ruff, pytest, pytest-cov 等)
├── Dockerfile
├── .github/workflows/
│   ├── ci.yml                      # PR/push: ruff + pytest + cov + docker build
│   └── cd.yml                      # main: SSH 部署 + 健康检查
├── .gitignore
└── README.md
```

> 新增目录前先更新本节,避免项目越做越散。

## 4. 质量门槛

| 类型 | 本项目标准 |
|---|---|
| 格式检查 | `ruff format --check .` |
| 静态检查 | `ruff check .` |
| 单元测试 | `pytest` |
| 覆盖率 | `pytest --cov=src --cov-fail-under=80` |
| 构建 | CI 中 `docker build` 成功(本地不强制) |
| 业务/模型指标 | 离线训练:测试集分类指标至少记录 Accuracy 与 F1(正类 `yes`);训练脚本或 CI 门禁可校验指标下限(初版阈值在首次训练后写入 ADR) |
| 部署健康检查 | 容器启动后 `GET /_stcore/health` 或等价 Streamlit 健康端点返回 200(具体路径以实现为准,部署脚本与 CD 保持一致) |

## 5. 不变约束

- 密钥、密码、私钥、Token **绝不写进代码或文档**,只进 GitHub Secrets / 环境变量。
- `data/*.csv` 可进 Git;`artifacts/`、`.venv/`、`__pycache__/`、本地大文件缓存**不进 Git**。
- `main` 分支受保护,日常开发必须走 feature 分支 + PR。
- CI 红灯不合并;flaky test 必须根治。
- Streamlit 对外端口:**主机优先 8004**,CD 脚本支持端口区间回退(见 `05-cicd-standards.md`)。
- 在线预测页**不得**在用户每次点击时重新训练;仅加载离线训练产物推理。

## 6. 部署/CI 占位符取值

> `guides/` 和 workflow 里的通用占位符,在本项目里的真实值只写这里。

| 占位符 | 本项目取值 | 说明 |
|---|---|---|
| `<APP>` | `banksys` | 镜像名/容器名 |
| `<DEPLOY_DIR>` | `/opt/banksys` | 服务器部署目录(可按实际服务器调整) |
| `<PORT>` | `8004` | 服务主机端口(优先) |
| `<PORT_MAX>` | `8014` | 端口回退上限(预留 8004–8014) |
| `<PYVER>` | `3.11` | Python 版本 |
| `<HEALTHCHECK>` | `/_stcore/health` | Streamlit 健康检查(若实现自定义 `/health` 则同步更新) |
| `<SSH_USER>` | `<待配置>` | 部署用户,如 `root` 或 `deploy` |
| `<SSH_HOST>` | `<待配置>` | 服务器公网 IP 或域名 |
