# PROGRESS · banksys 〔本项目活记忆 · 状态机〕

> **作用**:这是项目的“存档点”。任意 AI、任意重启会话,读它即可知道当前做到哪、下一步做什么、踩过什么坑。
> **更新时机**:每完成一个有意义步骤、每次会话结束前。
> **格式要求**:时间倒序,最新在上;短、准、可接力。

---

## 当前状态 (最后更新: 2026-06-07 · by AI)

- **阶段**:`开发中 v0.3`(第⑤步 — PR 待 Review)
- **上一步完成**:SMOTE+HGB、分析页增强、批量预测进度/错误报告;pytest 41 passed
- **下一步 (TODO 第一条)**:`PR → CI 绿 → 人工 Merge → 重新训练`
- **阻塞项**:`无`
- **分支**:`feature/3-model-smote-charts-batch`

---

## 待办清单

### v0.3(当前)

- [x] HistGradientBoosting + SMOTE 训练流水线
- [x] 分析页:认购分布、特征-认购相关、箱线图、认购率柱图
- [x] 批量预测:进度条 + 错误行 CSV 下载
- [ ] push PR → Merge

### 已完成

- [x] v0.1 CI 闭环
- [x] v0.2 阈值调优 / 热力图 / 批量预测

---

## ADR

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-06-07 | SMOTE + HistGradientBoosting 替代 RandomForest | 提升 F1;SMOTE 处理不平衡 |
| 2026-06-07 | 依赖 `threadpoolctl>=3.5.0` | 修复 Windows Anaconda SMOTE 训练崩溃 |

---

## GOTCHAS

- Windows 训练 SMOTE 若报 OpenBLAS/threadpoolctl 错误: `pip install "threadpoolctl>=3.5.0"`。
- 合并 v0.3 后需重新 `python scripts/train_model.py`(模型结构已变)。

---

## 里程碑

- [x] v0.2 PR #3 合并
- [x] v0.3 功能开发完成,待 PR
