# 投资收益跟踪器（Streamlit）

一个简单的投资交易记录与盈亏分析应用。

## 功能

- 添加交易记录（日期、代码、买卖方向、价格、数量、手续费）
- 查看并删除交易记录
- 计算当前持仓数量
- 计算已实现盈亏（含手续费）
- 展示累计盈亏曲线（支持按股票筛选）

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动应用

```bash
streamlit run app.py
```

启动后在浏览器打开终端输出中的地址（通常是 `http://localhost:8501`）。

## Windows 双击启动

- 直接双击项目根目录下的 `run.bat`
- 或在 PowerShell / CMD 中执行：

```bat
run.bat
```

脚本会自动：

1. 检测 `py` 或 `python`
2. 安装依赖（`pip install -r requirements.txt`）
3. 启动应用（`streamlit run app.py`）


## 数据文件

交易数据默认保存在：

- `data/trades.csv`
