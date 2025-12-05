import matplotlib.pyplot as plt
import os

def create_chart(df, country, column, title, ylabel, filename):
    country_df = df[df['Country'] == country]
    plt.figure()
    plt.plot(country_df['Year'], country_df[column])
    plt.title(title)
    plt.xlabel('Year')
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(f'static/images/{filename}')
    plt.close()