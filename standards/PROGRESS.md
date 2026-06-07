# PROGRESS · banksys 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的“存档点”。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-06-07 · by AI)

- **阶段**:`初始化`(对应六步流程 **第①步** — 建仓完成,等待配置 Secrets)
- **上一步完成**:人类确认需求文档;本地初始化 git、创建远程仓库并 push main
- **下一步 (TODO 第一条)**:`人类配置 GitHub Secrets → 确认后继续开 feature 分支`
- **阻塞项**:`SSH_PRIVATE_KEY` / `SSH_HOST` / `SSH_USER` 待人类配置(CD 依赖)

---

## 待办清单 (TODO,按优先级)

### 批次 A · 确认门 ✓

- [x] **人类确认** `standards/00-project-context.md`
- [x] **人类确认** `standards/01-requirements.md`
- [x] **人类确认** 本文件 TODO 优先级与范围

### 批次 B · 六步流程 ① 建仓 + Secrets(当前)

- [x] 用 `gh` 创建 GitHub 远程仓库;main 仅保留 `.gitignore` + 占位 README + `standards/` + `data/`
- [ ] ✋ **人类配置 Secrets**:`SSH_PRIVATE_KEY`、`SSH_HOST`、`SSH_USER`(见下方说明)
- [ ] 人类确认 Secrets 已配置(`gh secret list`)

### 批次 C · 六步流程 ② 开 feature 分支

- [ ] 从 `main` 切 `feature/1-init-project`(或对应 Issue 号)
- [ ] ✋ 汇报分支名,等待确认

### 批次 D · 六步流程 ③ 模块化开发(建议顺序)

- [ ] 工程骨架:`requirements.txt`、`requirements-dev.txt`、`pyproject.toml`/ruff 配置、`.gitignore`
- [ ] `src/config.py` + 数据加载模块 + 测试(`tests/test_data.py`)
- [ ] 离线训练 `scripts/train_model.py` + `src/model/` + 测试
- [ ] Streamlit 多页面壳 `src/app.py`(分析页 + 预测页占位)
- [ ] 数据分析页业务逻辑 `src/analysis/` + 测试
- [ ] 在线预测页推理接入 + 测试
- [ ] `Dockerfile` + `README.md` 本地运行说明
- [ ] `.github/workflows/ci.yml` + `cd.yml`
- [ ] 每完成一模块更新本文件 ✋ 确认门 3

### 批次 E · 六步流程 ④~⑥ CI/CD 闭环

- [ ] 本地自检:`ruff format --check`、`ruff check`、`pytest --cov --cov-fail-under=80`
- [ ] push + `gh pr create` → CI 全绿(含 `docker build`)
- [ ] ✋ 等待人类 Review 与 Merge(AI 不自行合并)
- [ ] CD 部署成功 → 汇报最终端口与健康检查 URL

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-06-07 | Web 框架选 Streamlit,端口 8004 | 用户指定;适合双页面数据分析 + 表单预测 |
| 2026-06-07 | 原始 CSV 进 Git,模型产物不进 Git | 教学数据非敏感;产物可再生成且体积较大 |
| 2026-06-07 | 离线训练 + 在线加载推理,不在线训练 | 响应快、部署简单、符合需求描述 |
| 2026-06-07 | 健康检查采用 Streamlit `/_stcore/health` | Streamlit 默认能力;CD 脚本需与之对齐 |

---

## 已知坑 (GOTCHAS)

- (暂无 — 首次 CI/CD 跑通后补充)

---

## 里程碑 (DONE)

- [x] 2026-06-07:完成 `00-project-context.md` 初稿
- [x] 2026-06-07:完成 `01-requirements.md` 用户故事 US-1~US-5
- [x] 2026-06-07:初始化 `PROGRESS.md` 第一批 TODO
- [x] 2026-06-07:人类确认需求;完成 git 初始化与 GitHub 远程仓库创建(main bootstrap)

> 反臃肿:里程碑超过 15 条时,把更早内容合并成一行摘要,保持本文件可快速阅读。
