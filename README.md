\# HDFC Retail Banking Analytics



Student: YOUR NAME

Course/Batch: YOUR COURSE



\## Project Question

Which customers may leave, which loans may default, and what should the bank prioritize?



\## About

Classroom project using synthetic banking data. It is not real HDFC Bank data and contains no records about real people.



\## Repository Structure

\- `data/raw/` - original synthetic CSV files (not committed)

\- `data/processed/` - cleaned/derived data (not committed)

\- `sql/setup/` - SQL scripts to create databases and tables

\- `sql/practice/` - SQL practice queries

\- `backups/` - database backups (not committed)

\- `notebooks/` - Jupyter notebooks (start with `00\_repository\_verification.ipynb`)

\- `reports/figures/` - charts and report images

\- `dashboard/` - Streamlit dashboard code (later stages)

\- `.env.example` - template for database settings (copy to `.env`, never commit `.env`)

\- `requirements.txt` - Python dependencies with versions



\## Tools

Python, Git, GitHub, Jupyter and SQL/MySQL (later stages).



\## Setup

```bat

git clone https://github.com/YOUR-USERNAME/hdfc-banking-analytics.git

cd hdfc-banking-analytics

python -m venv .venv

.venv\\Scripts\\activate

pip install -r requirements.txt

copy .env.example .env

jupyter lab

```

Then open `notebooks/00\_repository\_verification.ipynb` and run all cells.



\## Data

Synthetic CSV files are supplied separately and not committed. Place them in `data/raw/`. Because the data is synthetic, results do not reflect real customers or real bank performance.



\## Progress

Day 1: Repository setup and environment verification.

