# Lebanon's external debt, interactive

MSBA 325 | Mustapha Orfali | American University of Beirut

**Live app:** https://lebanon-debt-orfali.streamlit.app

An interactive version of two charts from the MSBA 325 Plotly assignment, using the same data:
Lebanon's external debt from the World Bank's International Debt Statistics, published as a
PKGCube on the AUB CODEC portal (linked.aub.edu.lb) and exported to CSV.

The page asks whether Lebanon's debt problem is getting better or worse, and lets you
answer it yourself by choosing what to measure the debt against.

## The two controls

1. **Measure the debt against:** US dollars, gross national income, total reserves or exports.
2. **Years:** a range slider whose limits come from control 1, because the World Bank covers
   different years for each measure (dollars 1970 to 2022, GNI 1989 to 2021, exports 2002 to 2022).

The design justifications for both are on the page, at the bottom.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py`: the app
- `Lebanon_External_Debt.csv`: the PKGCube export (2,112 rows, 57 indicators, 1960 to 2022)
- `requirements.txt`
- `.streamlit/config.toml`: keeps the page in the light theme so the chart labels stay readable
