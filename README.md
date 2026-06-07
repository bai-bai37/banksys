# banksys

银行营销数据分析与认购预测 Web 应用（Streamlit + scikit-learn）。

## 功能

- **数据分析**:交互式探索 `data/train.csv`,筛选、分布与认购率统计
- **在线预测**:输入客户特征,预测是否会认购(`subscribe`)

## 环境要求

- Python 3.11
- 可选:Docker（CI 会验证构建;本地可不装）

## 本地运行

```bash
# 创建环境(示例: conda)
conda create -y -n banksys python=3.11
conda activate banksys

pip install -r requirements.txt -r requirements-dev.txt

# 离线训练(生成 artifacts/model.joblib)
python scripts/train_model.py

# 启动 Web(端口 8004;须在项目根目录 banksys/ 下执行)
streamlit run src/app.py --server.port 8004
```

浏览器访问:http://localhost:8004

## 本地 Docker(可选)

```bash
docker build -t banksys .
docker run --rm -p 8004:8501 banksys
```

## 开发与测试

```bash
ruff format .
ruff check .
pytest --cov=src --cov-fail-under=80
```

## CI

PR 与 push 到 `main` 会触发 GitHub Actions:格式检查、lint、pytest(覆盖率 ≥80%)、`docker build`。

本项目**无 CD**,部署仅在本地完成。

## 文档

协作规范见 [`standards/README.md`](standards/README.md)。
