# PROGRESS · banksys 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的“存档点”。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-06-07 · by AI)

- **阶段**:`开发中`(对应流程 **第⑤步前** — 本地自检通过,待 push + PR)
- **上一步完成**:`feature/1-init-project` 完成工程骨架、双页面 Streamlit、训练/预测、测试(覆盖率 94%)、CI workflow
- **下一步 (TODO 第一条)**:`push + gh pr create → 等待 CI 与人工 Review/Merge`
- **阻塞项**:`无`
- **远程仓库**:https://github.com/bai-bai37/banksys
- **分支**:`feature/1-init-project`

---

## 待办清单 (TODO,按优先级)

### 批次 A–C ✓

- [x] 需求确认、建仓、开 `feature/1-init-project`

### 批次 D · 模块化开发 ✓

- [x] 工程骨架 + ruff/pytest 配置
- [x] 数据加载 / 分析 / 模型训练与预测
- [x] Streamlit 数据分析 + 在线预测页
- [x] Dockerfile + README + `.github/workflows/ci.yml`(无 CD)

### 批次 E · CI 闭环(当前)

- [x] 本地自检:pytest 27 passed, coverage 94%
- [x] 本地训练:accuracy≈0.88, f1_yes≈0.27(类别不平衡)
- [ ] push + `gh pr create` → CI 全绿
- [ ] ✋ 等待人类 Review 与 Merge
- [ ] 合并后本地验证:`streamlit run src/app.py --server.port 8004`

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-06-07 | Web 框架选 Streamlit,端口 8004 | 用户指定 |
| 2026-06-07 | 无 CD,仅本地部署 + CI | 用户无服务器 |
| 2026-06-07 | RandomForest + OneHotEncoder Pipeline | 表格混合特征,易测易部署 |
| 2026-06-07 | Windows pytest 用 `.pytest_tmp` 作 basetemp | 避免系统 Temp 目录权限问题 |

---

## 已知坑 (GOTCHAS)

- `git push` 代理未启动:取消 `HTTP_PROXY`/`HTTPS_PROXY` 直连 GitHub。
- Windows `tmp_path` 可能 PermissionError:改用项目内 `.pytest_tmp` + `--basetemp=.pytest_tmp`。

---

## 里程碑 (DONE)

- [x] 2026-06-07:需求文档 + GitHub bootstrap
- [x] 2026-06-07:feature/1-init-project 全功能初版 + 测试 + CI 配置
