# PROGRESS · banksys 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的“存档点”。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-06-07 · by AI)

- **阶段**:`开发中 v0.2`(第⑤步 — PR 待 Review)
- **上一步完成**:`feature/2-iteration-enhancements`:阈值调优、分析热力图/筛选、批量预测 + Streamlit 路径修复
- **下一步 (TODO 第一条)**:`push PR → CI 绿 → 人工 Merge`
- **阻塞项**:`无`
- **远程仓库**:https://github.com/bai-bai37/banksys
- **分支**:`feature/2-iteration-enhancements`(基于 fix/streamlit-import-path)

---

## 待办清单 (TODO,按优先级)

### v0.1 ✓

- [x] 首轮功能 + CI 闭环

### v0.2(当前)

- [x] fix: Streamlit `src` 模块路径
- [x] 模型决策阈值调优(F1 提升)
- [x] 分析页:job/marital/education 筛选 + 相关性热力图
- [x] 预测页:批量 CSV 上传与下载
- [x] pytest 33 passed, coverage 94%
- [ ] push + PR → CI → 人工 Merge
- [ ] 合并后重新 `python scripts/train_model.py` 生成本地 artifacts

---

## 关键决策记录 (ADR)

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-06-07 | 无 CD,仅本地 + CI | 用户无服务器 |
| 2026-06-07 | 阈值搜索步长 0.05 | 简单可测,改善不平衡 F1 |
| 2026-06-07 | `src/app.py` 启动前插入项目根到 sys.path | 修复 Streamlit ModuleNotFoundError |

---

## 已知坑 (GOTCHAS)

- Streamlit 运行 `src/app.py` 时需项目根在 sys.path(已在 app.py 修复)。
- 升级训练逻辑后需重新运行 `python scripts/train_model.py` 更新 metrics 阈值。

---

## 里程碑 (DONE)

- [x] v0.1:PR #1 合并,CI 闭环
- [x] v0.2:迭代功能开发完成,待 PR
