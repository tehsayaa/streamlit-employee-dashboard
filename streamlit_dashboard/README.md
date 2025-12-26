# 🏆 Employee Assessment Dashboard

A data-driven performance analytics dashboard built with **Streamlit** and **Supabase**. Track employee KPIs, calculate balanced excellence scores, and visualize performance metrics with an intuitive web interface.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Application Flow](#application-flow)
- [Code Structure](#code-structure)
- [Data Model](#data-model)
- [Scoring Algorithm](#scoring-algorithm)
- [Authentication](#authentication)
- [Deployment](#deployment)
- [Local Development](#local-development)
- [Configuration](#configuration)

---

## ✨ Features

### Performance Analytics
- **KPI Cards**: Total employees, average performance, total contribution, top excellence score
- **Top Performers Spotlight**: Top 6 performers in three categories
  - 🥇 Top 6 Performance (by K Performance %)
  - 🥈 Top 6 Contributors (by Actual Fpoints)
  - 🥉 Top 6 Excellence (by balanced score)

### Multi-Tab Dashboard
1. **📊 Overview**: Top 10 excellence scores, performance vs contribution scatter plot, radar chart for score components
2. **🏆 Leaderboard**: Full ranking with medals (🥇🥈🥉) for top 3
3. **📈 Comparison**: Target vs Actual grouped bar chart, achievement rate horizontal bar
4. **🔍 Details**: Formatted data table with CSV export, LaTeX formula explanation
5. **📖 Criteria Guide**: Comprehensive documentation with FAQs and methodology

### Admin Panel (Admin-Only)
- **Excel Upload**: Upload assessment data directly to Supabase
- **Weight Configuration**: Adjust evaluation criteria weights (40/35/25 default)
- **Database Info**: View total records and unique employees
- **Data Management**: Clear and replace data on upload

### Configurable Evaluation
- **Performance Efficiency** (default 40%): How well targets are met
- **Absolute Contribution** (default 35%): Total output delivered
- **Difficulty Bonus** (default 25%): Recognition for higher responsibilities

---

## 🏗️ Architecture

### Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit | Web UI & interactive components |
| **Backend** | Supabase | PostgreSQL database, REST API |
| **Data Processing** | Pandas, NumPy | Data manipulation & calculations |
| **Visualization** | Plotly | Interactive charts & graphs |
| **Authentication** | Supabase Auth | Email-based access control |
| **Config** | JSON file | Persistent weight settings |

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Cloud                         │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐         ┌──────────────┐                │
│  │   Browser    │ ◄──────► │  Streamlit   │                │
│  └──────────────┘         │    App       │                │
│                           └──────┬───────┘                │
│                                  │                         │
│                           ┌──────▼───────┐                │
│                           │  Supabase    │                │
│                           │  PostgreSQL  │                │
│                           └──────────────┘                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Application Flow

### 1. Application Initialization

```python
# Load environment variables
load_dotenv()

# Initialize Supabase client
@st.cache_resource
def get_supabase_client() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# Load configuration
config = load_config()  # From assessment_config.json
```

### 2. Authentication Flow

```
User visits app
     │
     ▼
Check session_state.authenticated
     │
     ├─ False → Show login screen
     │            │
     │            └─ Demo Mode: Pre-fill admin email
     │
     └─ True → Proceed to dashboard
```

**Authentication Logic**:
- Demo mode enabled by default for development
- Email input pre-filled with `ADMIN_EMAIL` from environment
- No OAuth required (simplified for internal use)
- Session state persists across reruns

### 3. Data Loading Flow

```
Dashboard loads
     │
     ▼
Load all data from Supabase
     │
     ├─ Apply filters (Year, Month, Project Group)
     │
     ├─ Filtered data → Calculate metrics
     │
     └─ Display in UI components
```

**Data Loading Code**:

```python
def load_data_from_supabase(supabase, years=None, months=None, groups=None):
    query = supabase.table('employee_assessments').select('*')

    if years:
        query = query.in_('year', years)
    if months:
        query = query.in_('month', months)
    if groups:
        query = query.in_('project_group', groups)

    response = query.execute()
    df = pd.DataFrame(response.data)

    # Rename columns to expected format
    df.rename(columns={
        'cc': 'cc',
        'department': 'Department of Member',
        'project_group': 'Project Group',
        # ...
    }, inplace=True)

    return df
```

### 4. Data Processing & Scoring Flow

```
Raw data from Supabase
     │
     ▼
Group by employee (cc)
     │
     ├─ Sum: Target Fpoint
     ├─ Sum: Actual Fpoint
     ├─ Mean: K Performance(%)
     └─ First: Project Group
     │
     ▼
Calculate Performance Ratio
     │
     ├─ Performance_Ratio = Actual / Target
     │
     ▼
Normalize Scores (0-100 scale)
     │
     ├─ Norm_Performance = normalize(Performance_Ratio)
     ├─ Norm_Contribution = normalize(Actual Fpoint)
     └─ Norm_Difficulty = normalize(Target Fpoint)
     │
     ▼
Apply Weights (from config)
     │
     ├─ Excellence_Score =
     │   (W_performance × Norm_Performance) +
     │   (W_contribution × Norm_Contribution) +
     │   (W_difficulty × Norm_Difficulty)
     │
     ▼
Calculate Rank
     │
     └─ Rank = rank(Excellence_Score, descending)
```

**Normalization Function**:

```python
def normalize_series(series):
    """Normalize to 0-100 scale."""
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series([50] * len(series), index=series.index)
    return ((series - min_val) / (max_val - min_val)) * 100
```

### 5. Admin Upload Flow

```
Admin uploads Excel file
     │
     ▼
Read Excel with pandas
     │
     ├─ Validate columns
     └─ Show row count
     │
     ▼
User clicks "Upload to Database"
     │
     ├─ Delete all existing data
     │   └─ supabase.table().delete().neq('id', 0).execute()
     │
     ├─ Prepare records (1000 per batch)
     │
     └─ Insert in batches
         └─ supabase.table().insert(batch).execute()
     │
     ▼
Show success message & rerun
```

**Upload Code**:

```python
def upload_data_to_supabase(supabase, df):
    # Step 1: Delete all existing data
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

    # Step 3: Insert in batches (1000 per request)
    batch_size = 1000
    for i in range(0, len(records), batch_size):
        batch = records[i:i + batch_size]
        supabase.table('employee_assessments').insert(batch).execute()
```

---

## 📁 Code Structure

### File Organization

```
employee-dashboard-cloud/
├── streamlit_dashboard/
│   ├── app_supabase.py          # Main application (1200+ lines)
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variable template
│   ├── .gitignore                # Git ignore rules
│   └── assessment_config.json    # Persistent weight config (generated at runtime)
├── README.md                      # This file
├── DEPLOY-SECRETS.txt             # Streamlit Cloud secrets reference
└── deploy-commands.bat            # GitHub deployment script
```

### app_supabase.py Structure

```python
# 1. Imports & Configuration (lines 1-223)
import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client
from dotenv import load_dotenv

# 2. Configuration Management (lines 40-122)
DEFAULT_CONFIG = {
    "weights": {"performance": 40, "contribution": 35, "difficulty": 25},
    "criteria": {...},
    "recognition": {...}
}

def load_config(): ...
def save_config(config): ...

# 3. Page Configuration (lines 124-222)
st.set_page_config(...)
st.markdown("<style>...</style>", unsafe_allow_html=True)

# 4. Supabase Client (lines 225-286)
@st.cache_resource
def get_supabase_client() -> Client: ...

def load_data_from_supabase(supabase, years, months, groups): ...
def upload_data_to_supabase(supabase, df): ...

# 5. Data Processing (lines 321-359)
def normalize_series(series): ...
def calculate_excellence_score(df): ...

# 6. Session State (lines 361-370)
if 'authenticated' not in st.session_state: ...
if 'user' not in st.session_state: ...

# 7. Main Application (lines 372-1138)
def main():
    # Header
    # Sidebar (filters + admin panel)
    # Load data
    # Calculate metrics
    # KPI Cards
    # Assessment Criteria expander
    # Top Performers Spotlight
    # Charts (5 tabs)
    # Footer

# 8. Authentication Check (lines 1140-1176)
if __name__ == "__main__":
    if not st.session_state.authenticated: ...
    else: main()
```

---

## 🗄️ Data Model

### Database Schema

**Table**: `public.employee_assessments`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | bigint | PRIMARY KEY, GENERATED BY DEFAULT AS IDENTITY | Unique record ID |
| `cc` | varchar(255) | NOT NULL | Employee ID/username |
| `department` | text | | Department name |
| `project_group` | text | | Project group/team |
| `year` | integer | NOT NULL | Assessment year (e.g., 2024) |
| `month` | text | NOT NULL | Assessment month (e.g., "January") |
| `target_fpoint` | float | NOT NULL, DEFAULT 0 | Target performance points |
| `actual_fpoint` | float | NOT NULL, DEFAULT 0 | Actual achieved points |
| `k_performance` | float | NOT NULL, DEFAULT 0 | Performance ratio (actual/target) |
| `created_at` | timestamp | DEFAULT TIMEZONE('utc', NOW()) | Record creation time |
| `updated_at` | timestamp | DEFAULT TIMEZONE('utc', NOW()) | Last update time |

### Indexes

```sql
CREATE INDEX idx_employee_assessments_cc ON public.employee_assessments(cc);
CREATE INDEX idx_employee_assessments_year ON public.employee_assessments(year);
CREATE INDEX idx_employee_assessments_month ON public.employee_assessments(month);
CREATE INDEX idx_employee_assessments_project_group ON public.employee_assessments(project_group);
```

### Row Level Security (RLS) Policies

```sql
-- Public read access
CREATE POLICY "Enable read access for all users"
ON public.employee_assessments FOR SELECT USING (true);

-- Public insert (for admin upload)
CREATE POLICY "Enable insert for all users"
ON public.employee_assessments FOR INSERT WITH CHECK (true);

-- Public update
CREATE POLICY "Enable update for all users"
ON public.employee_assessments FOR UPDATE USING (true);

-- Public delete
CREATE POLICY "Enable delete for all users"
ON public.employee_assessments FOR DELETE USING (true);
```

---

## 🧮 Scoring Algorithm

### The Excellence Score Formula

The **Excellence Score** is a balanced metric designed to fairly evaluate employees across different job levels and responsibilities.

#### Mathematical Formula

```
Excellence_Score = (W_performance × Norm_Performance) +
                   (W_contribution × Norm_Contribution) +
                   (W_difficulty × Norm_Difficulty)
```

Where:
- `Norm_Performance` = Normalized Performance Ratio (0-100)
- `Norm_Contribution` = Normalized Actual Fpoints (0-100)
- `Norm_Difficulty` = Normalized Target Fpoints (0-100)
- `W_performance` = 40% (default)
- `W_contribution` = 35% (default)
- `W_difficulty` = 25% (default)

#### Normalization

All components are normalized to a 0-100 scale:

```
Norm_X = ((X - X_min) / (X_max - X_min)) × 100
```

If `X_max == X_min`, all values are set to 50 (average).

### Why This Formula Works

| Challenge | Solution |
|-----------|----------|
| Junior employees have easier targets | **Performance %** rewards exceeding expectations |
| Senior employees contribute more volume | **Contribution** recognizes absolute output |
| Higher targets are harder to achieve | **Difficulty Bonus** acknowledges challenge level |

### Example Calculation

**Employee A (Junior)**:
- Target: 30 points
- Actual: 33 points
- Performance Ratio: 33/30 = 110%

**Employee B (Senior)**:
- Target: 60 points
- Actual: 57 points
- Performance Ratio: 57/60 = 95%

Without normalization:
- Employee A appears better (110% vs 95%)

With Excellence Score:
- Employee A: High performance reward, but low contribution/difficulty
- Employee B: Lower performance ratio, but high contribution/difficulty bonus
- **Result**: Both are fairly evaluated

---

## 🔐 Authentication

### Current Implementation (Demo Mode)

The application uses a simplified authentication system for internal use:

1. **Email Input**: Pre-filled with `ADMIN_EMAIL` from environment
2. **Demo Mode Checkbox**: Enabled by default
3. **Session Storage**: `st.session_state.authenticated` and `st.session_state.user`

### Admin Access Control

```python
admin_email = os.getenv("ADMIN_EMAIL", "admin@yourcompany.com")
user_email = st.session_state.user.get('email', '')

if user_email == admin_email:
    # Show Admin Panel
    # - Upload Excel files
    # - Adjust weights
    # - View database info
else:
    # Read-only mode
```

### Security Considerations

**For Production Use**:
- Implement proper OAuth2 with Supabase Auth
- Add role-based access control (RBAC)
- Restrict upload to authenticated admins only
- Use Row Level Security (RLS) policies with user context

---

## 🚀 Deployment

### Streamlit Cloud Deployment

#### Prerequisites

1. **Public GitHub Repository**: Streamlit Cloud requires public repos
2. **Supabase Project**: Set up with `employee_assessments` table
3. **Environment Variables**: Configure secrets in Streamlit Cloud

#### Deployment Steps

1. **Push code to GitHub**:
   ```bash
   cd d:\employee-dashboard-cloud
   gh repo create employee-dashboard-cloud --public --source=. --push
   ```

2. **Connect to Streamlit Cloud**:
   - Go to https://share.streamlit.io
   - Click "New app"
   - Select repository: `employee-dashboard-cloud`
   - Branch: `main`
   - Main file: `streamlit_dashboard/app_supabase.py`

3. **Configure Secrets** (Advanced Settings):

| Key | Value |
|-----|-------|
| `SUPABASE_URL` | `https://your-project.supabase.co` |
| `SUPABASE_ANON_KEY` | `your-anon-key` |
| `ADMIN_EMAIL` | `admin@yourdomain.com` |

4. **Deploy**: Click "Deploy" and wait for build completion

#### Environment Variables

Required variables (set in `.env` for local, secrets for cloud):

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key-here
ADMIN_EMAIL=admin@yourdomain.com
```

---

## 💻 Local Development

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/tehsayaa/employee-dashboard-cloud.git
cd employee-dashboard-cloud

# 2. Create virtual environment (recommended)
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r streamlit_dashboard/requirements.txt

# 5. Create .env file
cp streamlit_dashboard/.env.example streamlit_dashboard/.env

# 6. Edit .env with your Supabase credentials
# SUPABASE_URL=...
# SUPABASE_ANON_KEY=...
# ADMIN_EMAIL=...

# 7. Run the app
cd streamlit_dashboard
streamlit run app_supabase.py
```

### Dependencies

```
streamlit>=1.28.0      # Web framework
pandas>=2.0.0          # Data processing
plotly>=5.18.0         # Interactive charts
numpy>=1.24.0          # Numerical operations
matplotlib>=3.7.0      # Additional plotting
python-dotenv>=1.0.0   # Environment variables
supabase>=2.0.0        # Supabase client
openpyxl>=3.1.0        # Excel file reading
```

---

## ⚙️ Configuration

### Weight Configuration

The application uses a JSON configuration file for persistent weight settings.

**Config File**: `assessment_config.json` (auto-generated on first run)

**Default Configuration**:

```json
{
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
      "formula": "Actual Fpoints ÷ Target Fpoints",
      "icon": "🎯"
    },
    "contribution": {
      "name": "Absolute Contribution",
      "name_vi": "Đóng Góp Tuyệt Đối",
      "description": "Total output delivered to the organization",
      "formula": "Sum of Actual Fpoints",
      "icon": "💪"
    },
    "difficulty": {
      "name": "Difficulty Bonus",
      "name_vi": "Thưởng Độ Khó",
      "description": "Recognition for higher-level responsibilities",
      "formula": "Sum of Target Fpoints",
      "icon": "🏔️"
    }
  }
}
```

### Adjusting Weights

**Via Admin Panel**:
1. Login as admin
2. Scroll to "⚖️ Adjust Weights" in sidebar
3. Use sliders to adjust (must sum to 100%)
4. Click "💾 Save Config"

**Common Configurations**:

| Culture Type | Performance | Contribution | Difficulty |
|-------------|-------------|--------------|------------|
| **Balanced** (default) | 40% | 35% | 25% |
| **Performance-focused** | 50% | 30% | 20% |
| **Output-focused** | 30% | 50% | 20% |
| **Seniority-balanced** | 35% | 35% | 30% |

---

## 📊 Key Features Deep Dive

### Top Performers Spotlight

Shows top 6 employees in three categories:

1. **Performance**: Highest K Performance (%)
2. **Contribution**: Highest Actual Fpoints
3. **Excellence**: Highest balanced Excellence Score

Each entry displays:
- Medal (🥇🥈🥉) for top 3
- Rank number (#4, #5, #6)
- Employee name
- Metric value

### Assessment Criteria Expander

Collapsible section showing:
- Formula explanation
- Three pillars with descriptions
- Why this formula works
- Visual breakdown

### Multi-Tab Interface

**Tab 1: 📊 Overview**
- Top 10 excellence scores (bar chart)
- Performance vs Contribution (scatter plot)
- Score Component Analysis (radar chart for top 5)

**Tab 2: 🏆 Leaderboard**
- Full employee ranking
- Medals for top 3
- Excellence score, performance %, contribution

**Tab 3: 📈 Comparison**
- Target vs Actual (grouped bar chart)
- Achievement Rate (horizontal bar chart)

**Tab 4: 🔍 Details**
- Formatted data table
- Color-coded cells (green for high scores)
- CSV download button
- LaTeX formula explanation

**Tab 5: 📖 Criteria Guide**
- What is Excellence Score?
- The Three Pillars of Excellence
- FAQ section
- Industry references

---

## 🐛 Troubleshooting

### Common Issues

**1. Supabase Connection Error**
```
❌ Error loading data: APIError
```
**Solution**: Check `SUPABASE_URL` and `SUPABASE_ANON_KEY` in `.env`

**2. Upload Failed**
```
❌ Upload failed: new row violates row-level security policy
```
**Solution**: Update RLS policies to allow public INSERT

**3. No Data Displayed**
```
⚠️ No data available. Please ask admin to upload data.
```
**Solution**: Login as admin and upload Excel data

**4. Weights Don't Sum to 100%**
```
⚠️ Weights sum to 95%. Must equal 100%!
```
**Solution**: Adjust sliders until total is 100%

---

## 📝 License

Proprietary - Internal Use Only

---

## 🤝 Contributing

This is an internal tool. For questions or suggestions, please contact the HR department.

---

## 📞 Support

For technical issues or deployment assistance, contact the development team.

**Last Updated**: December 2025
**Version**: 1.0.0
