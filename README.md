# 🍫 Chocolate Sales EDA (2022–2023)

An end-to-end Exploratory Data Analysis project on global chocolate sales data — covering 200,000 orders across 5 countries, 12 products, and 25 salespersons to uncover revenue trends, product performance, and sales channel insights.

## 🚀 Live Demo
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)

---

## 📊 Dataset Overview

| Feature | Details |
|---|---|
| Records | 200,000 orders |
| Features | 11 columns |
| Period | Jan 2022 – Dec 2023 |
| Countries | Australia, Brazil, Germany, India, Japan |
| Products | 12 chocolate products |
| Salespersons | 25 |

### Key Columns
| Column | Description |
|---|---|
| `Order_ID` | Unique order identifier |
| `Product` | Chocolate product name |
| `Country` | Country of sale |
| `Channel` | Sales channel (Retail / Wholesale / Online) |
| `Salesperson` | Name of salesperson |
| `Order_Date` | Date of order |
| `Discount_Pct` | Discount percentage applied |
| `Price_per_Box` | Price per box ($) |
| `Marketing_Spend` | Marketing spend for order ($) |
| `Boxes_Shipped` | Number of boxes shipped |
| `Amount` | Total order revenue ($) |

---

## 🗂️ Project Structure

```
├── Chocolate_Sales.csv            # Dataset
├── Chocolate_Sales_EDA.ipynb      # Jupyter Notebook (12 sections)
├── app.py                         # Streamlit Dashboard (7 tabs)
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 📓 Notebook Sections

1. Import Libraries
2. Load & Preview Dataset
3. Dataset Overview
4. Data Cleaning & Feature Engineering
5. Univariate Analysis
6. Bivariate Analysis
7. Time Series Analysis
8. Product Performance Analysis
9. Salesperson Analysis
10. Country & Channel Analysis
11. Correlation Heatmap
12. Key Insights & Conclusions

---

## 🖥️ Streamlit Dashboard Tabs

| Tab | Content |
|---|---|
| 📊 Overview | Channel, amount distribution, discounts, day of week, yearly revenue |
| 📈 Time Series | Monthly/quarterly revenue trends, by channel & country |
| 🍬 Products | Revenue, orders, avg value, product × channel heatmap, sunburst |
| 👤 Salespersons | Revenue, orders, discounts, boxes shipped per salesperson |
| 🌍 Country & Channel | Revenue by country, world map, discount by country, channel mix |
| 🔥 Correlations | Heatmap, feature-amount correlation, marketing spend scatter |
| 💡 Insights | 10 key findings + full filtered data table |

### Sidebar Filters
- 🌍 Country
- 🛒 Channel
- 🍬 Product
- 📅 Year
- 👤 Salesperson

---

## 💡 Key Findings

- **Australia** is the dominant market — contributes ~46% of total revenue
- **70% Dark Bar** leads in order volume across all countries
- **Retail** channel drives the majority of revenue vs Wholesale & Online
- **Boxes Shipped** is the strongest predictor of order amount
- **Marketing Spend** positively correlates with order revenue
- Q4 shows consistent revenue peaks in both 2022 and 2023
- **Brazil** shows strong growth in 2023 — emerging market signal
- Higher discounts don't necessarily drive higher revenue

---

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-latest-red)
![Pandas](https://img.shields.io/badge/Pandas-latest-green)
![Plotly](https://img.shields.io/badge/Plotly-latest-purple)

---

## ⚙️ Run Locally

```bash
git clone https://github.com/bala2chandru/chocolate-sales-eda
cd chocolate-sales-eda
pip install -r requirements.txt
streamlit run app.py
```

---

## 📌 Deploy on Streamlit Cloud

1. Push repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → set `app.py` as main file → Deploy

---

## 👤 Author

**Bala Chandru**
[LinkedIn](https://linkedin.com/in/yourprofile) | [GitHub](https://github.com/bala2chandru)
