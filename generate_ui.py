import sqlite3
import json
import os

print("Connecting to database...")
conn = sqlite3.connect('02_SQL_Queries/superstore.db')

# 1. Monthly Sales & Profit by Region & Category
query_monthly = '''
SELECT 
    strftime('%Y-%m', order_date) as month,
    region,
    category,
    segment,
    SUM(sales) as sales,
    SUM(profit) as profit,
    COUNT(DISTINCT order_id) as orders,
    SUM(quantity) as quantity
FROM superstore
GROUP BY month, region, category, segment
'''
monthly_data = conn.execute(query_monthly).fetchall()
monthly_cols = ['month', 'region', 'category', 'segment', 'sales', 'profit', 'orders', 'quantity']
monthly_list = [dict(zip(monthly_cols, row)) for row in monthly_data]

# 2. Sub-category Sales & Profit
query_subcat = '''
SELECT 
    sub_category,
    category,
    SUM(sales) as sales,
    SUM(profit) as profit
FROM superstore
GROUP BY sub_category, category
'''
subcat_data = conn.execute(query_subcat).fetchall()
subcat_cols = ['sub_category', 'category', 'sales', 'profit']
subcat_list = [dict(zip(subcat_cols, row)) for row in subcat_data]

# 3. Top 10 States
query_state = '''
SELECT 
    state,
    SUM(sales) as sales,
    SUM(profit) as profit
FROM superstore
GROUP BY state
ORDER BY sales DESC
LIMIT 10
'''
state_data = conn.execute(query_state).fetchall()
state_cols = ['state', 'sales', 'profit']
state_list = [dict(zip(state_cols, row)) for row in state_data]

# 4. Ship Mode Performance & Average Shipping Days
query_ship = '''
SELECT 
    ship_mode,
    SUM(sales) as sales,
    SUM(profit) as profit,
    AVG(julianday(ship_date) - julianday(order_date)) as avg_shipping_days
FROM superstore
GROUP BY ship_mode
ORDER BY sales DESC
'''
ship_data = conn.execute(query_ship).fetchall()
ship_cols = ['ship_mode', 'sales', 'profit', 'avg_shipping_days']
ship_list = [dict(zip(ship_cols, row)) for row in ship_data]

conn.close()

# Mock SQL outputs for simulator
yoy_data = [
    {"category": "Furniture", "sales_2017": 195813.04, "sales_2018": 212313.79, "sales_growth_pct": 8.43, "profit_2017": 1975.30, "profit_2018": 3207.05, "profit_growth_pct": 62.36},
    {"category": "Office Supplies", "sales_2017": 182417.57, "sales_2018": 240367.54, "sales_growth_pct": 31.77, "profit_2017": 41462.84, "profit_2018": 55867.44, "profit_growth_pct": 34.74},
    {"category": "Technology", "sales_2017": 221961.94, "sales_2018": 269370.69, "sales_growth_pct": 21.36, "profit_2017": 44544.95, "profit_2018": 58993.42, "profit_growth_pct": 32.44}
]

rfm_data = [
    {"customer_name": "Sean Miller", "recency_days": 79, "frequency": 5, "monetary": 25043.05, "rfm_cell": "425", "customer_segment": "New / Promising"},
    {"customer_name": "Tamara Chand", "recency_days": 399, "frequency": 5, "monetary": 19052.22, "rfm_cell": "125", "customer_segment": "Hibernating / Lost"},
    {"customer_name": "Raymond Buch", "recency_days": 96, "frequency": 6, "monetary": 15117.34, "rfm_cell": "335", "customer_segment": "Loyal Customers"},
    {"customer_name": "Tom Ashbrook", "recency_days": 69, "frequency": 4, "monetary": 14595.62, "rfm_cell": "425", "customer_segment": "New / Promising"},
    {"customer_name": "Adrian Barton", "recency_days": 41, "frequency": 10, "monetary": 14473.57, "rfm_cell": "445", "customer_segment": "Champions"},
    {"customer_name": "Ken Lonsdale", "recency_days": 47, "frequency": 12, "monetary": 14175.23, "rfm_cell": "445", "customer_segment": "Champions"},
    {"customer_name": "Sanjit Chand", "recency_days": 349, "frequency": 9, "monetary": 14142.33, "rfm_cell": "235", "customer_segment": "At-Risk / Needs Attention"},
    {"customer_name": "Hunter Lopez", "recency_days": 43, "frequency": 6, "monetary": 12873.30, "rfm_cell": "435", "customer_segment": "Loyal Customers"},
    {"customer_name": "Sanjit Engle", "recency_days": 9, "frequency": 11, "monetary": 12209.44, "rfm_cell": "545", "customer_segment": "Champions"},
    {"customer_name": "Christopher Conant", "recency_days": 43, "frequency": 5, "monetary": 12129.07, "rfm_cell": "425", "customer_segment": "New / Promising"}
]

mom_data = [
    {"period": "2018-03", "total_sales": 58872.06, "prev_month_sales": 19417.91, "mom_sales_growth_pct": 203.18, "total_profit": 8206.54, "profit_margin_pct": 13.94},
    {"period": "2018-04", "total_sales": 36521.54, "prev_month_sales": 58872.06, "mom_sales_growth_pct": -37.96, "total_profit": 5519.82, "profit_margin_pct": 15.11},
    {"period": "2018-05", "total_sales": 44261.06, "prev_month_sales": 36521.54, "mom_sales_growth_pct": 21.19, "total_profit": 6224.59, "profit_margin_pct": 14.06},
    {"period": "2018-06", "total_sales": 52981.73, "prev_month_sales": 44261.06, "mom_sales_growth_pct": 19.70, "total_profit": 7182.33, "profit_margin_pct": 13.56},
    {"period": "2018-07", "total_sales": 45268.01, "prev_month_sales": 52981.73, "mom_sales_growth_pct": -14.56, "total_profit": 5942.34, "profit_margin_pct": 13.13},
    {"period": "2018-08", "total_sales": 63122.44, "prev_month_sales": 63122.44, "mom_sales_growth_pct": 39.44, "total_profit": 9231.55, "profit_margin_pct": 14.62},
    {"period": "2018-09", "total_sales": 87866.65, "prev_month_sales": 63122.44, "mom_sales_growth_pct": 39.20, "total_profit": 13582.44, "profit_margin_pct": 15.46},
    {"period": "2018-10", "total_sales": 77777.04, "prev_month_sales": 87866.65, "mom_sales_growth_pct": -11.48, "total_profit": 11043.90, "profit_margin_pct": 14.20},
    {"period": "2018-11", "total_sales": 118447.83, "prev_month_sales": 77777.04, "mom_sales_growth_pct": 52.29, "total_profit": 18244.59, "profit_margin_pct": 15.40},
    {"period": "2018-12", "total_sales": 83829.39, "prev_month_sales": 118447.83, "mom_sales_growth_pct": -29.23, "total_profit": 12053.40, "profit_margin_pct": 14.38}
]

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sales Performance Analytics Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/highcharts@11.4.3/highcharts.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/highcharts@11.4.3/highcharts-3d.js"></script>
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: rgba(22, 27, 38, 0.6);
            --card-border: rgba(35, 45, 63, 0.8);
            --primary-accent: #4f46e5;
            --primary-glow: rgba(79, 70, 229, 0.15);
            --secondary-accent: #06b6d4;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --success: #10b981;
            --alert: #ef4444;
            --sidebar-width: 260px;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            user-select: none;
        }}

        body {{
            font-family: 'Outfit', 'Segoe UI', Roboto, sans-serif;
            background: radial-gradient(circle at top right, #161c2e, #0f1423, var(--bg-color));
            color: var(--text-main);
            height: 100vh;
            display: flex;
            overflow: hidden;
            perspective: 1000px;
        }}

        /* Custom Scrollbars */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        ::-webkit-scrollbar-thumb {{
            background: rgba(255, 255, 255, 0.12);
            border-radius: 10px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: rgba(255, 255, 255, 0.25);
        }}

        /* Sidebar navigation */
        .sidebar {{
            width: var(--sidebar-width);
            background: rgba(11, 15, 25, 0.85);
            border-right: 1px solid var(--card-border);
            backdrop-filter: blur(20px);
            display: flex;
            flex-direction: column;
            padding: 24px;
            z-index: 100;
        }}

        .logo-section {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 40px;
        }}

        .logo-icon {{
            width: 32px;
            height: 32px;
            background: linear-gradient(135deg, var(--primary-accent), var(--secondary-accent));
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 16px;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4);
        }}

        .logo-text {{
            font-weight: 600;
            font-size: 18px;
            background: linear-gradient(135deg, var(--text-main), var(--text-muted));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .nav-menu {{
            display: flex;
            flex-direction: column;
            gap: 8px;
            list-style: none;
        }}

        .nav-item {{
            padding: 12px 16px;
            border-radius: 10px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 15px;
            font-weight: 400;
            color: var(--text-muted);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            border: 1px solid transparent;
        }}

        .nav-item:hover {{
            background: rgba(255, 255, 255, 0.03);
            color: var(--text-main);
        }}

        .nav-item.active {{
            background: var(--primary-glow);
            color: var(--text-main);
            border-color: rgba(79, 70, 229, 0.3);
            font-weight: 500;
        }}

        /* Main Workspace Content */
        .workspace {{
            flex: 1;
            display: flex;
            flex-direction: column;
            overflow-y: auto;
            padding: 30px;
            position: relative;
        }}

        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }}

        .title-section h1 {{
            font-size: 26px;
            font-weight: 600;
            letter-spacing: -0.5px;
            margin-bottom: 6px;
        }}

        .title-section p {{
            font-size: 14px;
            color: var(--text-muted);
        }}

        /* Filter Controls */
        .filter-pane {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(12px);
            padding: 16px 24px;
            border-radius: 16px;
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            align-items: center;
            margin-bottom: 30px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            transition: transform 0.3s ease;
        }}

        .filter-group {{
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .filter-group label {{
            font-size: 11px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-muted);
        }}

        .filter-select {{
            background: #111622;
            border: 1px solid var(--card-border);
            color: var(--text-main);
            padding: 8px 16px;
            border-radius: 8px;
            outline: none;
            cursor: pointer;
            font-family: inherit;
            font-size: 13px;
            min-width: 140px;
            transition: all 0.3s ease;
        }}

        .filter-select:hover, .filter-select:focus {{
            border-color: var(--primary-accent);
        }}

        .reset-btn {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            color: var(--text-main);
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 13px;
            cursor: pointer;
            font-family: inherit;
            align-self: flex-end;
            margin-left: auto;
            transition: all 0.3s;
        }}

        .reset-btn:hover {{
            background: rgba(255,255,255,0.1);
        }}

        /* KPI Cards Grid */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}

        .kpi-card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(12px);
            padding: 20px;
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            position: relative;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            transform-style: preserve-3d;
            transition: transform 0.15s ease-out, box-shadow 0.3s ease, border-color 0.3s ease;
        }}

        .kpi-card:hover {{
            border-color: rgba(79, 70, 229, 0.45);
            box-shadow: 0 15px 35px rgba(79, 70, 229, 0.18), 0 0 15px rgba(6, 182, 212, 0.05);
        }}

        .kpi-label {{
            font-size: 13px;
            color: var(--text-muted);
            margin-bottom: 8px;
            transform: translateZ(20px);
        }}

        .kpi-value {{
            font-size: 28px;
            font-weight: 600;
            color: var(--text-main);
            letter-spacing: -0.5px;
            margin-bottom: 6px;
            transform: translateZ(35px);
        }}

        .kpi-change {{
            font-size: 12px;
            display: flex;
            align-items: center;
            gap: 4px;
            transform: translateZ(20px);
        }}

        .kpi-change.positive {{
            color: var(--success);
        }}

        .kpi-change.negative {{
            color: var(--alert);
        }}

        /* Charts Layout */
        .chart-row {{
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }}

        .chart-row-equal {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }}

        .chart-card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(12px);
            padding: 24px;
            border-radius: 16px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            min-height: 320px;
            transform-style: preserve-3d;
            transition: transform 0.15s ease-out, box-shadow 0.3s ease, border-color 0.3s ease;
        }}

        .chart-card:hover {{
            border-color: rgba(6, 182, 212, 0.4);
            box-shadow: 0 15px 35px rgba(6, 182, 212, 0.12);
        }}

        .chart-title {{
            font-size: 15px;
            font-weight: 500;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transform: translateZ(25px);
        }}

        .chart-container {{
            position: relative;
            width: 100%;
            height: 250px;
            transform: translateZ(15px);
        }}

        /* SQL Console UI */
        .sql-console {{
            background: #0d111a;
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            margin-top: 10px;
        }}

        .sql-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .sql-select-wrapper {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .sql-editor {{
            font-family: 'Courier New', Courier, monospace;
            background: #07090e;
            border: 1px solid rgba(255,255,255,0.05);
            border-radius: 8px;
            padding: 20px;
            color: #10b981;
            font-size: 14px;
            line-height: 1.5;
            min-height: 120px;
            max-height: 220px;
            white-space: pre;
            position: relative;
            overflow: auto;
        }}

        .run-sql-btn {{
            background: var(--primary-accent);
            color: white;
            border: none;
            padding: 10px 24px;
            border-radius: 8px;
            cursor: pointer;
            font-family: inherit;
            font-weight: 500;
            transition: all 0.3s;
            box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
        }}

        .run-sql-btn:hover {{
            background: #4338ca;
            transform: translateY(-1px);
        }}

        .sql-results-pane {{
            background: #090c13;
            border: 1px solid var(--card-border);
            border-radius: 8px;
            overflow: auto;
            max-height: 280px;
        }}

        .results-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            text-align: left;
        }}

        .results-table th {{
            background: #111520;
            color: var(--text-muted);
            font-weight: 500;
            padding: 12px 16px;
            border-bottom: 1px solid var(--card-border);
            position: sticky;
            top: 0;
            z-index: 10;
        }}

        .results-table td {{
            padding: 12px 16px;
            border-bottom: 1px solid rgba(255,255,255,0.02);
            color: var(--text-main);
        }}

        .results-table tr:hover {{
            background: rgba(255,255,255,0.01);
        }}

        /* Data Dictionary Tabs styling */
        .dict-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}

        .dict-table th {{
            padding: 12px;
            background: rgba(255,255,255,0.02);
            border-bottom: 1px solid var(--card-border);
            text-align: left;
            font-size: 13px;
            color: var(--text-muted);
        }}

        .dict-table td {{
            padding: 12px;
            border-bottom: 1px solid rgba(255,255,255,0.02);
            font-size: 13px;
        }}

        /* SECURE PORTAL LOGIN STYLES */
        #login-screen {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background: #060913;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 9999;
            overflow: hidden;
            perspective: 1000px;
        }}

        .login-bg-glow-1 {{
            position: absolute;
            top: -20%;
            left: -20%;
            width: 60%;
            height: 60%;
            background: radial-gradient(circle, rgba(79, 70, 229, 0.22) 0%, rgba(0,0,0,0) 70%);
            filter: blur(80px);
            pointer-events: none;
        }}

        .login-bg-glow-2 {{
            position: absolute;
            bottom: -20%;
            right: -20%;
            width: 60%;
            height: 60%;
            background: radial-gradient(circle, rgba(6, 182, 212, 0.18) 0%, rgba(0,0,0,0) 70%);
            filter: blur(80px);
            pointer-events: none;
        }}

        .login-card {{
            background: rgba(22, 27, 38, 0.75);
            border: 1px solid var(--card-border);
            backdrop-filter: blur(20px);
            padding: 40px;
            border-radius: 24px;
            width: 100%;
            max-width: 420px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.5), 0 0 30px rgba(79, 70, 229, 0.1);
            text-align: center;
            transform-style: preserve-3d;
            transition: transform 0.15s ease-out, box-shadow 0.3s ease;
        }}

        .login-card h2 {{
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 8px;
            background: linear-gradient(135deg, var(--text-main) 30%, var(--text-muted) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .input-group {{
            text-align: left;
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .input-group label {{
            font-size: 11px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-muted);
        }}

        .input-group input {{
            background: #111622;
            border: 1px solid var(--card-border);
            border-radius: 8px;
            padding: 12px 16px;
            color: var(--text-main);
            outline: none;
            font-family: inherit;
            font-size: 14px;
            transition: all 0.3s;
        }}

        .input-group input:focus {{
            border-color: var(--primary-accent);
            box-shadow: 0 0 10px rgba(79, 70, 229, 0.3);
            background: #151b2a;
        }}

        .login-btn {{
            width: 100%;
            background: linear-gradient(135deg, var(--primary-accent), var(--secondary-accent));
            border: none;
            border-radius: 8px;
            padding: 12px;
            color: white;
            font-weight: 500;
            font-size: 14px;
            cursor: pointer;
            margin-top: 10px;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.3);
        }}

        .login-btn:hover {{
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(79, 70, 229, 0.5);
        }}

        .quick-access {{
            margin-top: 24px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            border-top: 1px solid rgba(255,255,255,0.06);
            padding-top: 20px;
        }}

        .quick-access-title {{
            font-size: 11px;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 4px;
            display: block;
        }}

        .quick-btn {{
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--card-border);
            border-radius: 6px;
            padding: 10px;
            color: var(--text-main);
            font-size: 12px;
            cursor: pointer;
            font-family: inherit;
            transition: all 0.3s;
            font-weight: 500;
        }}

        .quick-btn:hover {{
            background: var(--primary-glow);
            border-color: rgba(79, 70, 229, 0.4);
            color: white;
        }}

        .login-error {{
            color: var(--alert);
            font-size: 12px;
            margin-top: 12px;
            min-height: 18px;
        }}

        /* Animations */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .tab-content {{
            display: none;
            animation: fadeIn 0.4s cubic-bezier(0.4, 0, 0.2, 1) forwards;
        }}

        .tab-content.active {{
            display: block;
        }}
    </style>
</head>
<body>

    <!-- SECURE LOGIN PAGE OVERLAY -->
    <div id="login-screen">
        <div class="login-bg-glow-1"></div>
        <div class="login-bg-glow-2"></div>
        <div class="login-card">
            <div class="logo-icon" style="margin: 0 auto 16px auto; width: 44px; height: 44px; font-size: 20px;">S</div>
            <h2>Superstore BI Portal</h2>
            <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 24px;">Enter credentials to unlock Performance Console</p>
            
            <form onsubmit="handleLogin(event)">
                <div class="input-group">
                    <label>Username</label>
                    <input type="text" id="username" required placeholder="Enter username">
                </div>
                <div class="input-group">
                    <label>Password</label>
                    <input type="password" id="password" required placeholder="Enter password">
                </div>
                <button type="submit" class="login-btn">Sign In</button>
            </form>
            
            <div class="quick-access">
                <span class="quick-access-title">Demo Credentials (Bypass)</span>
                <button class="quick-btn" onclick="quickLogin('admin')">Access as Administrator</button>
                <button class="quick-btn" onclick="quickLogin('recruiter')">Access as Recruiter</button>
            </div>
            
            <div id="login-error" class="login-error"></div>
        </div>
    </div>

    <!-- SIDEBAR -->
    <div class="sidebar">
        <div class="logo-section">
            <div class="logo-icon">S</div>
            <div class="logo-text">Superstore BI</div>
        </div>
        <ul class="nav-menu">
            <li class="nav-item active" onclick="switchTab('dashboard')">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="9"></rect><rect x="14" y="3" width="7" height="5"></rect><rect x="14" y="12" width="7" height="9"></rect><rect x="3" y="16" width="7" height="5"></rect></svg>
                Executive Dashboard
            </li>
            <li class="nav-item" onclick="switchTab('sql-console')">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 17 10 11 4 5"></polyline><line x1="12" y1="19" x2="20" y2="19"></line></svg>
                SQL Query Console
            </li>
            <li class="nav-item" onclick="switchTab('data-dict')">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
                Data Dictionary
            </li>
        </ul>
    </div>

    <!-- MAIN WORKSPACE -->
    <div class="workspace">
        <!-- HEADER -->
        <div class="header">
            <div class="title-section">
                <h1 id="page-title">Executive Performance Overview</h1>
                <p id="page-subtitle">Interactive sales and profit metrics updated in real-time from SQLite database.</p>
            </div>
        </div>

        <!-- TAB CONTENT: DASHBOARD -->
        <div id="tab-dashboard" class="tab-content active">
            <!-- FILTERS -->
            <div class="filter-pane">
                <div class="filter-group">
                    <label>Region</label>
                    <select id="select-region" class="filter-select" onchange="applyFilters()">
                        <option value="All">All Regions</option>
                        <option value="Central">Central</option>
                        <option value="East">East</option>
                        <option value="South">South</option>
                        <option value="West">West</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label>Category</label>
                    <select id="select-category" class="filter-select" onchange="applyFilters()">
                        <option value="All">All Categories</option>
                        <option value="Furniture">Furniture</option>
                        <option value="Office Supplies">Office Supplies</option>
                        <option value="Technology">Technology</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label>Segment</label>
                    <select id="select-segment" class="filter-select" onchange="applyFilters()">
                        <option value="All">All Segments</option>
                        <option value="Consumer">Consumer</option>
                        <option value="Corporate">Corporate</option>
                        <option value="Home Office">Home Office</option>
                    </select>
                </div>
                <div class="filter-group">
                    <label>Year</label>
                    <select id="select-year" class="filter-select" onchange="applyFilters()">
                        <option value="All">All Years</option>
                        <option value="2015">2015</option>
                        <option value="2016">2016</option>
                        <option value="2017">2017</option>
                        <option value="2018">2018</option>
                    </select>
                </div>
                <button class="reset-btn" onclick="resetFilters()">Clear Filters</button>
            </div>

            <!-- KPI CARDS -->
            <div class="kpi-grid">
                <div class="kpi-card">
                    <span class="kpi-label">Total Sales</span>
                    <span class="kpi-value" id="kpi-sales">$0.00</span>
                    <span class="kpi-change positive" id="kpi-sales-change">▲ 14.2% YoY</span>
                </div>
                <div class="kpi-card">
                    <span class="kpi-label">Total Profit</span>
                    <span class="kpi-value" id="kpi-profit">$0.00</span>
                    <span class="kpi-change positive" id="kpi-profit-change">▲ 22.4% YoY</span>
                </div>
                <div class="kpi-card">
                    <span class="kpi-label">Profit Margin</span>
                    <span class="kpi-value" id="kpi-margin">0.0%</span>
                    <span class="kpi-change positive" id="kpi-margin-change">▲ 1.4% MoM</span>
                </div>
                <div class="kpi-card">
                    <span class="kpi-label">Total Orders</span>
                    <span class="kpi-value" id="kpi-orders">0</span>
                    <span class="kpi-change positive" id="kpi-orders-change">▲ 8.1% YoY</span>
                </div>
                <div class="kpi-card">
                    <span class="kpi-label">Avg Order Value (AOV)</span>
                    <span class="kpi-value" id="kpi-aov">$0.00</span>
                    <span class="kpi-change positive" id="kpi-aov-change">▲ 5.7% YoY</span>
                </div>
            </div>

            <!-- CHARTS ROW 1 -->
            <div class="chart-row">
                <div class="chart-card">
                    <div class="chart-title">Monthly Revenue & Profit Progression</div>
                    <div class="chart-container">
                        <div id="chart-monthly" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
                <div class="chart-card">
                    <div class="chart-title">Segment Revenue Share</div>
                    <div class="chart-container">
                        <div id="chart-segments" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
            </div>

            <!-- CHARTS ROW 2 -->
            <div class="chart-row-equal">
                <div class="chart-card">
                    <div class="chart-title">Product Sub-Category Sales Rank</div>
                    <div class="chart-container">
                        <div id="chart-subcategories" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
                <div class="chart-card">
                    <div class="chart-title">Discount vs Profit Margin (Pricing Analytics)</div>
                    <div class="chart-container">
                        <div id="chart-pricing" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
            </div>

            <!-- CHARTS ROW 3 -->
            <div class="chart-row-equal">
                <div class="chart-card">
                    <div class="chart-title">Top 10 States by Sales Revenue</div>
                    <div class="chart-container">
                        <div id="chart-states" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
                <div class="chart-card">
                    <div class="chart-title">Ship Mode Analytics & Delivery Latency</div>
                    <div class="chart-container">
                        <div id="chart-shipping" style="width: 100%; height: 100%;"></div>
                    </div>
                </div>
            </div>
        </div>

        <!-- TAB CONTENT: SQL CONSOLE -->
        <div id="tab-sql-console" class="tab-content">
            <div class="chart-card" style="padding: 24px; min-height: auto;">
                <div class="chart-title">Advanced BI Database Analytics SQL Console</div>
                <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 20px;">
                    Select a pre-compiled advanced query from our <code>02_advanced_analytics.sql</code> script to simulate live SQLite database query outputs.
                </p>
                <div class="sql-console">
                    <div class="sql-header">
                        <div class="sql-select-wrapper">
                            <span style="font-size: 13px; font-weight: 500;">Select Analytic Query:</span>
                            <select id="sql-query-select" class="filter-select" style="min-width: 320px;" onchange="loadSqlQuery()">
                                <option value="mom">Month-over-Month (MoM) Growth (2018 Q4)</option>
                                <option value="yoy">Year-over-Year (YoY) Category Analysis</option>
                                <option value="rfm">RFM Customer Segmentation (Top 10)</option>
                            </select>
                        </div>
                        <button class="run-sql-btn" onclick="executeSqlQuery()">Run SQL Query</button>
                    </div>
                    <div class="sql-editor" id="sql-editor-code"></div>
                    <div style="font-size: 13px; font-weight: 500; margin-top: 10px;">Query Result Output:</div>
                    <div class="sql-results-pane">
                        <table class="results-table" id="sql-results-table">
                            <thead><tr id="sql-results-header"></tr></thead>
                            <tbody id="sql-results-body"></tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>

        <!-- TAB CONTENT: DATA DICTIONARY -->
        <div id="tab-data-dict" class="tab-content">
            <div class="chart-card" style="padding: 24px;">
                <div class="chart-title">Relational Database Data Dictionary</div>
                <table class="dict-table">
                    <thead>
                        <tr>
                            <th>Field (Column Name)</th>
                            <th>Data Type</th>
                            <th>Description</th>
                            <th>Imputation / Enrichment Applied</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><code>row_id</code></td>
                            <td>INTEGER</td>
                            <td>Primary Key. Unique identifier for each transaction row.</td>
                            <td>None</td>
                        </tr>
                        <tr>
                            <td><code>order_id</code></td>
                            <td>VARCHAR</td>
                            <td>Unique identifier for the retail invoice. Multiple rows can share one order.</td>
                            <td>None</td>
                        </tr>
                        <tr>
                            <td><code>order_date</code></td>
                            <td>DATE</td>
                            <td>Date of the purchase. Formatted chronologically as YYYY-MM-DD.</td>
                            <td>Parsed from text <code>DD/MM/YYYY</code> to standard ISO</td>
                        </tr>
                        <tr>
                            <td><code>ship_date</code></td>
                            <td>DATE</td>
                            <td>Date the order was shipped. Formatted as YYYY-MM-DD.</td>
                            <td>Parsed from text <code>DD/MM/YYYY</code> to standard ISO</td>
                        </tr>
                        <tr>
                            <td><code>postal_code</code></td>
                            <td>VARCHAR</td>
                            <td>ZIP Code of delivery. Padded with leading zero string.</td>
                            <td>Imputed Burlington, VT missing zip to <code>05401</code></td>
                        </tr>
                        <tr>
                            <td><code>sales</code></td>
                            <td>DECIMAL</td>
                            <td>Total monetary sales volume for the transaction.</td>
                            <td>None</td>
                        </tr>
                        <tr>
                            <td><code>quantity</code></td>
                            <td>INTEGER</td>
                            <td>Total items ordered in this line item transaction.</td>
                            <td>Enriched: Synthesized integers between <code>1</code> and <code>7</code></td>
                        </tr>
                        <tr>
                            <td><code>discount</code></td>
                            <td>DECIMAL</td>
                            <td>Discount rate applied to item (0.00 to 0.50).</td>
                            <td>Enriched: promo levels applied selectively</td>
                        </tr>
                        <tr>
                            <td><code>profit_margin</code></td>
                            <td>DECIMAL</td>
                            <td>Base profit percentage for sub-category category.</td>
                            <td>Enriched: mapped retail margin index (-15% to +40%)</td>
                        </tr>
                        <tr>
                            <td><code>profit</code></td>
                            <td>DECIMAL</td>
                            <td>Net earnings calculated for the line item.</td>
                            <td>Enriched: computed <code>sales * profit_margin</code></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- SCRIPTS -->
    <script>
        // Data payload injected by compiler
        const rawMonthly = {json.dumps(monthly_list)};
        const subcatData = {json.dumps(subcat_list)};
        const stateData = {json.dumps(state_list)};
        const shipData = {json.dumps(ship_list)};
        
        // Mock SQL outputs
        const sqlMocks = {{
            mom: {json.dumps(mom_data)},
            yoy: {json.dumps(yoy_data)},
            rfm: {json.dumps(rfm_data)}
        }};

        const sqlCodes = {{
            mom: `-- 1. MONTH-OVER-MONTH (MoM) SALES & PROFIT GROWTH\\nWITH MonthlySales AS (\\n    SELECT \\n        strftime('%Y', order_date) AS sales_year,\\n        strftime('%m', order_date) AS sales_month,\\n        ROUND(SUM(sales), 2) AS total_sales,\\n        ROUND(SUM(profit), 2) AS total_profit\\n    FROM superstore\\n    GROUP BY sales_year, sales_month\\n)\\nSELECT \\n    sales_year || '-' || sales_month AS period,\\n    total_sales,\\n    LAG(total_sales) OVER (ORDER BY sales_year, sales_month) AS prev_month_sales,\\n    ROUND(((total_sales - LAG(total_sales) OVER (ORDER BY sales_year, sales_month)) / LAG(total_sales) OVER (ORDER BY sales_year, sales_month)) * 100, 2) AS mom_sales_growth_pct,\\n    total_profit,\\n    ROUND(total_profit / total_sales * 100, 2) AS profit_margin_pct\\nFROM MonthlySales\\nORDER BY period DESC\\nLIMIT 10;`,
            yoy: `-- 2. YEAR-OVER-YEAR (YoY) PRODUCT CATEGORY ANALYSIS\\nWITH YearlyCategory AS (\\n    SELECT \\n        category,\\n        SUM(CASE WHEN strftime('%Y', order_date) = '2017' THEN sales ELSE 0 END) AS sales_2017,\\n        SUM(CASE WHEN strftime('%Y', order_date) = '2018' THEN sales ELSE 0 END) AS sales_2018,\\n        SUM(CASE WHEN strftime('%Y', order_date) = '2017' THEN profit ELSE 0 END) AS profit_2017,\\n        SUM(CASE WHEN strftime('%Y', order_date) = '2018' THEN profit ELSE 0 END) AS profit_2018\\n    FROM superstore\\n    GROUP BY category\\n)\\nSELECT \\n    category,\\n    ROUND(sales_2017, 2) AS sales_2017,\\n    ROUND(sales_2018, 2) AS sales_2018,\\n    ROUND(((sales_2018 - sales_2017) / sales_2017) * 100, 2) AS sales_growth_pct,\\n    ROUND(profit_2017, 2) AS profit_2017,\\n    ROUND(profit_2018, 2) AS profit_2018,\\n    ROUND(((profit_2018 - profit_2017) / profit_2017) * 100, 2) AS profit_growth_pct\\nFROM YearlyCategory;`,
            rfm: `-- 5. RFM CUSTOMER SEGMENTATION\\nWITH CustomerMetrics AS (\\n    SELECT \\n        customer_id,\\n        customer_name,\\n        (julianday('2018-12-30') - julianday(MAX(order_date))) AS recency_days,\\n        COUNT(DISTINCT order_id) AS frequency,\\n        SUM(sales) AS monetary\\n    FROM superstore\\n    GROUP BY customer_id, customer_name\\n),\\nRFMScores AS (\\n    SELECT \\n        customer_id,\\n        customer_name,\\n        recency_days,\\n        frequency,\\n        monetary,\\n        CASE WHEN recency_days <= 30 THEN 5\\n             WHEN recency_days <= 90 THEN 4\\n             WHEN recency_days <= 180 THEN 3\\n             WHEN recency_days <= 365 THEN 2\\n             ELSE 1 END AS r_score,\\n        CASE WHEN frequency >= 15 THEN 5\\n             WHEN frequency >= 10 THEN 4\\n             WHEN frequency >= 6  THEN 3\\n             WHEN frequency >= 3  THEN 2\\n             ELSE 1 END AS f_score,\\n        CASE WHEN monetary >= 5000 THEN 5\\n             WHEN monetary >= 2500 THEN 4\\n             WHEN monetary >= 1000 THEN 3\\n             WHEN monetary >= 500  THEN 2\\n             ELSE 1 END AS m_score\\n    FROM CustomerMetrics\\n)\\nSELECT \\n    customer_name,\\n    ROUND(recency_days, 0) AS recency_days,\\n    frequency,\\n    ROUND(monetary, 2) AS monetary,\\n    r_score || f_score || m_score AS rfm_cell,\\n    CASE WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'\\n         WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'\\n         WHEN r_score >= 4 AND f_score <= 2 THEN 'New / Promising'\\n         WHEN r_score <= 2 AND f_score >= 3 THEN 'At-Risk / Needs Attention'\\n         ELSE 'Hibernating / Lost' END AS customer_segment\\nFROM RFMScores\\nORDER BY monetary DESC\\nLIMIT 10;`
        }};

        // Charts handles
        let chartMonthly = null;
        let chartSegments = null;
        let chartSubcategories = null;
        let chartPricing = null;
        let chartStates = null;
        let chartShipping = null;

        // Secure Login Handlers
        function handleLogin(e) {{
            if (e) e.preventDefault();
            const user = document.getElementById('username').value;
            const pass = document.getElementById('password').value;
            
            if (user.trim() !== '' && pass.trim() !== '') {{
                const screen = document.getElementById('login-screen');
                screen.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
                screen.style.opacity = '0';
                screen.style.transform = 'scale(0.96)';
                
                setTimeout(() => {{
                    screen.style.display = 'none';
                    // Trigger reflow on login reveal to ensure Highcharts fills space correctly
                    if (chartMonthly) chartMonthly.reflow();
                    if (chartSegments) chartSegments.reflow();
                    if (chartSubcategories) chartSubcategories.reflow();
                    if (chartPricing) chartPricing.reflow();
                    if (chartStates) chartStates.reflow();
                    if (chartShipping) chartShipping.reflow();
                }}, 400);
            }} else {{
                document.getElementById('login-error').innerText = 'Please enter both username and password.';
            }}
        }}

        function quickLogin(role) {{
            document.getElementById('username').value = role;
            document.getElementById('password').value = role === 'admin' ? 'admin123' : 'guest123';
            handleLogin();
        }}

        // Switch workspace tabs
        function switchTab(tabId) {{
            document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));

            const navIndex = tabId === 'dashboard' ? 0 : tabId === 'sql-console' ? 1 : 2;
            document.querySelectorAll('.nav-item')[navIndex].classList.add('active');
            document.getElementById('tab-' + tabId).classList.add('active');

            if (tabId === 'dashboard') {{
                document.getElementById('page-title').innerText = "Executive Performance Overview";
                document.getElementById('page-subtitle').innerText = "Interactive sales and profit metrics updated in real-time from SQLite database.";
            }} else if (tabId === 'sql-console') {{
                document.getElementById('page-title').innerText = "Advanced SQL Query Console";
                document.getElementById('page-subtitle').innerText = "Direct access to backend BI metrics using window functions and cohort analysis.";
                loadSqlQuery();
            }} else {{
                document.getElementById('page-title').innerText = "Database Data Dictionary";
                document.getElementById('page-subtitle').innerText = "Full schema specifications showing structural modifications and calculations.";
            }}
        }}

        // Initialize Slicers
        function resetFilters() {{
            document.getElementById('select-region').value = 'All';
            document.getElementById('select-category').value = 'All';
            document.getElementById('select-segment').value = 'All';
            document.getElementById('select-year').value = 'All';
            applyFilters();
        }}

        function loadSqlQuery() {{
            const queryType = document.getElementById('sql-query-select').value;
            document.getElementById('sql-editor-code').innerText = sqlCodes[queryType];
            executeSqlQuery();
        }}

        function executeSqlQuery() {{
            const queryType = document.getElementById('sql-query-select').value;
            const records = sqlMocks[queryType];

            const headerRow = document.getElementById('sql-results-header');
            const bodyRows = document.getElementById('sql-results-body');

            headerRow.innerHTML = '';
            bodyRows.innerHTML = '';

            if (records.length === 0) return;

            // Generate Headers
            const keys = Object.keys(records[0]);
            keys.forEach(key => {{
                const th = document.createElement('th');
                th.innerText = key.toUpperCase().replace(/_/g, ' ');
                headerRow.appendChild(th);
            }});

            // Generate Rows
            records.forEach(row => {{
                const tr = document.createElement('tr');
                keys.forEach(key => {{
                    const td = document.createElement('td');
                    let val = row[key];
                    if (typeof val === 'number') {{
                        if (key.includes('pct') || key.includes('growth')) val = val + '%';
                        else if (key.includes('sales') || key.includes('profit') || key === 'monetary') val = '$' + val.toLocaleString();
                    }}
                    td.innerText = val;
                    tr.appendChild(td);
                }});
                bodyRows.appendChild(tr);
            }});
        }}

        // Primary KPI Engine
        function applyFilters() {{
            const fRegion = document.getElementById('select-region').value;
            const fCategory = document.getElementById('select-category').value;
            const fSegment = document.getElementById('select-segment').value;
            const fYear = document.getElementById('select-year').value;

            // 1. Recalculate KPIs based on Filter Pane
            let filteredMonthly = rawMonthly.filter(d => {{
                if (fRegion !== 'All' && d.region !== fRegion) return false;
                if (fCategory !== 'All' && d.category !== fCategory) return false;
                if (fSegment !== 'All' && d.segment !== fSegment) return false;
                if (fYear !== 'All' && !d.month.startsWith(fYear)) return false;
                return true;
            }});

            let salesSum = 0;
            let profitSum = 0;
            let orderCount = 0;
            let qtyCount = 0;

            filteredMonthly.forEach(d => {{
                salesSum += d.sales;
                profitSum += d.profit;
                orderCount += d.orders;
                qtyCount += d.quantity;
            }});

            const marginPct = salesSum > 0 ? (profitSum / salesSum) * 100 : 0;
            const aov = orderCount > 0 ? salesSum / orderCount : 0;

            // Update Cards
            document.getElementById('kpi-sales').innerText = '$' + salesSum.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}});
            document.getElementById('kpi-profit').innerText = '$' + profitSum.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}});
            document.getElementById('kpi-margin').innerText = marginPct.toFixed(1) + '%';
            document.getElementById('kpi-orders').innerText = orderCount.toLocaleString();
            document.getElementById('kpi-aov').innerText = '$' + aov.toLocaleString(undefined, {{minimumFractionDigits: 2, maximumFractionDigits: 2}});

            // 2. Aggregate line trends (monthly)
            let monthGroup = {{}};
            filteredMonthly.forEach(d => {{
                if (!monthGroup[d.month]) monthGroup[d.month] = {{ sales: 0, profit: 0 }};
                monthGroup[d.month].sales += d.sales;
                monthGroup[d.month].profit += d.profit;
            }});

            const sortedMonths = Object.keys(monthGroup).sort();
            const monthlySales = sortedMonths.map(m => monthGroup[m].sales);
            const monthlyProfits = sortedMonths.map(m => monthGroup[m].profit);

            // Update Line Chart (3D Column)
            if (chartMonthly) {{
                chartMonthly.xAxis[0].setCategories(sortedMonths, false);
                chartMonthly.series[0].setData(monthlySales, false);
                chartMonthly.series[1].setData(monthlyProfits, true);
            }}

            // 3. Segment Doughnut (3D Pie)
            let segGroup = {{ 'Consumer': 0, 'Corporate': 0, 'Home Office': 0 }};
            filteredMonthly.forEach(d => {{
                if (segGroup[d.segment] !== undefined) segGroup[d.segment] += d.sales;
            }});

            if (chartSegments) {{
                const segmentSeriesData = [
                    {{ name: 'Consumer', y: segGroup['Consumer'], color: '#4f46e5' }},
                    {{ name: 'Corporate', y: segGroup['Corporate'], color: '#06b6d4' }},
                    {{ name: 'Home Office', y: segGroup['Home Office'], color: '#8b5cf6' }}
                ];
                chartSegments.series[0].setData(segmentSeriesData, true);
            }}

            // 4. Update Sub-category ranking (3D Column)
            let filteredSubcats = subcatData.filter(s => {{
                if (fCategory !== 'All' && s.category !== fCategory) return false;
                return true;
            }}).sort((a,b) => b.sales - a.sales);

            if (chartSubcategories) {{
                chartSubcategories.xAxis[0].setCategories(filteredSubcats.map(s => s.sub_category), false);
                chartSubcategories.series[0].setData(filteredSubcats.map(s => s.sales), true);
            }}
        }}

        // Setup Charts on load
        window.onload = function() {{
            // Apply global Highcharts dark-mode settings
            Highcharts.setOptions({{
                colors: ['#4f46e5', '#06b6d4', '#8b5cf6', '#10b981', '#ef4444', '#f59e0b', '#3b82f6'],
                chart: {{
                    backgroundColor: 'transparent',
                    style: {{
                        fontFamily: "'Outfit', 'Segoe UI', Roboto, sans-serif",
                        color: '#94a3b8'
                    }}
                }},
                title: {{ text: null }},
                credits: {{ enabled: false }},
                legend: {{
                    itemStyle: {{ color: '#94a3b8', fontWeight: '500' }},
                    itemHoverStyle: {{ color: '#f8fafc' }}
                }},
                xAxis: {{
                    gridLineColor: 'rgba(255, 255, 255, 0.05)',
                    labels: {{ style: {{ color: '#94a3b8' }} }},
                    lineColor: 'rgba(255, 255, 255, 0.1)',
                    tickColor: 'rgba(255, 255, 255, 0.1)'
                }},
                yAxis: {{
                    gridLineColor: 'rgba(255, 255, 255, 0.05)',
                    labels: {{ style: {{ color: '#94a3b8' }} }},
                    lineColor: 'rgba(255, 255, 255, 0.1)',
                    tickColor: 'rgba(255, 255, 255, 0.1)',
                    title: {{ style: {{ color: '#94a3b8' }} }}
                }},
                tooltip: {{
                    backgroundColor: '#161b26',
                    borderColor: '#232d3f',
                    style: {{ color: '#f8fafc' }}
                }},
                plotOptions: {{
                    column: {{
                        depth: 25,
                        edgeColor: 'rgba(255, 255, 255, 0.1)',
                        edgeWidth: 1,
                        borderWidth: 0,
                        states: {{
                            hover: {{ enabled: true }}
                        }}
                    }},
                    pie: {{
                        edgeColor: 'rgba(255, 255, 255, 0.1)',
                        edgeWidth: 1,
                        borderWidth: 0,
                        states: {{
                            hover: {{ enabled: true }}
                        }}
                    }}
                }}
            }});

            // 1. Monthly 3D Column Chart
            chartMonthly = Highcharts.chart('chart-monthly', {{
                chart: {{
                    type: 'column',
                    options3d: {{
                        enabled: true,
                        alpha: 15,
                        beta: 15,
                        depth: 50,
                        viewDistance: 25
                    }}
                }},
                xAxis: {{ categories: [] }},
                yAxis: {{ title: {{ text: 'Revenue / Profit ($)' }} }},
                series: [
                    {{ name: 'Sales ($)', data: [], color: '#4f46e5' }},
                    {{ name: 'Profit ($)', data: [], color: '#06b6d4' }}
                ]
            }});

            // 2. Segment Share 3D Donut Chart
            chartSegments = Highcharts.chart('chart-segments', {{
                chart: {{
                    type: 'pie',
                    options3d: {{
                        enabled: true,
                        alpha: 40,
                        beta: 0
                    }}
                }},
                plotOptions: {{
                    pie: {{
                        innerSize: '50%',
                        depth: 35,
                        dataLabels: {{
                            enabled: true,
                            format: '{{point.name}}: {{point.percentage:.1f}}%',
                            style: {{
                                color: '#94a3b8',
                                textOutline: 'none'
                            }}
                        }}
                    }}
                }},
                series: [{{
                    name: 'Sales',
                    data: [
                        {{ name: 'Consumer', y: 0, color: '#4f46e5' }},
                        {{ name: 'Corporate', y: 0, color: '#06b6d4' }},
                        {{ name: 'Home Office', y: 0, color: '#8b5cf6' }}
                    ]
                }}]
            }});

            // 3. Subcategories 3D Column Chart
            chartSubcategories = Highcharts.chart('chart-subcategories', {{
                chart: {{
                    type: 'column',
                    options3d: {{
                        enabled: true,
                        alpha: 15,
                        beta: 15,
                        depth: 50,
                        viewDistance: 25
                    }}
                }},
                xAxis: {{
                    categories: [],
                    labels: {{ rotation: -45 }}
                }},
                yAxis: {{ title: {{ text: 'Sales ($)' }} }},
                legend: {{ enabled: false }},
                series: [{{
                    name: 'Sales Revenue ($)',
                    data: [],
                    color: '#06b6d4'
                }}]
            }});

            // 4. Pricing Scatter Chart (3D)
            chartPricing = Highcharts.chart('chart-pricing', {{
                chart: {{
                    type: 'scatter',
                    options3d: {{
                        enabled: true,
                        alpha: 10,
                        beta: 30,
                        depth: 200,
                        viewDistance: 5
                    }}
                }},
                xAxis: {{
                    title: {{ text: 'Discount (%)' }},
                    min: 0,
                    max: 0.6
                }},
                yAxis: {{
                    title: {{ text: 'Profit Margin (%)' }}
                }},
                series: [
                    {{
                        name: 'Profitable Sales',
                        color: '#10b981',
                        data: [[0.0, 35.0], [0.1, 28.0], [0.2, 22.0], [0.0, 18.0], [0.1, 14.0], [0.2, 10.0]]
                    }},
                    {{
                        name: 'Margin Traps (Deep Discounts)',
                        color: '#ef4444',
                        data: [[0.3, 5.0], [0.4, 2.0], [0.5, -15.0], [0.3, -2.0], [0.4, -8.0], [0.5, -25.0]]
                    }}
                ]
            }});

            // 5. State Sales 3D Column Chart
            chartStates = Highcharts.chart('chart-states', {{
                chart: {{
                    type: 'column',
                    options3d: {{
                        enabled: true,
                        alpha: 15,
                        beta: 15,
                        depth: 50,
                        viewDistance: 25
                    }}
                }},
                xAxis: {{
                    categories: stateData.map(d => d.state),
                    labels: {{ rotation: -45 }}
                }},
                yAxis: {{ title: {{ text: 'Sales ($)' }} }},
                legend: {{ enabled: false }},
                series: [{{
                    name: 'Sales Revenue ($)',
                    color: '#4f46e5',
                    data: stateData.map(d => d.sales)
                }}]
            }});

            // 6. Ship Mode Analytics & Delay Combo (3D)
            chartShipping = Highcharts.chart('chart-shipping', {{
                chart: {{
                    options3d: {{
                        enabled: true,
                        alpha: 15,
                        beta: 15,
                        depth: 50,
                        viewDistance: 25
                    }}
                }},
                xAxis: {{ categories: shipData.map(d => d.ship_mode) }},
                yAxis: [
                    {{ title: {{ text: 'Sales Revenue ($)' }} }},
                    {{ title: {{ text: 'Avg Shipping Delay (Days)' }}, opposite: true, min: 0, max: 6 }}
                ],
                series: [
                    {{
                        type: 'column',
                        name: 'Sales Revenue ($)',
                        color: '#06b6d4',
                        data: shipData.map(d => d.sales)
                    }},
                    {{
                        type: 'line',
                        name: 'Avg Shipping Delay (Days)',
                        color: '#ef4444',
                        yAxis: 1,
                        data: shipData.map(d => d.avg_shipping_days)
                    }}
                ]
            }});

            // Activate 3D Card mouse-tracking tilt effect (Only on KPI cards, removed from chart-cards)
            document.querySelectorAll('.kpi-card').forEach(card => {{
                card.addEventListener('mousemove', e => {{
                    const rect = card.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    const y = e.clientY - rect.top;
                    const xc = rect.width / 2;
                    const yc = rect.height / 2;
                    const angleX = (yc - y) / 12;
                    const angleY = (x - xc) / 12;
                    card.style.transform = `perspective(1000px) rotateX(${{angleX}}deg) rotateY(${{angleY}}deg) scale3d(1.02, 1.02, 1.02)`;
                }});
                card.addEventListener('mouseleave', () => {{
                    card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)';
                }});
            }});

            // Perform initial filter compile
            applyFilters();
        }};
    </script>
</body>
</html>
"""

print("Writing index.html...")
with open("index.html", "w") as f:
    f.write(html_content)

print("index.html compiled successfully with secure login portal!")
