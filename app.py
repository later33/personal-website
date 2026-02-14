import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px

# ====== 基础配置 ======
st.set_page_config(page_title="投资收益跟踪器", layout="centered")
st.title("📈 投资收益跟踪器（第一阶段）")

DATA_PATH = Path("data/trades.csv")
DATA_PATH.parent.mkdir(exist_ok=True)


# ====== 读取数据 ======
def load_data():
    if DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
        # 兼容旧数据：没有 fee 就补 0
        if "fee" not in df.columns:
            df["fee"] = 0.0
        return df
    return pd.DataFrame(
        columns=["date", "symbol", "side", "price", "quantity", "fee"]
    )


# ====== 保存数据 ======
def save_data(df):
    df.to_csv(DATA_PATH, index=False)


df = load_data()

# ======================
# ➕ 新增交易记录
# ======================
st.subheader("➕ 新增交易记录")

with st.form("trade_form"):
    date = st.date_input("交易日期")
    symbol = st.text_input("股票代码（如 AAPL）").upper()
    side = st.selectbox("买 / 卖", ["BUY", "SELL"])
    price = st.number_input("成交价格", min_value=0.0, step=0.01)
    quantity = st.number_input("数量（支持小数）", min_value=0.0001, step=0.01)
    fee = st.number_input("手续费（金额）", min_value=0.0, step=0.01)

    submitted = st.form_submit_button("添加交易")

if submitted:
    new_row = {
        "date": date,
        "symbol": symbol,
        "side": side,
        "price": price,
        "quantity": quantity,
        "fee": fee,
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_data(df)
    st.success("交易已保存 ✅")
    st.rerun()

# ======================
# 📄 交易记录（可删除）
# ======================
st.subheader("📄 交易记录（可删除）")

if df.empty:
    st.info("暂无交易记录")
else:
    df_display = df.copy()
    df_display["删除"] = False

    edited_df = st.data_editor(df_display, use_container_width=True, hide_index=True)

    if st.button("🗑️ 删除选中记录"):
        df_new = edited_df[edited_df["删除"] == False].drop(columns=["删除"])
        save_data(df_new)
        st.success("✅ 已删除选中的交易记录")
        st.rerun()

# ======================
# 💰 盈亏计算（含手续费）
# ======================
st.subheader("💰 盈亏分析（含手续费）")

if not df.empty:
    df_calc = df.copy()
    df_calc["date"] = pd.to_datetime(df_calc["date"]).dt.date

    # 👉 正确计入手续费的盈亏逻辑
    df_calc["signed_amount"] = df_calc.apply(
        lambda x: (
            -(x["price"] * x["quantity"] + x["fee"])
            if x["side"] == "BUY"
            else (x["price"] * x["quantity"] - x["fee"])
        ),
        axis=1,
    )

    # ===== 持仓 =====
    st.subheader("📦 当前持仓")

    df_position = df.copy()
    df_position["signed_qty"] = df_position.apply(
        lambda x: x["quantity"] if x["side"] == "BUY" else -x["quantity"],
        axis=1,
    )

    position_summary = (
        df_position.groupby("symbol")["signed_qty"]
        .sum()
        .reset_index()
        .rename(columns={"signed_qty": "current_quantity"})
    )

    position_summary = position_summary[position_summary["current_quantity"] != 0]
    st.dataframe(position_summary, use_container_width=True)

    # ===== 已实现盈亏 =====
    st.subheader("💵 已实现盈亏")

    realized_pnl = (
        df_calc.groupby("symbol")["signed_amount"]
        .sum()
        .reset_index()
        .rename(columns={"signed_amount": "realized_pnl"})
    )

    st.dataframe(realized_pnl, use_container_width=True)

    total_pnl = df_calc["signed_amount"].sum()
    st.metric("累计盈亏（含手续费，不含持仓市值）", f"{total_pnl:,.2f}")

    # ======================
    # 📈 累计盈亏曲线（按股票筛选）
    # ======================
    st.subheader("📈 累计盈亏曲线")

    symbols = sorted(df_calc["symbol"].unique().tolist())
    symbols.insert(0, "全部")

    selected_symbol = st.selectbox("选择股票", symbols)

    if selected_symbol == "全部":
        df_filtered = df_calc
    else:
        df_filtered = df_calc[df_calc["symbol"] == selected_symbol]

    daily_pnl = (
        df_filtered.groupby("date")["signed_amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )

    daily_pnl["cumulative_pnl"] = daily_pnl["signed_amount"].cumsum()

    title = (
        "累计盈亏曲线（全部股票）"
        if selected_symbol == "全部"
        else f"{selected_symbol} 累计盈亏曲线"
    )

    fig = px.line(
        daily_pnl,
        x="date",
        y="cumulative_pnl",
        markers=True,
        title=title,
    )

    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    st.plotly_chart(fig, use_container_width=True)
