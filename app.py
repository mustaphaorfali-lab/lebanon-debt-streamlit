"""
Lebanon's external debt, an interactive view.
MSBA 325, Mustapha Orfali. Data: World Bank International Debt Statistics,
published as a PKGCube through the AUB CODEC project.
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RED, BLUE, GOLD, GREEN = "#a8322d", "#036a96", "#d4a017", "#2e7d4f"
INK, INK2, GRID, PAPER = "#1a1714", "#6b645b", "#e2dcd1", "#f5f1ea"

st.set_page_config(page_title="Lebanon's external debt",
                   page_icon="🇱🇧", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv("Lebanon_External_Debt.csv")
    wide = df.pivot(index="refPeriod", columns="Indicator Code", values="Value")
    return wide


wide = load()
bn = wide / 1e9

DEBT = "DT.DOD.DECT.CD"
COMPONENTS = {"DT.DOD.DPPG.CD": ("Government debt", RED),
              "DT.DOD.DSTC.CD": ("Short-term debt", GOLD),
              "DT.DOD.DIMF.CD": ("Owed to the IMF", GREEN),
              "DT.DOD.DPNG.CD": ("Banks & companies", BLUE)}

# each denominator covers different years in the data, which is why the
# year slider has to depend on the radio choice
DENOMINATORS = {
    "US dollars": dict(code=None, unit="US$ billions", fmt="${:,.1f}bn"),
    "Gross national income": dict(code="NY.GNP.MKTP.CD", unit="% of GNI", fmt="{:,.0f}%"),
    "Total reserves": dict(code="FI.RES.TOTL.CD", unit="% of reserves", fmt="{:,.0f}%"),
    "Exports of goods and services": dict(code="BX.GSR.TOTL.CD", unit="% of exports", fmt="{:,.0f}%"),
}


def series_for(choice):
    """Debt measured against the chosen denominator, plus its usable year range."""
    spec = DENOMINATORS[choice]
    if spec["code"] is None:
        s = bn[DEBT].dropna()
    else:
        s = (wide[DEBT] / wide[spec["code"]] * 100).dropna()
    return s, spec


def measured(choice):
    """'in US dollars' or 'as % of gross national income' etc."""
    return "in US dollars" if choice == "US dollars" else f"as % of {choice.lower()}"


st.title("Lebanon's external debt")
st.markdown(
    "Between 2018 and 2021, Lebanon's external debt **fell** 16% in dollars, while its national "
    "income fell 60%. So is the debt problem getting better or worse? It depends on what the debt "
    "is compared to. The static Plotly chart had to pick one view. Here you can switch between "
    "them yourself."
)
st.caption(
    "World Bank *International Debt Statistics*, Lebanon, via the AUB CODEC project · "
    "PKGCube `f786e558d28b67f105218f50dba775a2`"
)
st.divider()

# ----------------------------------------------------------------- controls
left, right = st.columns([1, 1.6])

with left:
    choice = st.radio(
        "**1. Measure the debt against**",
        list(DENOMINATORS), index=0,
        help="Changing this changes which years exist in the data, so the slider moves with it.",
    )

series, spec = series_for(choice)
lo, hi = int(series.index.min()), int(series.index.max())

with right:
    yr0, yr1 = st.slider(
        f"**2. Years** (for {choice}, the data covers {lo} to {hi})",
        min_value=lo, max_value=hi, value=(max(lo, 2018), hi), step=1,
    )
    if choice != "US dollars":
        st.caption(
            f"The World Bank only has {choice.lower()} for Lebanon from {lo} to {hi}, so that's all "
            f"the slider offers. Switch back to US dollars and you get 1970 to 2022 again."
        )

window = series.loc[yr0:yr1]

# ------------------------------------------------------------------- change
if len(window) >= 2:
    first, last = window.iloc[0], window.iloc[-1]
    pct = (last / first - 1) * 100
    direction = "fell" if pct < 0 else "rose"
    a, b, c = st.columns(3)
    a.metric(f"{window.index[0]}", spec["fmt"].format(first))
    b.metric(f"{window.index[-1]}", spec["fmt"].format(last))
    c.metric("Change over the window", f"{pct:+,.0f}%",
             help="Same debt and same years, only the comparison changed.")
    st.markdown(
        f"Measured {measured(choice)}, Lebanon's external debt **{direction} "
        f"{abs(pct):,.0f}%** between {window.index[0]} and {window.index[-1]}."
    )

# ------------------------------------------------------------------ chart 1
fig = go.Figure(go.Scatter(
    x=window.index, y=window.values, mode="lines+markers" if len(window) <= 6 else "lines",
    line=dict(color=RED, width=3),
    hovertemplate="%{x}<br>" + spec["fmt"].replace("{:,.1f}", "%{y:,.1f}").replace("{:,.0f}", "%{y:,.0f}")
                  + "<extra></extra>"))
if 2019 in window.index:
    fig.add_vline(x=2019, line=dict(color=INK2, width=1, dash="dot"))
    fig.add_annotation(x=2019, y=1.02, yref="paper", text="Oct 2019", showarrow=False,
                       xanchor="right", xshift=-6, font=dict(size=13, color=INK2))
fig.update_layout(
    template="plotly_white", height=420,
    margin=dict(l=70, r=40, t=50, b=60),
    plot_bgcolor=PAPER, paper_bgcolor=PAPER, showlegend=False,
    font=dict(family="Helvetica Neue, Arial, sans-serif", size=15, color=INK2),
    title=dict(text=f"<b>External debt, {measured(choice)}</b>", x=0, font=dict(size=18, color=INK)))
fig.update_xaxes(showgrid=False, linecolor=GRID, ticks="outside", tickcolor=GRID, dtick=1 if len(window) <= 6 else None)
fig.update_yaxes(title=spec["unit"], gridcolor=GRID, zeroline=False, linecolor="rgba(0,0,0,0)")
st.plotly_chart(fig, width="stretch", theme=None)

# ------------------------------------------------------------------ chart 2
end = int(window.index[-1]) if len(window) else hi
avail = {k: v for k, v in COMPONENTS.items() if pd.notna(bn.loc[end, k])}
if avail:
    vals = [bn.loc[end, k] for k in avail]
    fig2 = go.Figure(go.Pie(
        labels=[avail[k][0] for k in avail], values=vals,
        marker=dict(colors=[avail[k][1] for k in avail], line=dict(width=2.5, color=PAPER)),
        sort=False, direction="clockwise",
        texttemplate="<b>%{label}</b><br>$%{value:.1f}bn · %{percent:.1%}",
        textfont=dict(size=14, color="#ffffff"), insidetextorientation="horizontal",
        outsidetextfont=dict(size=14, color=INK),   # labels pushed outside the pie need dark text
        hovertemplate="%{label}<br>$%{value:.1f}bn<extra></extra>"))
    fig2.update_layout(
        template="plotly_white", height=430, margin=dict(l=40, r=40, t=60, b=40),
        plot_bgcolor=PAPER, paper_bgcolor=PAPER, showlegend=False,
        font=dict(family="Helvetica Neue, Arial, sans-serif", size=15, color=INK2),
        title=dict(text=f"<b>What the debt is made of, {end}</b>", x=0,
                   font=dict(size=18, color=INK)))
    st.plotly_chart(fig2, width="stretch", theme=None)
    st.caption(
        "This breakdown is for the last year in your window, so moving the slider moves it through "
        "time. Some parts only show up once the World Bank starts reporting them: debt owed by banks "
        "and companies from 1995, and IMF loans from 1999."
    )

# ----------------------------------------------------------------- insights
st.divider()
st.subheader("Two things the static chart couldn't show")

i1, i2 = st.columns(2)
with i1:
    st.markdown(
        "**Better or worse depends on what you compare it to.**\n\n"
        "In US dollars, from 2018 to 2021, the debt falls about 16%. Switch to gross national income "
        "for the same years and it goes up by about 110%, from 148% of GNI to 309%. The debt is the "
        "same in both. What changed is income. A static chart has to pick one of these and leave the "
        "other out."
    )
with i2:
    st.markdown(
        "**Who owes the debt changed a lot, and the total hides it.**\n\n"
        "If the window ends in 1999, the government owes two thirds of the debt and banks and "
        "companies owe 8%. If it ends in 2022, the government is down to about half and banks and "
        "companies are up to 26%. A big part of that change happens in one year: their debt goes from "
        "\\$0.5bn in 2007 to \\$20bn in 2008. The data does not explain it, but a jump that size looks "
        "more like a change in what the World Bank counts than real borrowing. Either way, in 2022 the "
        "government's debt (in default since March 2020) plus short-term debt make up 73% of what "
        "Lebanon owes."
    )

# ---------------------------------------------------- design justifications
st.divider()
st.subheader("Design justifications")

with st.expander("**Control 1: what to measure the debt against (radio buttons)**"):
    st.markdown(
        "**The question it answers:** is Lebanon's debt problem getting better or worse? You can't "
        "answer that without picking something to compare the debt to, and that choice changes the "
        "answer. So the user picks.\n\n"
        "**Why radio buttons:** there are only four options and you can only use one at a time, so "
        "radio buttons show all of them at once. A dropdown would hide three of them and make the "
        "first one look like the default answer. A multiselect would put dollars and percentages on "
        "the same axis, which doesn't make sense.\n\n"
        "**Course concept (context):** a number on its own means nothing without something to compare "
        "it to. This control makes that comparison the thing the user changes, instead of a choice "
        "made for them in advance."
    )

with st.expander("**Control 2: the year range (slider that depends on control 1)**"):
    st.markdown(
        "**The question it answers:** does the story still hold over a different time period? Crisis "
        "charts are easy to cherry-pick by cropping the years, so the slider lets people check "
        "that themselves.\n\n"
        "**Why a slider, and how it's linked:** the slider's range comes from whatever you picked in "
        "control 1, because the World Bank doesn't have the same years for everything. Dollars go from "
        "1970 to 2022, GNI only from 1989 to 2021, and exports only from 2002. If the two controls were "
        "separate, you could ask for 1975 measured against exports and just get an empty chart. This "
        "way the slider only offers years that exist for your choice.\n\n"
        "**Course concept (reducing clutter):** the other option was to draw all four measures at once "
        "with a legend, which means four lines in two different units. Showing one line at a time with "
        "a clear title gives the same information without the decoding."
    )

st.divider()
st.caption(
    "Built with Streamlit and Plotly. Data: World Bank *International Debt Statistics* for Lebanon, "
    "from the AUB CODEC portal (linked.aub.edu.lb)."
)
