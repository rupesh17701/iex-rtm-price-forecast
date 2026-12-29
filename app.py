from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="RTM MCP Forecast", layout="wide")
folder = Path(__file__).parent

pred = pd.read_csv(folder / "test_predictions.csv", index_col=0, parse_dates=True)
results = pd.read_csv(folder / "model_results.csv", index_col=0)
spikes = pd.read_csv(folder / "spike_results.csv", index_col=0)
importance = pd.read_csv(folder / "feature_importance.csv", index_col=0)
forecast = pd.read_csv(folder / "next_forecast.csv", index_col=0, parse_dates=True)

st.title("Indian Real-Time Market: MCP Forecast")
st.caption("IEX RTM, 15-minute blocks. Saved results, not live prices.")

st.header("Next auction forecast")
columns = st.columns(len(forecast))
for column, (start, row) in zip(columns, forecast.iterrows()):
    column.metric(
        start.strftime("%d %b %Y, %H:%M"),
        f"Rs {row['Forecast_MCP']:,.0f}/MWh",
        f"{row['Forecast_MCP'] - row['Last_Known_MCP']:+,.0f} vs last known price",
        delta_color="off"
    )
    column.write(f"Likely range: Rs {row['Low_80']:,.0f} to {row['High_80']:,.0f}")

for column, (start, row) in zip(columns, forecast.iterrows()):
    column.write(f"Spike-start probability: {row['Spike_Start_Probability_%']:.1f}%")

st.header("Actual versus predicted")
model = st.selectbox("Model", [c for c in pred.columns if c != "Actual"],
                     index=list(pred.columns).index("LightGBM") - 1)
first, last = pred.index.min().date(), pred.index.max().date()
left, right = st.columns(2)
start = left.date_input("From", pd.Timestamp("2026-10-24").date(), min_value=first, max_value=last)
end = right.date_input("To", last, min_value=first, max_value=last)

if start > end:
    st.warning("The From date must be before the To date.")
else:
    view = pred.loc[str(start):str(end), ["Actual", model]]
    st.line_chart(view)
    st.write(f"MAE for this period: Rs {(view['Actual'] - view[model]).abs().mean():,.0f}/MWh")

st.header("Model comparison (April to October 2026)")
st.dataframe(results)
st.altair_chart(alt.Chart(results.reset_index()).mark_bar().encode(
    x=alt.X("MAE", title="MAE (Rs/MWh), lower is better"), y=alt.Y("Model", sort="x", title=None)))

st.header("Price spikes (Rs 9,000/MWh or more)")
st.dataframe(spikes)
st.info("Price models mostly find spikes that have already started. The separate warning model below targets the first blocks.")

st.subheader("Spike-start warnings")
st.dataframe(pd.read_csv(folder / "spike_start_results.csv", index_col=0))

st.header("Feature importance")
st.altair_chart(alt.Chart(importance.reset_index()).mark_bar().encode(
    x=alt.X("MAE_Increase", title="Rise in MAE when the feature is shuffled (Rs/MWh)"),
    y=alt.Y("Feature", sort="-x", title=None)))
