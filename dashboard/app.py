from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Zippto Night Owl', layout='wide')
BANDS = ['Night 00-04', 'Morning 04-12', 'Afternoon 12-17', 'Evening 17-22', 'Late 22-24']

@st.cache_data
def load():
    d = pd.read_parquet(Path(__file__).parent / 'orders.parquet')
    d['band'] = pd.cut(d.hr, [0, 4, 12, 17, 22, 24], right=False, labels=BANDS).astype(str)
    return d

d = load()
st.title('Zippto Night Owl: do late-night orders make money?')
st.caption('Cleaned, delivered orders. Times in IST. Night delivery launched in week 9 (28 Sep 2026).')

s = st.sidebar
cities = s.multiselect('City', sorted(d.city.unique()), help='Empty means all')
bands = s.multiselect('Hour band', BANDS, help='Empty means all')
weeks = s.slider('Week', 1, 16, (9, 16))
groups = s.multiselect('Experiment group', ['control', 'free_delivery'], help='Empty means all')

f = d[d.week.between(*weeks)]
for col, chosen in [('city', cities), ('band', bands), ('grp', groups)]:
    if chosen:
        f = f[f[col].isin(chosen)]
if f.empty:
    st.warning('No orders match these filters.')
    st.stop()

def summary(x):
    per_customer = x.customer_id.value_counts()
    return {'Orders': len(x), 'GMV (₹)': x.gmv.sum(), 'AOV (₹)': x.gmv.mean(),
            'Margin per order (₹)': x.margin.mean(), 'Repeat rate (%)': 100 * (per_customer >= 2).mean(),
            'On-time (%)': 100 * x.on_time.mean()}

for col, (name, value) in zip(st.columns(6), summary(f).items()):
    col.metric(name, f'{value:,.0f}' if name in ('Orders', 'GMV (₹)') else f'{value:,.2f}')

st.subheader('Margin per order by city and hour band (₹)')
pivot = f.pivot_table(index='city', columns='band', values='margin', aggfunc='mean')
st.dataframe(pivot[[b for b in BANDS if b in pivot]].round(2), width='stretch')

st.subheader('Weekly trend')
metric = st.selectbox('Metric', list(summary(f)))
trend = pd.DataFrame({w: summary(x) for w, x in f.groupby('week')}).T
st.line_chart(trend[metric])

st.subheader('Drill down')
options = {'City': 'city', 'Store': 'store_id', 'Hour': 'hr', 'Week': 'week', 'Experiment group': 'grp'}
by = st.selectbox('Break down by', list(options))
table = pd.DataFrame({k: summary(x) for k, x in f.groupby(options[by])}).T
st.dataframe(table.round(2), width='stretch')
pick = st.selectbox(f'Open one {by.lower()} by hour', table.index)
one = f[f[options[by]] == pick]
st.dataframe(pd.DataFrame({h: summary(x) for h, x in one.groupby('hr')}).T.round(2), width='stretch')

st.caption('Night margin includes the night store cost (₹2,300 per night-enabled store per night), '
           'shared across that city’s night orders in the week. Refunds are not deducted from margin. '
           'Repeat rate: share of customers with 2 or more orders within the current filters.')
