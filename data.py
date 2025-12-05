import pandas as pd

def load_data():
    gdp = pd.read_csv('data/gdp.csv')
    population = pd.read_csv('data/population.csv')
    energy = pd.read_csv('data/energy.csv')
    return gdp, population,energy