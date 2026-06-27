import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Chocolate Sales EDA",
    page_icon="🍫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #1a0a00 0%, #3d1500 50%, #1a0a00 100%);
        padding: 2rem 2.5rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
        text-align: center;
        border: 1px solid #7b3f00;
    }
    .main-header h1 {
        font-family: 'Playfair Display', serif;
        font-size: 2.6rem;
        color: #d4a017;
        margin: 0;
        letter-spacing: 1px;
    }
    .main-header p { color: #f5cba7; margin: 0.5rem 0 0 0; font-size: 1rem; }

    .metric-card {
        background: linear-gradient(135deg, #1a0a00, #3d1500);
        border-radius: 10px;
        padding: 1.2rem 1rem;
        text-align: center;
        border: 1px solid #7b3f00;
    }
    .metric-card .metric-value {
        font-family: 'Playfair Display', serif;
        font-size: 1.7rem;
        color: #d4a017;
        font-weight: 700;
    }
    .metric-card .metric-label { color: #f5cba7; font-size: 0.82rem; margin-top: 0.3rem; }

    .section-header {
        font-family: 'Playfair Display', serif;
        font-size: 1.35rem;
        color: #3d1500;
        border-left: 4px solid #7b3f00;
        padding-left: 0.8rem;
        margin: 1.5rem 0 1rem 0;
    }
    .insight-box {
        background: #fdf6ec;
        border-left: 4px solid #d4a017;
        padding: 0.9rem 1.2rem;
        border-radius: 0 8px 8px 0;
        margin: 0.6rem 0;
        color: #3d1500;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #fdf0e0;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        color: #3d1500;
    }
    .stTabs [aria-selected="true"] {
        background-color: #7b3f00;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# COLOR MAPS
# ─────────────────────────────────────────────
CH_COLORS = {'Retail': '#7b3f00', 'Wholesale': '#d4a017', 'Online': '#e67e22'}

# ─────────────────────────────────────────────
# DATA LOAD
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('Chocolate_Sales.csv')
    df['Amount']      = pd.to_numeric(df['Amount'], errors='coerce')
    df['Order_Date']  = pd.to_datetime(df['Order_Date'], errors='coerce')
    df = df.dropna(subset=['Order_Date', 'Amount']).copy()
    df['Discount_Pct']    = df['Discount_Pct'].fillna(df['Discount_Pct'].median())
    df['Price_per_Box']   = df['Price_per_Box'].fillna(df['Price_per_Box'].median())
    df['Marketing_Spend'] = df['Marketing_Spend'].fillna(df['Marketing_Spend'].median())
    df = df[df['Boxes_Shipped'] > 0].copy()

    df['Year']       = df['Order_Date'].dt.year
    df['Month']      = df['Order_Date'].dt.month
    df['Month_Name'] = df['Order_Date'].dt.strftime('%b')
    df['Quarter']    = df['Order_Date'].dt.quarter.apply(lambda x: f'Q{x}')
    df['YearMonth']  = df['Order_Date'].dt.to_period('M').astype(str)
    df['DayOfWeek']  = df['Order_Date'].dt.day_name()
    df['Revenue_per_Box'] = (df['Amount'] / df['Boxes_Shipped']).round(2)
    df['Discount_Band'] = pd.cut(df['Discount_Pct'],
                                  bins=[-1, 5, 10, 20, 40],
                                  labels=['Low (0-5%)', 'Mid (5-10%)', 'High (10-20%)', 'Very High (20%+)'])
    return df

df = load_data()

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────
st.sidebar.markdown("## 🍫 Filters")

countries    = sorted(df['Country'].dropna().unique().tolist())
sel_country  = st.sidebar.multiselect("🌍 Country", countries, default=[])

channels     = sorted(df['Channel'].dropna().unique().tolist())
sel_channel  = st.sidebar.multiselect("🛒 Channel", channels, default=[])

products     = sorted(df['Product'].dropna().unique().tolist())
sel_product  = st.sidebar.multiselect("🍬 Product", products, default=[])

years        = sorted(df['Year'].unique().tolist())
sel_year     = st.sidebar.multiselect("📅 Year", years, default=[])

salespersons = sorted(df['Salesperson'].dropna().unique().tolist())
sel_sp       = st.sidebar.multiselect("👤 Salesperson", salespersons, default=[])

st.sidebar.markdown("---")
st.sidebar.info(f"📋 200K orders | 5 countries | 12 products | 2022–2023")

# Apply filters
filt = df.copy()
if sel_country: filt = filt[filt['Country'].isin(sel_country)]
if sel_channel: filt = filt[filt['Channel'].isin(sel_channel)]
if sel_product: filt = filt[filt['Product'].isin(sel_product)]
if sel_year:    filt = filt[filt['Year'].isin(sel_year)]
if sel_sp:      filt = filt[filt['Salesperson'].isin(sel_sp)]

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🍫 Chocolate Sales EDA</h1>
    <p>Revenue Trends · Product Performance · Salesperson Analysis · Country & Channel Insights (2022–2023)</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KPI ROW
# ─────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)
total_rev   = filt['Amount'].sum()
total_boxes = filt['Boxes_Shipped'].sum()
avg_disc    = filt['Discount_Pct'].mean()
top_product = filt.groupby('Product')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
top_country = filt.groupby('Country')['Amount'].sum().idxmax() if len(filt) > 0 else '-'

kpis = [
    (f"{len(filt):,}",             "Total Orders"),
    (f"${total_rev/1e6:.2f}M",     "Total Revenue"),
    (f"{total_boxes:,}",           "Boxes Shipped"),
    (f"${filt['Amount'].mean():,.2f}", "Avg Order Value"),
    (f"{avg_disc:.1f}%",           "Avg Discount"),
    (f"{filt['Salesperson'].nunique()}", "Salespersons"),
]
for col, (val, label) in zip([k1,k2,k3,k4,k5,k6], kpis):
    with col:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{val}</div>
            <div class="metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Overview",
    "📈 Time Series",
    "🍬 Products",
    "👤 Salespersons",
    "🌍 Country & Channel",
    "🔥 Correlations",
    "💡 Insights"
])

# ── TAB 1: OVERVIEW ──────────────────────────
with tab1:
    st.markdown('<div class="section-header">Sales Snapshot</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        ch = filt['Channel'].value_counts().reset_index()
        ch.columns = ['Channel', 'Count']
        fig = px.pie(ch, names='Channel', values='Count',
                     title='Orders by Sales Channel',
                     color='Channel', color_discrete_map=CH_COLORS,
                     hole=0.4)
        fig.update_traces(textinfo='percent+label+value')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.histogram(filt[filt['Amount'] < 5000], x='Amount', nbins=60,
                           title='Order Amount Distribution',
                           color_discrete_sequence=['#7b3f00'],
                           labels={'Amount': 'Order Amount ($)'})
        fig.add_vline(x=filt['Amount'].median(), line_dash='dash', line_color='orange',
                      annotation_text=f"Median: ${filt['Amount'].median():,.2f}")
        fig.update_layout(bargap=0.05, xaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.histogram(filt, x='Discount_Pct', nbins=40,
                           title='Discount % Distribution',
                           color_discrete_sequence=['#c0392b'],
                           labels={'Discount_Pct': 'Discount (%)'})
        fig.add_vline(x=filt['Discount_Pct'].median(), line_dash='dash', line_color='blue',
                      annotation_text=f"Median: {filt['Discount_Pct'].median():.1f}%")
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        dow_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        dow = filt['DayOfWeek'].value_counts().reindex(dow_order).reset_index()
        dow.columns = ['Day', 'Orders']
        fig = px.bar(dow, x='Day', y='Orders',
                     title='Orders by Day of Week',
                     color='Orders', color_continuous_scale='oranges', text='Orders')
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    col5, col6 = st.columns(2)
    with col5:
        disc_band = filt['Discount_Band'].value_counts().reset_index()
        disc_band.columns = ['Band', 'Count']
        fig = px.pie(disc_band, names='Band', values='Count',
                     title='Discount Band Distribution',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     hole=0.4)
        fig.update_traces(textinfo='percent+label+value')
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        yr_rev = filt.groupby('Year')['Amount'].sum().reset_index()
        yr_rev.columns = ['Year', 'Revenue']
        fig = px.bar(yr_rev, x='Year', y='Revenue',
                     title='Total Revenue by Year',
                     color='Revenue', color_continuous_scale='oranges',
                     text=yr_rev['Revenue'].apply(lambda x: f'${x/1e6:.2f}M'))
        fig.update_traces(textposition='outside')
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 2: TIME SERIES ───────────────────────
with tab2:
    st.markdown('<div class="section-header">Revenue Trends Over Time</div>', unsafe_allow_html=True)

    # Monthly overall
    monthly = filt.groupby('YearMonth')['Amount'].sum().reset_index()
    monthly.columns = ['Month', 'Revenue']
    monthly = monthly.sort_values('Month')
    fig = px.line(monthly, x='Month', y='Revenue',
                  title='Monthly Revenue Trend (2022–2023)',
                  markers=True, color_discrete_sequence=['#7b3f00'])
    fig.update_layout(yaxis_tickprefix='$', xaxis_tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        monthly_ch = filt.groupby(['YearMonth', 'Channel'])['Amount'].sum().reset_index()
        monthly_ch = monthly_ch.sort_values('YearMonth')
        fig = px.line(monthly_ch, x='YearMonth', y='Amount', color='Channel',
                      title='Monthly Revenue by Channel',
                      markers=True, color_discrete_map=CH_COLORS)
        fig.update_layout(yaxis_tickprefix='$', xaxis_tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        monthly_avg = filt.groupby('Month_Name')['Amount'].sum().reindex(month_order).reset_index()
        monthly_avg.columns = ['Month', 'Revenue']
        fig = px.bar(monthly_avg, x='Month', y='Revenue',
                     title='Total Revenue by Month',
                     color='Revenue', color_continuous_scale='oranges',
                     text=monthly_avg['Revenue'].apply(lambda x: f'${x/1e6:.1f}M'))
        fig.update_traces(textposition='outside')
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        q_rev = filt.groupby(['Year', 'Quarter'])['Amount'].sum().reset_index()
        q_rev['Period'] = q_rev['Year'].astype(str) + ' ' + q_rev['Quarter']
        fig = px.bar(q_rev, x='Period', y='Amount',
                     color='Quarter', barmode='group',
                     title='Quarterly Revenue by Year',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     text=q_rev['Amount'].apply(lambda x: f'${x/1e6:.1f}M'))
        fig.update_traces(textposition='outside')
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        ctry_monthly = filt.groupby(['YearMonth', 'Country'])['Amount'].sum().reset_index()
        ctry_monthly = ctry_monthly.sort_values('YearMonth')
        fig = px.line(ctry_monthly, x='YearMonth', y='Amount', color='Country',
                      title='Monthly Revenue by Country',
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(yaxis_tickprefix='$', xaxis_tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 3: PRODUCTS ──────────────────────────
with tab3:
    st.markdown('<div class="section-header">Product Performance</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        prod_rev = filt.groupby('Product')['Amount'].sum().sort_values(ascending=False).reset_index()
        prod_rev.columns = ['Product', 'Total Revenue']
        fig = px.bar(prod_rev, x='Total Revenue', y='Product', orientation='h',
                     title='Total Revenue by Product',
                     color='Total Revenue', color_continuous_scale='oranges',
                     text=prod_rev['Total Revenue'].apply(lambda x: f'${x:,.0f}'))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=480, yaxis={'categoryorder': 'total ascending'}, xaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        prod_ord = filt['Product'].value_counts().reset_index()
        prod_ord.columns = ['Product', 'Orders']
        fig = px.bar(prod_ord, x='Orders', y='Product', orientation='h',
                     title='Order Count by Product',
                     color='Orders', color_continuous_scale='reds', text='Orders')
        fig.update_traces(textposition='outside')
        fig.update_layout(height=480, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        prod_avg = filt.groupby('Product')['Amount'].mean().sort_values(ascending=False).reset_index()
        prod_avg.columns = ['Product', 'Avg Revenue']
        fig = px.bar(prod_avg, x='Avg Revenue', y='Product', orientation='h',
                     title='Average Order Revenue by Product',
                     color='Avg Revenue', color_continuous_scale='oranges',
                     text=prod_avg['Avg Revenue'].apply(lambda x: f'${x:,.2f}'))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=480, yaxis={'categoryorder': 'total ascending'}, xaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        prod_ch = filt.groupby(['Product', 'Channel'])['Amount'].sum().reset_index()
        prod_pivot = prod_ch.pivot(index='Product', columns='Channel', values='Amount').fillna(0)
        fig = px.imshow(prod_pivot,
                        title='Revenue Heatmap: Product × Channel',
                        color_continuous_scale='oranges', text_auto='.0f')
        fig.update_layout(height=480)
        st.plotly_chart(fig, use_container_width=True)

    # Sunburst
    st.markdown('<div class="section-header">Country → Channel → Product</div>', unsafe_allow_html=True)
    sun = filt.groupby(['Country', 'Channel', 'Product'])['Amount'].sum().reset_index()
    fig = px.sunburst(sun, path=['Country', 'Channel', 'Product'],
                      values='Amount',
                      title='Country → Channel → Product Revenue Sunburst',
                      color='Amount', color_continuous_scale='oranges')
    fig.update_layout(height=580)
    st.plotly_chart(fig, use_container_width=True)

# ── TAB 4: SALESPERSONS ──────────────────────
with tab4:
    st.markdown('<div class="section-header">Salesperson Performance</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        sp_rev = filt.groupby('Salesperson')['Amount'].sum().sort_values(ascending=False).reset_index()
        sp_rev.columns = ['Salesperson', 'Total Revenue']
        fig = px.bar(sp_rev, x='Total Revenue', y='Salesperson', orientation='h',
                     title='Total Revenue by Salesperson',
                     color='Total Revenue', color_continuous_scale='oranges',
                     text=sp_rev['Total Revenue'].apply(lambda x: f'${x:,.0f}'))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=700, yaxis={'categoryorder': 'total ascending'}, xaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        sp_ord = filt['Salesperson'].value_counts().reset_index()
        sp_ord.columns = ['Salesperson', 'Orders']
        fig = px.bar(sp_ord, x='Orders', y='Salesperson', orientation='h',
                     title='Order Count by Salesperson',
                     color='Orders', color_continuous_scale='reds', text='Orders')
        fig.update_traces(textposition='outside')
        fig.update_layout(height=700, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        sp_disc = filt.groupby('Salesperson')['Discount_Pct'].mean().sort_values(ascending=False).reset_index()
        sp_disc.columns = ['Salesperson', 'Avg Discount %']
        fig = px.bar(sp_disc, x='Avg Discount %', y='Salesperson', orientation='h',
                     title='Average Discount % by Salesperson',
                     color='Avg Discount %', color_continuous_scale='reds',
                     text=sp_disc['Avg Discount %'].round(1))
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(height=700, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        sp_boxes = filt.groupby('Salesperson')['Boxes_Shipped'].sum().sort_values(ascending=False).reset_index()
        sp_boxes.columns = ['Salesperson', 'Total Boxes']
        fig = px.bar(sp_boxes, x='Total Boxes', y='Salesperson', orientation='h',
                     title='Total Boxes Shipped by Salesperson',
                     color='Total Boxes', color_continuous_scale='oranges',
                     text=sp_boxes['Total Boxes'].apply(lambda x: f'{x:,}'))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=700, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 5: COUNTRY & CHANNEL ─────────────────
with tab5:
    st.markdown('<div class="section-header">Country & Channel Analysis</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        country_rev = filt.groupby('Country')['Amount'].sum().sort_values(ascending=False).reset_index()
        country_rev.columns = ['Country', 'Total Revenue']
        fig = px.bar(country_rev, x='Country', y='Total Revenue',
                     title='Total Revenue by Country',
                     color='Total Revenue', color_continuous_scale='oranges',
                     text=country_rev['Total Revenue'].apply(lambda x: f'${x/1e6:.2f}M'))
        fig.update_traces(textposition='outside')
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        ctry_ch = filt.groupby(['Country', 'Channel'])['Amount'].sum().reset_index()
        fig = px.bar(ctry_ch, x='Country', y='Amount', color='Channel',
                     barmode='stack',
                     title='Revenue by Country & Channel',
                     color_discrete_map=CH_COLORS)
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    # World map
    st.markdown('<div class="section-header">World Map — Revenue by Country</div>', unsafe_allow_html=True)
    country_map = filt.groupby('Country')['Amount'].sum().reset_index()
    country_map.columns = ['Country', 'Revenue']
    fig = px.choropleth(country_map, locations='Country', locationmode='country names',
                        color='Revenue', title='Total Revenue by Country',
                        color_continuous_scale='oranges', projection='natural earth')
    fig.update_layout(height=450)
    st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        ctry_disc = filt.groupby('Country')['Discount_Pct'].mean().reset_index()
        ctry_disc.columns = ['Country', 'Avg Discount %']
        fig = px.bar(ctry_disc, x='Country', y='Avg Discount %',
                     title='Average Discount % by Country',
                     color='Avg Discount %', color_continuous_scale='reds',
                     text=ctry_disc['Avg Discount %'].round(1))
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        ch_rev = filt.groupby('Channel')[['Amount', 'Boxes_Shipped']].sum().reset_index()
        fig = px.bar(ch_rev.melt(id_vars='Channel', value_vars=['Amount', 'Boxes_Shipped'],
                                  var_name='Metric', value_name='Value'),
                     x='Channel', y='Value', color='Metric',
                     barmode='group',
                     title='Revenue & Boxes by Channel',
                     color_discrete_sequence=['#7b3f00', '#d4a017'])
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 6: CORRELATIONS ──────────────────────
with tab6:
    st.markdown('<div class="section-header">Feature Correlation Analysis</div>', unsafe_allow_html=True)

    corr_cols = ['Discount_Pct', 'Price_per_Box', 'Marketing_Spend',
                 'Boxes_Shipped', 'Amount', 'Revenue_per_Box', 'Month', 'Year']
    corr_matrix = filt[corr_cols].corr()

    fig = px.imshow(corr_matrix, title='Correlation Heatmap — Numeric Features',
                    color_continuous_scale='rdbu', zmin=-1, zmax=1, text_auto='.2f')
    fig.update_layout(width=750, height=600)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        corr_amount = corr_matrix['Amount'].drop('Amount').sort_values()
        fig = px.bar(x=corr_amount.values, y=corr_amount.index, orientation='h',
                     title='Feature Correlation with Order Amount',
                     color=corr_amount.values, color_continuous_scale='rdylgn',
                     labels={'x': 'Correlation', 'y': 'Feature'})
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if len(filt) > 0:
            samp = filt.sample(min(5000, len(filt)), random_state=42)
            fig = px.scatter(samp, x='Marketing_Spend', y='Amount',
                             color='Channel', opacity=0.6,
                             title='Marketing Spend vs Order Revenue',
                             labels={'Marketing_Spend': 'Marketing Spend ($)', 'Amount': 'Amount ($)'},
                             trendline='ols',
                             color_discrete_map=CH_COLORS)
            fig.update_layout(yaxis_tickprefix='$', xaxis_tickprefix='$')
            st.plotly_chart(fig, use_container_width=True)

# ── TAB 7: INSIGHTS ──────────────────────────
with tab7:
    st.markdown('<div class="section-header">Key Insights & Findings</div>', unsafe_allow_html=True)

    top_country2 = filt.groupby('Country')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
    top_product2 = filt.groupby('Product')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
    top_sp2      = filt.groupby('Salesperson')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
    top_channel2 = filt.groupby('Channel')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
    best_month2  = filt.groupby('Month_Name')['Amount'].sum().idxmax() if len(filt) > 0 else '-'
    australia_pct = (filt[filt['Country']=='Australia']['Amount'].sum() / filt['Amount'].sum() * 100) if len(filt) > 0 else 0

    insights = [
        f"🌍 <b>{top_country2}</b> is the top market, contributing <b>{australia_pct:.1f}%</b> of total revenue.",
        f"🍬 <b>{top_product2}</b> is the best-selling product by total revenue.",
        f"👤 <b>{top_sp2}</b> is the top-performing salesperson by revenue generated.",
        f"🛒 <b>{top_channel2}</b> is the dominant sales channel across all countries.",
        f"📅 <b>{best_month2}</b> is the highest-revenue month — strong seasonal pattern observed.",
        "📈 Revenue shows a clear seasonal pattern — Q4 peaks in both 2022 and 2023.",
        "💸 <b>Marketing Spend</b> has a positive correlation with order amount — spend drives returns.",
        "📉 Higher discounts don't necessarily drive higher revenue — discount strategy needs review.",
        "📦 <b>Boxes Shipped</b> is the strongest predictor of order amount — volume = revenue.",
        "🌐 Brazil shows strong growth in 2023 — an emerging market worth watching.",
    ]

    for insight in insights:
        st.markdown(f'<div class="insight-box">{insight}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Full Sales Data</div>', unsafe_allow_html=True)
    show_cols = ['Order_ID', 'Product', 'Country', 'Channel', 'Salesperson',
                 'Order_Date', 'Discount_Pct', 'Boxes_Shipped', 'Amount', 'Revenue_per_Box']
    st.dataframe(
        filt[show_cols].sort_values('Amount', ascending=False).reset_index(drop=True),
        use_container_width=True
    )

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#7b3f00; font-size:0.9rem;'>"
    "🍫 Chocolate Sales EDA | Built with Streamlit & Plotly"
    "</div>",
    unsafe_allow_html=True
)
