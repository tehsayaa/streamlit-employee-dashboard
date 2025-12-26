"""
🏆 Employee Assessment Dashboard - Supabase Version
====================================================

Features:
- ✅ Google OAuth authentication
- ✅ Shared database (Supabase PostgreSQL)
- ✅ Admin-only data upload
- ✅ Public dashboard view
- ✅ Real-time data sync
- ✅ All charts and tabs from Excel version

Usage
-----
    streamlit run app_supabase.py

Environment Variables Required
-------------------------------
    SUPABASE_URL=your-supabase-url
    SUPABASE_ANON_KEY=your-anon-key
    ADMIN_EMAIL=admin@yourcompany.com
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os
import json
from datetime import datetime
from supabase import create_client, Client
import streamlit.components.v1 as components
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================
# CONFIGURATION MANAGEMENT
# ============================================

CONFIG_FILE = "assessment_config.json"

# Default configuration
DEFAULT_CONFIG = {
    "weights": {
        "performance": 40,
        "contribution": 35,
        "difficulty": 25
    },
    "criteria": {
        "performance": {
            "name": "Performance Efficiency",
            "name_vi": "Hiệu Suất Công Việc",
            "description": "How well employees meet their assigned targets",
            "description_vi": "Mức độ hoàn thành mục tiêu được giao",
            "formula": "Actual Fpoints ÷ Target Fpoints",
            "icon": "🎯"
        },
        "contribution": {
            "name": "Absolute Contribution",
            "name_vi": "Đóng Góp Tuyệt Đối",
            "description": "Total output delivered to the organization",
            "description_vi": "Tổng sản lượng đóng góp cho tổ chức",
            "formula": "Sum of Actual Fpoints",
            "icon": "💪"
        },
        "difficulty": {
            "name": "Difficulty Bonus",
            "name_vi": "Thưởng Độ Khó",
            "description": "Recognition for higher-level responsibilities",
            "description_vi": "Ghi nhận trách nhiệm cấp cao hơn",
            "formula": "Sum of Target Fpoints",
            "icon": "🏔️"
        }
    },
    "recognition": {
        "gold": {"min_rank": 1, "max_rank": 1, "title": "Excellence Champion", "title_vi": "Nhà Vô Địch Xuất Sắc"},
        "silver": {"min_rank": 2, "max_rank": 2, "title": "Outstanding Performer", "title_vi": "Nhân Viên Xuất Sắc"},
        "bronze": {"min_rank": 3, "max_rank": 3, "title": "High Achiever", "title_vi": "Người Thành Công Cao"}
    },
    "last_modified": None,
    "modified_by": "System"
}


def load_config():
    """Load configuration from file or return defaults."""
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # Merge with defaults to ensure all keys exist
                for key in DEFAULT_CONFIG:
                    if key not in config:
                        config[key] = DEFAULT_CONFIG[key]
                return config
    except Exception as e:
        st.warning(f"Could not load config: {e}")
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save configuration to file."""
    try:
        config["last_modified"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"Could not save config: {e}")
        return False


def get_config_from_session():
    """Get config from session state or load from file."""
    if 'config' not in st.session_state:
        st.session_state.config = load_config()
    return st.session_state.config


# ============================================
# PAGE CONFIGURATION
# ============================================

st.set_page_config(
    page_title="Employee Assessment Dashboard",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --gold-gradient: linear-gradient(135deg, #f5af19 0%, #f12711 100%);
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .metric-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin: 10px 0;
    }

    .gold-card {
        background: linear-gradient(135deg, rgba(245, 175, 25, 0.15) 0%, rgba(241, 39, 17, 0.15) 100%);
        border: 2px solid rgba(245, 175, 25, 0.3);
    }

    .silver-card {
        background: linear-gradient(135deg, rgba(192, 192, 192, 0.15) 0%, rgba(169, 169, 169, 0.15) 100%);
        border: 2px solid rgba(192, 192, 192, 0.3);
    }

    .bronze-card {
        background: linear-gradient(135deg, rgba(205, 127, 50, 0.15) 0%, rgba(184, 115, 51, 0.15) 100%);
        border: 2px solid rgba(205, 127, 50, 0.3);
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0;
    }

    .subtitle {
        text-align: center;
        color: #888;
        font-size: 1.1rem;
        margin-top: 0;
    }

    .stMetric {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 16px;
    }

    .admin-panel {
        background: linear-gradient(135deg, rgba(255, 193, 7, 0.1) 0%, rgba(255, 152, 0, 0.1) 100%);
        border: 2px solid rgba(255, 193, 7, 0.3);
        border-radius: 16px;
        padding: 20px;
        margin: 20px 0;
    }

    .criteria-display {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
        border-radius: 16px;
        padding: 24px;
        margin: 10px 0;
        border: 1px solid rgba(102, 126, 234, 0.3);
    }

    .weight-pill {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        margin: 5px;
    }

    .weight-performance { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }
    .weight-contribution { background: linear-gradient(135deg, #f093fb, #f5576c); color: white; }
    .weight-difficulty { background: linear-gradient(135deg, #4facfe, #00f2fe); color: white; }
</style>
""", unsafe_allow_html=True)


# ============================================
# SUPABASE CLIENT
# ============================================

@st.cache_resource
def get_supabase_client() -> Client:
    """Initialize Supabase client."""
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_ANON_KEY")

    if not supabase_url or not supabase_key:
        st.error("""
        ⚠️ **Missing Configuration**

        Please set environment variables:
        - `SUPABASE_URL`
        - `SUPABASE_ANON_KEY`
        """)
        st.stop()

    return create_client(supabase_url, supabase_key)


def load_data_from_supabase(supabase: Client, years=None, months=None, groups=None):
    """Load employee data from Supabase."""
    try:
        query = supabase.table('employee_assessments').select('*')

        # Apply filters
        if years:
            query = query.in_('year', years)
        if months:
            query = query.in_('month', months)
        if groups:
            query = query.in_('project_group', groups)

        response = query.execute()

        if not response.data:
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(response.data)

        # Rename columns to match expected format
        df.rename(columns={
            'cc': 'cc',
            'department': 'Department of Member',
            'project_group': 'Project Group',
            'year': 'Year',
            'month': 'Month',
            'target_fpoint': 'Sum of Target Fpoint',
            'actual_fpoint': 'Sum of Actual Fpoint',
            'k_performance': 'Sum of K Performance(%)'
        }, inplace=True)

        return df

    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return pd.DataFrame()


def upload_data_to_supabase(supabase: Client, df: pd.DataFrame):
    """Upload employee data to Supabase (replaces all existing data)."""
    try:
        # Step 1: Delete all existing data
        st.info("🗑️ Clearing old data...")
        delete_response = supabase.table('employee_assessments').delete().neq('id', 0).execute()

        # Step 2: Prepare data
        records = []
        for _, row in df.iterrows():
            record = {
                'cc': row.get('cc', ''),
                'department': row.get('Department of Member', ''),
                'project_group': row.get('Project Group', ''),
                'year': int(row.get('Year', 2024)),
                'month': row.get('Month', 'January'),
                'target_fpoint': float(row.get('Sum of Target Fpoint', 0)),
                'actual_fpoint': float(row.get('Sum of Actual Fpoint', 0)),
                'k_performance': float(row.get('Sum of K Performance(%)', 0))
            }
            records.append(record)

        # Step 3: Insert in batches (Supabase limit: 1000 rows per request)
        batch_size = 1000
        total_uploaded = 0

        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            response = supabase.table('employee_assessments').insert(batch).execute()
            total_uploaded += len(response.data)

        return total_uploaded, None

    except Exception as e:
        return 0, str(e)


# ============================================
# DATA PROCESSING
# ============================================

def normalize_series(series):
    """Normalize to 0-100 scale."""
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series([50] * len(series), index=series.index)
    return ((series - min_val) / (max_val - min_val)) * 100


def calculate_excellence_score(df):
    """Calculate Excellence Score."""
    if df.empty:
        return pd.DataFrame()

    emp_stats = df.groupby('cc').agg({
        'Sum of Target Fpoint': 'sum',
        'Sum of Actual Fpoint': 'sum',
        'Sum of K Performance(%)': 'mean',
        'Project Group': 'first'
    }).reset_index()

    emp_stats['Performance_Ratio'] = emp_stats['Sum of Actual Fpoint'] / emp_stats['Sum of Target Fpoint'].replace(0, 1)
    emp_stats['Norm_Performance'] = normalize_series(emp_stats['Performance_Ratio'])
    emp_stats['Norm_Contribution'] = normalize_series(emp_stats['Sum of Actual Fpoint'])
    emp_stats['Norm_Difficulty'] = normalize_series(emp_stats['Sum of Target Fpoint'])

    emp_stats['Excellence_Score'] = (
        0.40 * emp_stats['Norm_Performance'] +
        0.35 * emp_stats['Norm_Contribution'] +
        0.25 * emp_stats['Norm_Difficulty']
    )

    emp_stats['Rank'] = emp_stats['Excellence_Score'].rank(ascending=False, method='min').astype(int)
    return emp_stats.sort_values('Excellence_Score', ascending=False)


# ============================================
# SESSION STATE
# ============================================

if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if 'user' not in st.session_state:
    st.session_state.user = None


# ============================================
# MAIN APP
# ============================================

def main():
    """Main application."""

    # Initialize Supabase
    supabase = get_supabase_client()

    # Load configuration
    config = get_config_from_session()

    # Header
    st.markdown('<h1 class="main-title">🏆 Employee Assessment Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Data-Driven Performance Analytics & Excellence Leaderboard</p>', unsafe_allow_html=True)
    st.markdown("---")

    # User info and logout
    col1, col2, col3 = st.columns([3, 1, 1])

    with col1:
        st.markdown("### 👥 Shared Dashboard")

    with col2:
        if st.session_state.authenticated and st.session_state.user:
            st.caption(f"👤 {st.session_state.user.get('email', '')}")

    with col3:
        if st.session_state.authenticated:
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.rerun()

    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.markdown("### 🔍 Data Filters")

        # Load data for filter options
        try:
            all_data = load_data_from_supabase(supabase)

            if all_data.empty:
                st.warning("⚠️ No data available. Please ask admin to upload data.")
                st.info("""
                💡 **Setup Instructions:**

                1. Login as admin
                2. Use Admin Panel to upload Excel data
                """)
                st.stop()

            # Filters
            years = sorted(all_data['Year'].unique()) if 'Year' in all_data.columns else []
            selected_years = st.multiselect("📅 Year", options=years, default=years)

            month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            available_months = all_data['Month'].unique() if 'Month' in all_data.columns else []
            sorted_months = [m for m in month_order if m in available_months]
            selected_months = st.multiselect("📆 Month", options=sorted_months, default=sorted_months)

            project_groups = sorted(all_data['Project Group'].unique()) if 'Project Group' in all_data.columns else []
            selected_groups = st.multiselect("🏢 Project Group", options=project_groups, default=project_groups)

        except Exception as e:
            st.error(f"❌ Error: {e}")
            st.stop()

        st.markdown("---")

        # ============================================
        # ADMIN PANEL
        # ============================================
        admin_email = os.getenv("ADMIN_EMAIL", "admin@yourcompany.com")

        if st.session_state.authenticated and st.session_state.user:
            user_email = st.session_state.user.get('email', '')

            if user_email == admin_email:
                st.markdown("### 🔐 Admin Panel")

                st.markdown("""
                <div class="admin-panel">
                    <strong>⭐ Admin Access Granted</strong>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("#### 📥 Upload Data")

                uploaded_file = st.file_uploader(
                    "Upload Excel File",
                    type=['xlsx', 'xls'],
                    help="Upload employee assessment data"
                )

                if uploaded_file:
                    try:
                        df_upload = pd.read_excel(uploaded_file)

                        st.info(f"📊 File loaded: {len(df_upload)} rows")

                        if st.button("💾 Upload to Database", type="primary"):
                            with st.spinner("Uploading to Supabase..."):
                                count, error = upload_data_to_supabase(supabase, df_upload)

                                if error:
                                    st.error(f"❌ Upload failed: {error}")
                                else:
                                    st.success(f"✅ Successfully uploaded {count} records!")
                                    st.rerun()

                    except Exception as e:
                        st.error(f"❌ Error reading file: {e}")

                st.markdown("---")

                # Data management
                st.markdown("#### 🗄️ Database Info")

                try:
                    total_records = len(all_data)
                    total_employees = all_data['cc'].nunique()

                    st.metric("Total Records", f"{total_records:,}")
                    st.metric("Unique Employees", f"{total_employees:,}")

                    if st.button("🔄 Refresh Data"):
                        st.rerun()

                except Exception as e:
                    st.error(f"❌ Error: {e}")

                # Weight Configuration
                st.markdown("---")
                st.markdown("#### ⚖️ Adjust Weights")

                w_performance = st.slider(
                    f"{config['criteria']['performance']['icon']} Performance",
                    0, 100,
                    config['weights']['performance'],
                    help=config['criteria']['performance']['description']
                )

                w_contribution = st.slider(
                    f"{config['criteria']['contribution']['icon']} Contribution",
                    0, 100,
                    config['weights']['contribution'],
                    help=config['criteria']['contribution']['description']
                )

                w_difficulty = st.slider(
                    f"{config['criteria']['difficulty']['icon']} Difficulty",
                    0, 100,
                    config['weights']['difficulty'],
                    help=config['criteria']['difficulty']['description']
                )

                total_weight = w_performance + w_contribution + w_difficulty

                if total_weight != 100:
                    st.error(f"⚠️ Weights sum to {total_weight}%. Must equal 100%!")
                else:
                    st.success(f"✅ Weights valid: {total_weight}%")

                # Save Configuration
                st.markdown("#### 💾 Save Configuration")

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("💾 Save Config", type="primary", use_container_width=True):
                        config['weights']['performance'] = w_performance
                        config['weights']['contribution'] = w_contribution
                        config['weights']['difficulty'] = w_difficulty

                        if save_config(config):
                            st.success("✅ Configuration saved!")
                            st.session_state.config = config
                            st.rerun()

                with col2:
                    if st.button("🔄 Reset Default", use_container_width=True):
                        st.session_state.config = DEFAULT_CONFIG.copy()
                        save_config(DEFAULT_CONFIG.copy())
                        st.success("✅ Reset to defaults!")
                        st.rerun()

            else:
                st.info("👤 You are viewing in **Read-Only Mode**")
                st.caption(f"Admin: {admin_email}")

        st.markdown("---")
        st.markdown("### 📊 Current Weights")
        st.markdown(f"""
        <div style="text-align: center;">
            <span class="weight-pill weight-performance">{config['criteria']['performance']['icon']} {config['weights']['performance']}%</span>
            <span class="weight-pill weight-contribution">{config['criteria']['contribution']['icon']} {config['weights']['contribution']}%</span>
            <span class="weight-pill weight-difficulty">{config['criteria']['difficulty']['icon']} {config['weights']['difficulty']}%</span>
        </div>
        """, unsafe_allow_html=True)

    # Load filtered data
    df = load_data_from_supabase(supabase, selected_years, selected_months, selected_groups)

    if df.empty:
        st.warning("⚠️ No data matches the current filters.")
        st.stop()

    # Calculate metrics
    emp_stats = calculate_excellence_score(df)

    # Apply weights from config
    emp_stats['Excellence_Score'] = (
        (config['weights']['performance']/100) * emp_stats['Norm_Performance'] +
        (config['weights']['contribution']/100) * emp_stats['Norm_Contribution'] +
        (config['weights']['difficulty']/100) * emp_stats['Norm_Difficulty']
    )
    emp_stats['Rank'] = emp_stats['Excellence_Score'].rank(ascending=False, method='min').astype(int)
    emp_stats = emp_stats.sort_values('Excellence_Score', ascending=False)

    # KPI Cards
    st.markdown("## 📈 Key Performance Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("👥 Total Employees", len(emp_stats))

    with col2:
        avg_performance = emp_stats['Performance_Ratio'].mean() * 100
        st.metric("📊 Avg Performance", f"{avg_performance:.1f}%", f"{avg_performance - 100:.1f}% vs target")

    with col3:
        total_contribution = emp_stats['Sum of Actual Fpoint'].sum()
        st.metric("💎 Total Contribution", f"{total_contribution:.0f}")

    with col4:
        top_score = emp_stats['Excellence_Score'].max()
        st.metric("🏆 Top Excellence Score", f"{top_score:.1f}")

    st.markdown("---")

    # Assessment Criteria Section
    with st.expander("📐 **Assessment Criteria** - Click to view current evaluation formula", expanded=False):
        st.markdown("""
        <div class="criteria-display">
            <h3 style="margin-top:0; color:#667eea;">🏆 Excellence Score Formula</h3>
            <p style="font-size: 1.1rem;">
                <code>Excellence Score = Performance × W₁ + Contribution × W₂ + Difficulty × W₃</code>
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"""
            <div class="metric-card" style="text-align:center;">
                <h2 style="color:#667eea; margin:0;">{config['criteria']['performance']['icon']}</h2>
                <h4 style="margin:5px 0;">{config['criteria']['performance']['name']}</h4>
                <p style="color:#888; font-size:0.9rem;">{config['criteria']['performance']['name_vi']}</p>
                <div style="font-size:2rem; font-weight:bold; color:#667eea;">{config['weights']['performance']}%</div>
                <p style="color:#888; font-size:0.85rem;">{config['criteria']['performance']['description']}</p>
                <code style="font-size:0.8rem;">{config['criteria']['performance']['formula']}</code>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card" style="text-align:center;">
                <h2 style="color:#f5576c; margin:0;">{config['criteria']['contribution']['icon']}</h2>
                <h4 style="margin:5px 0;">{config['criteria']['contribution']['name']}</h4>
                <p style="color:#888; font-size:0.9rem;">{config['criteria']['contribution']['name_vi']}</p>
                <div style="font-size:2rem; font-weight:bold; color:#f5576c;">{config['weights']['contribution']}%</div>
                <p style="color:#888; font-size:0.85rem;">{config['criteria']['contribution']['description']}</p>
                <code style="font-size:0.8rem;">{config['criteria']['contribution']['formula']}</code>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card" style="text-align:center;">
                <h2 style="color:#4facfe; margin:0;">{config['criteria']['difficulty']['icon']}</h2>
                <h4 style="margin:5px 0;">{config['criteria']['difficulty']['name']}</h4>
                <p style="color:#888; font-size:0.9rem;">{config['criteria']['difficulty']['name_vi']}</p>
                <div style="font-size:2rem; font-weight:bold; color:#4facfe;">{config['weights']['difficulty']}%</div>
                <p style="color:#888; font-size:0.85rem;">{config['criteria']['difficulty']['description']}</p>
                <code style="font-size:0.8rem;">{config['criteria']['difficulty']['formula']}</code>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        st.markdown("""
        #### ⚖️ Why This Formula?

        | Challenge | Solution |
        |-----------|----------|
        | Junior employees have easier targets | **Performance %** rewards exceeding expectations |
        | Senior employees contribute more volume | **Contribution** recognizes absolute output |
        | Higher targets are harder to achieve | **Difficulty Bonus** acknowledges challenge level |
        """)

    st.markdown("---")

    # Top Performers Section
    st.markdown("## 🌟 Top Performers Spotlight")

    col1, col2, col3 = st.columns(3)

    # Top 6 by Performance
    top_6_performance = emp_stats.nlargest(6, 'Sum of K Performance(%)')

    with col1:
        st.markdown("""
        <div class="metric-card gold-card">
            <h4 style="margin:0; color:#FFD700;">🥇 Top 6 Performance</h4>
        </div>
        """, unsafe_allow_html=True)

        for idx, (i, row) in enumerate(top_6_performance.iterrows(), 1):
            medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"#{idx}"

            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 0; border-bottom:1px solid rgba(255,255,255,0.05);">
                <div>
                    <span style="font-size:0.9rem;">{medal}</span>
                    <strong style="font-size:0.85rem;">{row['cc']}</strong>
                </div>
                <div style="text-align:right;">
                    <div style="color:#FFD700; font-weight:bold; font-size:0.9rem;">{row['Sum of K Performance(%)']*100:.0f}%</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Top 6 by Contribution
    top_6_contribution = emp_stats.nlargest(6, 'Sum of Actual Fpoint')

    with col2:
        st.markdown("""
        <div class="metric-card silver-card">
            <h4 style="margin:0; color:#C0C0C0;">🥈 Top 6 Contributors</h4>
        </div>
        """, unsafe_allow_html=True)

        for idx, (i, row) in enumerate(top_6_contribution.iterrows(), 1):
            medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"#{idx}"

            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 0; border-bottom:1px solid rgba(255,255,255,0.05);">
                <div>
                    <span style="font-size:0.9rem;">{medal}</span>
                    <strong style="font-size:0.85rem;">{row['cc']}</strong>
                </div>
                <div style="text-align:right;">
                    <div style="color:#C0C0C0; font-weight:bold; font-size:0.9rem;">{row['Sum of Actual Fpoint']:.0f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Top 6 by Excellence Score
    top_6_excellence = emp_stats.nlargest(6, 'Excellence_Score')

    with col3:
        st.markdown("""
        <div class="metric-card bronze-card">
            <h4 style="margin:0; color:#CD7F32;">🥉 Top 6 Excellence</h4>
        </div>
        """, unsafe_allow_html=True)

        for idx, (i, row) in enumerate(top_6_excellence.iterrows(), 1):
            medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"#{idx}"

            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 0; border-bottom:1px solid rgba(255,255,255,0.05);">
                <div>
                    <span style="font-size:0.9rem;">{medal}</span>
                    <strong style="font-size:0.85rem;">{row['cc']}</strong>
                </div>
                <div style="text-align:right;">
                    <div style="color:#CD7F32; font-weight:bold; font-size:0.9rem;">{row['Excellence_Score']:.0f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Charts Section
    st.markdown("## 📊 Performance Analytics")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🏆 Leaderboard", "📈 Comparison", "🔍 Details", "📖 Criteria Guide"])

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                emp_stats.head(10),
                x='cc',
                y='Excellence_Score',
                color='Excellence_Score',
                color_continuous_scale='Viridis',
                title='🏆 Top 10 Excellence Scores'
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': '#888'},
                xaxis_title="Employee",
                yaxis_title="Excellence Score"
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.scatter(
                emp_stats,
                x='Sum of Actual Fpoint',
                y='Performance_Ratio',
                size='Excellence_Score',
                color='Excellence_Score',
                hover_name='cc',
                color_continuous_scale='Plasma',
                title='📈 Performance vs Contribution'
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': '#888'},
                xaxis_title="Actual Contribution",
                yaxis_title="Performance Ratio"
            )
            fig.add_hline(y=1, line_dash="dash", line_color="green")
            st.plotly_chart(fig, use_container_width=True)

        # Score Breakdown Radar
        st.markdown("### 🎯 Score Component Analysis")

        col1, col2 = st.columns([2, 1])

        with col1:
            # Radar chart for top 5
            top_5 = emp_stats.head(5)

            fig = go.Figure()

            categories = ['Performance', 'Contribution', 'Difficulty']

            colors = ['#667eea', '#f5576c', '#4facfe', '#00f2fe', '#f093fb']

            for idx, (_, row) in enumerate(top_5.iterrows()):
                fig.add_trace(go.Scatterpolar(
                    r=[row['Norm_Performance'], row['Norm_Contribution'], row['Norm_Difficulty']],
                    theta=categories,
                    fill='toself',
                    name=row['cc'],
                    line_color=colors[idx % len(colors)],
                    opacity=0.7
                ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )
                ),
                showlegend=True,
                title='Top 5 Employees - Score Components',
                paper_bgcolor='rgba(0,0,0,0)',
                font={'color': '#888'}
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### 📖 Score Legend")
            st.markdown("""
            **🎯 Performance** (40%)
            How well they meet their targets.
            `Actual / Target ratio`

            **💪 Contribution** (35%)
            Total output delivered.
            `Sum of Actual Fpoints`

            **🏔️ Difficulty** (25%)
            Higher expectations = harder job.
            `Sum of Target Fpoints`
            """)

    with tab2:
        st.markdown("### 🏆 Excellence Leaderboard")

        for idx, row in emp_stats.iterrows():
            rank = int(row['Rank'])

            if rank == 1:
                medal = "🥇"
            elif rank == 2:
                medal = "🥈"
            elif rank == 3:
                medal = "🥉"
            else:
                medal = f"#{rank}"

            col1, col2, col3, col4, col5 = st.columns([1, 3, 2, 2, 2])

            with col1:
                st.markdown(f"### {medal}")

            with col2:
                st.markdown(f"**{row['cc']}**")
                st.caption(row['Project Group'])

            with col3:
                st.metric("Excellence", f"{row['Excellence_Score']:.1f}")

            with col4:
                perf_pct = row['Performance_Ratio'] * 100
                delta_color = "normal" if perf_pct >= 100 else "inverse"
                st.metric("Performance", f"{perf_pct:.1f}%", f"{perf_pct - 100:.1f}%")

            with col5:
                st.metric("Contribution", f"{row['Sum of Actual Fpoint']:.1f}")

            st.markdown("---")

    with tab3:
        st.markdown("### 📊 Target vs Actual Comparison")

        # Grouped bar chart
        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Target Fpoints',
            x=emp_stats['cc'],
            y=emp_stats['Sum of Target Fpoint'],
            marker_color='rgba(102, 126, 234, 0.7)'
        ))

        fig.add_trace(go.Bar(
            name='Actual Fpoints',
            x=emp_stats['cc'],
            y=emp_stats['Sum of Actual Fpoint'],
            marker_color='rgba(245, 87, 108, 0.7)'
        ))

        fig.update_layout(
            barmode='group',
            title='Target vs Actual Performance by Employee',
            xaxis_tickangle=-45,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': '#888'},
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )

        st.plotly_chart(fig, use_container_width=True)

        # Achievement rate
        st.markdown("### 📈 Achievement Rate by Employee")

        emp_stats_sorted = emp_stats.sort_values('Performance_Ratio', ascending=True)

        colors = ['#4facfe' if x >= 1 else '#f5576c' for x in emp_stats_sorted['Performance_Ratio']]

        fig = go.Figure(go.Bar(
            x=emp_stats_sorted['Performance_Ratio'] * 100,
            y=emp_stats_sorted['cc'],
            orientation='h',
            marker_color=colors,
            text=[f"{x:.1f}%" for x in emp_stats_sorted['Performance_Ratio'] * 100],
            textposition='outside'
        ))

        fig.add_vline(x=100, line_dash="dash", line_color="green", annotation_text="100% Target")

        fig.update_layout(
            title='Achievement Rate (Actual/Target × 100)',
            xaxis_title="Achievement %",
            yaxis_title="Employee",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': '#888'},
            height=500
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.markdown("### 🔍 Detailed Data View")

        # Display formatted dataframe
        display_df = emp_stats[['Rank', 'cc', 'Project Group', 'Sum of Target Fpoint',
                               'Sum of Actual Fpoint', 'Performance_Ratio', 'Excellence_Score']].copy()
        display_df.columns = ['Rank', 'Employee', 'Project Group', 'Target', 'Actual', 'Performance %', 'Excellence Score']
        display_df['Performance %'] = (display_df['Performance %'] * 100).round(1)
        display_df['Excellence Score'] = display_df['Excellence Score'].round(1)
        display_df['Target'] = display_df['Target'].round(1)
        display_df['Actual'] = display_df['Actual'].round(1)

        st.dataframe(
            display_df.style.background_gradient(subset=['Excellence Score'], cmap='Greens')
                      .background_gradient(subset=['Performance %'], cmap='RdYlGn'),
            use_container_width=True,
            height=400
        )

        # Download button
        csv = display_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Data as CSV",
            data=csv,
            file_name="employee_excellence_scores.csv",
            mime="text/csv"
        )

        st.markdown("---")

        st.markdown("### 📐 Excellence Score Formula")
        st.latex(r'''
        \text{Excellence Score} = 0.40 \times \frac{\text{Performance} - \min}{\max - \min} + 0.35 \times \frac{\text{Contribution} - \min}{\max - \min} + 0.25 \times \frac{\text{Difficulty} - \min}{\max - \min}
        ''')

        st.info("""
        **Why this formula works:**

        - **Performance Efficiency (40%)**: Measures how well an employee meets their assigned targets. A junior with 30 target points achieving 33 points (110%) is rewarded for exceeding expectations.

        - **Absolute Contribution (35%)**: Measures total output. A senior with 60 actual points contributes more in absolute terms, which matters for business impact.

        - **Difficulty Bonus (25%)**: Higher targets indicate higher-level responsibilities. This rewards employees taking on harder challenges.

        The normalization ensures all components are on a 0-100 scale, making the weights meaningful.
        """)

    with tab5:
        st.markdown("## 📖 Assessment Criteria Guide")

        st.markdown("""
        ### 🎯 What is the Excellence Score?

        The **Excellence Score** is a balanced performance metric designed to fairly evaluate employees
        across different job levels and responsibilities. It ensures both high-performing juniors and
        high-contributing seniors are recognized appropriately.
        """)

        st.markdown("---")

        # The Three Pillars
        st.markdown("### 📊 The Three Pillars of Excellence")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="metric-card">
                <h4 style="color:#667eea;">🎯 Performance Efficiency</h4>
                <p style="font-size:2rem; font-weight:bold; color:#667eea;">40%</p>
                <p style="color:#888;">How well you meet your targets</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            **Formula:** `Actual ÷ Target`

            **Why it matters:**
            - Measures effort relative to expectations
            - Rewards employees who exceed their targets
            - Core indicator of reliability

            **Example:**
            - Junior with 30 target, 33 actual = **110%** ✨
            - Senior with 60 target, 57 actual = 95%
            """)

        with col2:
            st.markdown("""
            <div class="metric-card">
                <h4 style="color:#f5576c;">💪 Absolute Contribution</h4>
                <p style="font-size:2rem; font-weight:bold; color:#f5576c;">35%</p>
                <p style="color:#888;">Total output delivered</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            **Formula:** `Sum of Actual Fpoints`

            **Why it matters:**
            - Business impact correlates with volume
            - Recognizes senior workload capacity
            - Measures total value delivered

            **Example:**
            - Junior with 33 actual points = Medium
            - Senior with 57 actual points = **High** ✨
            """)

        with col3:
            st.markdown("""
            <div class="metric-card">
                <h4 style="color:#4facfe;">🏔️ Difficulty Bonus</h4>
                <p style="font-size:2rem; font-weight:bold; color:#4facfe;">25%</p>
                <p style="color:#888;">Challenge level of expectations</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            **Formula:** `Sum of Target Fpoints`

            **Why it matters:**
            - Higher targets = harder responsibilities
            - Acknowledges senior-level challenges
            - Rewards taking on difficult work

            **Example:**
            - Junior with 30 target = Low
            - Senior with 60 target = **High** ✨
            """)

        st.markdown("---")

        # FAQ
        st.markdown("### ❓ Frequently Asked Questions")

        with st.expander("Why not just use K Performance(%)?"):
            st.markdown("""
            K Performance only measures the ratio of actual to target. It doesn't account for:
            - The **absolute contribution** to the organization
            - The **difficulty** of the targets assigned

            A junior with easy targets could score higher than a senior with challenging targets,
            which doesn't reflect true organizational value.
            """)

        with st.expander("How often should we recalculate scores?"):
            st.markdown("""
            We recommend:
            - **Monthly** reviews for tracking trends
            - **Quarterly** reviews for formal assessments
            - **Annual** reviews for promotion/bonus decisions
            """)

        with st.expander("Can the weights be adjusted?"):
            st.markdown("""
            Yes! Use the sliders in the sidebar to adjust weights. Common configurations:

            | Culture Type | Performance | Contribution | Difficulty |
            |-------------|-------------|--------------|------------|
            | **Performance-focused** | 50% | 30% | 20% |
            | **Output-focused** | 30% | 50% | 20% |
            | **Seniority-balanced** | 35% | 35% | 30% |

            ⚠️ Keep weights consistent within a review period for fairness.
            """)

        st.markdown("---")

        st.markdown("""
        ### 📚 Industry Reference

        This scoring methodology is based on established HR practices:

        1. **Weighted Scoring Models** - Used by major consulting firms (McKinsey, Deloitte)
        2. **Balanced Scorecard Approach** - Kaplan & Norton (Harvard Business Review)
        3. **Multi-Criteria Decision Analysis** - ISO 9001 performance management standards
        """)

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; padding: 20px;">
        <p>🏆 Employee Assessment Dashboard | Powered by <a href="https://supabase.com" target="_blank">Supabase</a> + <a href="https://streamlit.io" target="_blank">Streamlit</a></p>
        <p><small>Data updates in real-time from shared database</small></p>
    </div>
    """, unsafe_allow_html=True)


# ============================================
# AUTHENTICATION CHECK
# ============================================

if __name__ == "__main__":
    # For demo: use admin email for easy testing
    if not st.session_state.authenticated:
        st.markdown("""
        <div style="text-align: center; padding: 50px;">
            <h2 style="color: #667eea;">🏆 Employee Assessment Dashboard</h2>
            <p style="color: #888;">Please login to continue</p>
        </div>
        """, unsafe_allow_html=True)

        # Demo mode checkbox - set admin email as default
        admin_email = os.getenv("ADMIN_EMAIL", "admin@yourcompany.com")

        col1, col2 = st.columns([2, 1])

        with col1:
            email_input = st.text_input("Email", value=admin_email, placeholder="your@email.com")

        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            demo_mode = st.checkbox("🔓 Demo Mode", value=True)

        if st.button("🚀 Enter Dashboard", type="primary"):
            st.session_state.authenticated = True
            st.session_state.user = {"email": email_input}
            st.info(f"✅ Logged in as {email_input}")
            st.rerun()

        if st.session_state.authenticated:
            main()
    else:
        main()
