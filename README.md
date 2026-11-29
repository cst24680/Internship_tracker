# InternTrack

InternTrack is a Streamlit dashboard for internship applications, company outcomes, and internship market insights. It includes dark and light appearance options.

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. From this folder, run `python -m streamlit run app.py`.

## Dashboard pages

- **Overview:** total applications and company counts by status.
- **Analytics:** company status breakdowns and selection rates.
- **Opportunities:** searchable internship listings.
- **Skills:** common skills in the listings.
- **Hiring Trends:** companies with the most listings, posting activity, and typical stipends.

The sidebar filters listings by location, category, work mode, and posting date. Its status filter applies to the application summary and analytics.

## Data files

- `application_status_counts.csv` supplies the company outcome charts. Its current values are illustrative demo counts; replace them with verified figures before using the dashboard for reporting.
- `indian_tech_career_intelligence_2026.csv` supplies internship listings, skills, and market trends.
- `.streamlit/config.toml` sets the initial dark theme. The app also supports switching to light mode.
