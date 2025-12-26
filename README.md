# Employee Assessment Dashboard

A data-driven performance analytics dashboard built with Streamlit and Supabase.

## Features

- **Performance Analytics**: Track employee KPIs and performance metrics
- **Excellence Leaderboard**: Ranking system based on balanced scoring
- **Top Performers**: Spotlight on top 6 performers by category
- **Multi-tab Views**: Overview, Leaderboard, Comparison, Details, and Criteria Guide
- **Admin Panel**: Upload Excel data directly to Supabase database
- **Configurable Weights**: Adjust evaluation criteria weights

## Tech Stack

- **Frontend**: Streamlit
- **Backend**: Supabase (PostgreSQL)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly

## Deployment

This app is deployed on Streamlit Cloud.

### Environment Variables

The following secrets are configured in Streamlit Cloud:

- `SUPABASE_URL`: Supabase project URL
- `SUPABASE_ANON_KEY`: Supabase anonymous key
- `ADMIN_EMAIL`: Admin email for data upload access

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Run the app
streamlit run streamlit_dashboard/app_supabase.py
```

## Database Schema

The app uses a single table `employee_assessments` with the following structure:

| Column | Type | Description |
|--------|------|-------------|
| id | bigint | Primary key |
| cc | varchar | Employee ID |
| department | text | Department name |
| project_group | text | Project group |
| year | integer | Assessment year |
| month | text | Assessment month |
| target_fpoint | float | Target performance points |
| actual_fpoint | float | Actual achieved points |
| k_performance | float | Performance ratio |

## License

Proprietary - Internal Use Only
