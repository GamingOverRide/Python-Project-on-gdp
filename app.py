from flask import Flask, render_template, request
import os
from data import load_data
from charts import create_chart
import requests
from flask import jsonify
import base64
import io
import matplotlib.pyplot as plt
import pandas as pd

app = Flask(__name__)

# Root URL → Home Page
@app.route('/')
def home_page():
    return render_template('home.html')

# Intro page
@app.route('/intro')
def intro():
    return render_template('intro.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    # Load CSVs
    gdp_df = pd.read_csv("data/gdp.csv")
    pop_df = pd.read_csv("data/population.csv")
    inflation_df = pd.read_csv("data/inflation.csv")

    # Strip column names and country names
    for df in [gdp_df, pop_df, inflation_df]:
        df.columns = df.columns.str.strip()
        if 'Country' not in df.columns:
            # Attempt to find the country column
            for col in df.columns:
                if 'country' in col.lower():
                    df.rename(columns={col: 'Country'}, inplace=True)
                    break
        df['Country'] = df['Country'].str.strip()

    countries = sorted(gdp_df['Country'].unique())
    years = [col for col in gdp_df.columns if col.isdigit()]

    # Default values for metrics
    metrics = {
        "GDP": "—",
        "Population": "—",
        "Inflation": "—"
    }

    chart1_path = None
    chart2_path = None
    country = None
    year = None

    if request.method == "POST":
        country = request.form.get("country")
        year = request.form.get("year")

        # ---- Extract metrics dynamically ----
        try:
            metrics["GDP"] = gdp_df.loc[gdp_df['Country']==country, year].iloc[0]
        except:
            metrics["GDP"] = "—"

        try:
            metrics["Population"] = pop_df.loc[pop_df['Country'] == country, year].iloc[0]
        except:
            metrics["Population"] = "—"

        try:
            metrics["Inflation"] = inflation_df.loc[inflation_df['Country'] == country, year].iloc[0]
        except:
            metrics["Inflation"] = "—"

        # Optional: format metrics nicely
        if metrics["Population"] != "—":
            metrics["Population"] = f"{int(metrics['Population']):,}"
        if metrics["Inflation"] != "—":
            metrics["Inflation"] = f"{metrics['Inflation']:.2f}%"
        if metrics["GDP"] != "—":
            metrics["GDP"] = f"{metrics['GDP']:,}"

        os.makedirs("static/charts", exist_ok=True)

        # ---- Chart 1: GDP Trend ----
        yearly_values = gdp_df[gdp_df['Country']==country][years].values.flatten().astype(float)
        chart1_path = f"static/charts/gdp_trend_{country}.png"
        plt.figure(figsize=(8,4))
        plt.plot(years, yearly_values,)
        plt.title(f"GDP Trend: {country}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(chart1_path)
        plt.close()

        # ---- Chart 2: Top 10 GDP countries for selected year ----
        top10 = gdp_df[['Country', year]].sort_values(by=year, ascending=False).head(10)
        chart2_path = f"static/charts/top10_{year}.png"
        plt.figure(figsize=(8,4))
        plt.bar(top10['Country'], top10[year])
        plt.title(f"Top 10 GDP Countries ({year})")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(chart2_path)
        plt.close()

        return render_template(
            "dashboard.html",
            countries=countries,
            years=years,
            country=country,
            year=year,
            metrics=metrics,
            chart1=chart1_path,
            chart2=chart2_path
        )

    return render_template("dashboard.html", countries=countries, years=years)


@app.route('/dashboard3', methods=['GET', 'POST'])
def dashboard3():
    # Load CSVs
    percapita_df = pd.read_csv("data/per_capita.csv")
    ppp_df = pd.read_csv("data/ppp.csv")
    
    # Strip column names and country names
    for df in [percapita_df, ppp_df]:
        df.columns = df.columns.str.strip()
        if 'Country' not in df.columns:
            for col in df.columns:
                if 'country' in col.lower():
                    df.rename(columns={col: 'Country'}, inplace=True)
                    break
        df['Country'] = df['Country'].str.strip()

    countries = sorted(percapita_df['Country'].unique())
    years = [col for col in percapita_df.columns if col.isdigit()]

    # Default values for metrics
    metrics = {
        "Per Capita GDP": "—",
        "PPP": "—"
    }

    chart1_path = None
    chart2_path = None
    country = None
    year = None

    if request.method == "POST":
        country = request.form.get("country")
        year = request.form.get("year")

        # ---- Extract metrics dynamically ----
        try:
            metrics["Per Capita GDP"] = percapita_df.loc[percapita_df['Country']==country, year].iloc[0]
        except:
            metrics["Per Capita GDP"] = "—"

        try:
            metrics["PPP"] = ppp_df.loc[ppp_df['Country']==country, year].iloc[0]
        except:
            metrics["PPP"] = "—"

        # Optional formatting
        if metrics["Per Capita GDP"] != "—":
            metrics["Per Capita GDP"] = f"{metrics['Per Capita GDP']:,}"
        if metrics["PPP"] != "—":
            metrics["PPP"] = f"{metrics['PPP']:,}"

        os.makedirs("static/charts", exist_ok=True)

        # ---- Chart 1: Per Capita GDP Trend ----
        yearly_values = percapita_df[percapita_df['Country']==country][years].values.flatten().astype(float)
        chart1_path = f"static/charts/percapita_trend_{country}.png"
        plt.figure(figsize=(8,4))
        plt.plot(years, yearly_values, marker='o')
        plt.title(f"Per Capita GDP Trend: {country}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(chart1_path)
        plt.close()


        if len(yearly_values) > 0:
            plt.figure()
            plt.plot(years, yearly_values, marker='o')
            plt.xticks(rotation=45)
            chart_path = f"static/charts/per_capita_{country}.png"
            plt.savefig(chart_path, bbox_inches='tight')
            plt.close()
        else:
            chart_path = None

        # ---- Chart 2: Top 10 Per Capita GDP countries for selected year ----
        top10 = percapita_df[['Country', year]].sort_values(by=year, ascending=False).head(10)
        chart2_path = f"static/charts/top10_percapita_{year}.png"
        plt.figure(figsize=(8,4))
        plt.bar(top10['Country'], top10[year])
        plt.title(f"Top 10 Per Capita GDP Countries ({year})")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(chart2_path)
        plt.close()

        return render_template(
            "dashboard3.html",
            countries=countries,
            years=years,
            country=country,
            year=year,
            metrics=metrics,
            chart1=chart1_path,
            chart2=chart2_path
        )

    return render_template("dashboard3.html", countries=countries, years=years)


@app.route('/dashboard2')
def dashboard2():
    return render_template('dashboard2.html')



if __name__ == "__main__":
    app.run(debug=True)
