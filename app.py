import pandas as pd
import plotly.express as px
import statsmodels.formula.api as smf
import streamlit as st

st.set_page_config(page_title="GB Power Price Drivers", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv("data/processed/master_daily.csv", parse_dates=["date"])
    df["weekend"] = df["weekend"].astype(bool)
    return df


@st.cache_resource
def fit(df):
    return smf.ols("price_avg ~ gas_fuel_cost + wind_gw + demand_gw + weekend", data=df).fit()


df = load()
model = fit(df)
df["predicted"] = model.predict(df)
df["surprise"] = df["price_avg"] - df["predicted"]

# ---------- Header ----------
st.title("What drives the GB wholesale power price?")
st.caption("Daily GB market index price vs gas, wind and demand, Jan 2025 to Nov 2026. "
           "Data: Elexon Insights (prices, wind, demand), ONS (gas SAP).")

# ---------- Filter ----------
start, end = st.slider("Date range", min_value=df["date"].min().date(),
                       max_value=df["date"].max().date(),
                       value=(df["date"].min().date(), df["date"].max().date()))
v = df[(df["date"].dt.date >= start) & (df["date"].dt.date <= end)]

# ---------- KPI row ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Avg power price", f"£{v['price_avg'].mean():.0f}/MWh")
k2.metric("Avg gas fuel cost", f"£{v['gas_fuel_cost'].mean():.0f}/MWh")
k3.metric("Avg wind output", f"{v['wind_gw'].mean():.1f} GW")
k4.metric("Model R² (full period)", f"{model.rsquared:.2f}")

# ---------- Chart 1: price vs gas ----------
st.subheader("1. Gas sets the price most of the time")
st.plotly_chart(px.line(v, x="date", y=["price_avg", "gas_fuel_cost"],
                        labels={"value": "£/MWh", "variable": ""}), width="stretch")
st.markdown("When the price falls **below** the gas fuel cost, gas is not the marginal plant: "
            "wind, solar, nuclear or imports are meeting demand.")

# ---------- Chart 2: residual demand ----------
c1, c2 = st.columns(2)
with c1:
    st.subheader("2. Residual demand: the load left for gas")
    st.plotly_chart(px.scatter(v, x="residual_demand_gw", y="price_avg", color="weekend",
                               labels={"residual_demand_gw": "Demand minus wind (GW)",
                                       "price_avg": "£/MWh"}), width="stretch")
with c2:
    st.subheader("3. Each driver's effect (regression)")
    eff = pd.DataFrame({
        "Driver": ["+£10/MWh gas fuel cost", "+1 GW wind", "+1 GW demand", "Weekend"],
        "Price impact (£/MWh)": [model.params["gas_fuel_cost"] * 10, model.params["wind_gw"],
                                 model.params["demand_gw"], model.params["weekend[T.True]"]]})
    st.plotly_chart(px.bar(eff, x="Price impact (£/MWh)", y="Driver", orientation="h"),
                    width="stretch")

# ---------- Chart 4: model fit ----------
st.subheader("4. How well do four drivers explain the price?")
fit_df = v.rename(columns={"price_avg": "Actual price", "predicted": "Model prediction"})
st.plotly_chart(px.line(fit_df, x="date", y=["Actual price", "Model prediction"],
                        labels={"value": "£/MWh", "variable": "", "date": ""}), width="stretch")
st.markdown(f"Gas, wind, demand and the weekend together explain **{model.rsquared:.0%}** of daily "
            "price movement. Where the lines split apart, something the model doesn't capture "
            "(usually scarcity) is moving the price.")

# ---------- Scenario tool ----------
st.subheader("5. Scenario tool: what would the price be?")
s1, s2, s3, s4 = st.columns(4)
gas = s1.slider("Gas fuel cost (£/MWh)", 50, 250, int(df["gas_fuel_cost"].median()))
wind = s2.slider("Wind (GW)", 0, 25, int(df["wind_gw"].median()))
dem = s3.slider("Demand (GW)", 15, 40, int(df["demand_gw"].median()))
wkd = s4.checkbox("Weekend")
pred = model.predict(pd.DataFrame({"gas_fuel_cost": [gas], "wind_gw": [wind],
                                   "demand_gw": [dem], "weekend": [wkd]}))[0]
st.metric("Model-predicted daily price", f"£{pred:.0f}/MWh")

# ---------- Surprise days ----------
st.subheader("6. Days the model could not explain")
st.markdown("Large positive surprises are usually **scarcity days**: cold, low wind and a tight system.")
st.dataframe(v.nlargest(10, "surprise").assign(date=lambda x: x["date"].dt.date)[["date", "price_avg", "predicted", "surprise",
                                         "wind_gw", "residual_demand_gw"]].round(1),
             hide_index=True)

st.caption("Built by Haiyan Li · Python, pandas, statsmodels, Plotly, Streamlit · "
           "Price is Elexon's Market Index Price (a proxy for day-ahead), not the auction price.")
