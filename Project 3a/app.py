import csv
import pygal        #Graphing module
import lxml         #lets pygal be displayed in browser
import requests     #lets you make http requests to query api 
from flask import Flask, render_template, request, url_for, flash, redirect, abort
from datetime import datetime

API_KEY = "ZZ1K8PF7A9EEDCR9"
# make a Flask application object called app
app = Flask(__name__)
app.config["DEBUG"] = True
app.config["SECRET_KEY"] = 'secret'

#Function to get all symbols from stocks.csv
def getSymbols():
    symbols = []
    with open('stocks.csv', 'r', newline='') as file:
        reader = csv.reader(file)
        for i, row in enumerate(reader):
            if i != 0:
                symbols.append(row[0])
    return symbols

#Function to filter json data from api by dates
#This was adapted from original project 3
def filter_data_by_date(json_data, start_date, end_date):
    print(json_data)
    # Checking if the dates are correctly inputted in the right order
    try:
        start_date = datetime.strptime(start_date, "%Y-%m-%d")
        end_date = datetime.strptime(end_date, "%Y-%m-%d")
    except:
        print("Error: Date should be in YYYY-MM-DD")
    end = end_date
    begin = start_date
    # Making sure the end date is after the start date.
    if end < begin:
        print("Error: End date must be after start date")
        return
    
    time_series_key = None

    #Checking for the correct time series key from the data
    if "Time Series (5min)" in json_data:
        time_series_key = "Time Series (5min)"
    elif "Time Series (Daily)" in json_data:
        time_series_key = "Time Series (Daily)"
    elif "Weekly Time Series" in json_data:
        time_series_key = "Weekly Time Series"
    elif "Monthly Time Series" in json_data:
        time_series_key = "Monthly Time Series"

    #Error message if no time series data is found.
    if time_series_key == None:
        print("Error: Time series data could not be found")
        return None
    
    # Getting the time series data
    time_series_data = json_data[time_series_key]

    # storing the time series data
    data_filtered = {}

    #Looping through the dates in the data
    for date_string in time_series_data:
        date = datetime.strptime(date_string, "%Y-%m-%d")

        #Checking if the date is in the correct range and then adding the date to the data
        if begin <= date <= end:
            data_filtered[date_string] = time_series_data[date_string]

        #Check if any data was actually found
    if len(data_filtered) == 0:
        print("Error: No data was found in the date range")
        return None
        
    result = {}

    if "Meta Data" in json_data:
        result["Meta Data"] = json_data["Meta Data"]

    result[time_series_key] = data_filtered
    
    return result

#function to make a request to the api
#This was adapted from original project 3
def makeApiRequest(func : str,  symbol : str, apikey : str, start_date : str, end_date : str):
    '''Func: TIME_SERIES_MONTHLY, TIME_SERIES_INTRADAY, TIME_SERIES_DAILY, TIME_SERIES_WEEKLY
    Symbol: Stock Symbol
    Apikey: String from site
    Start_date & End_date: yyyy-mm-dd'''
    #get url
    if func == "TIME_SERIES_INTRADAY":
        url = 'https://www.alphavantage.co/query?function=' + func + '&symbol=' + symbol + '&interval=5min&apikey=' + apikey
    else:
        url = 'https://www.alphavantage.co/query?function=' + func + '&symbol=' + symbol + '&apikey=' + apikey

    #make a request to that url to get the json
    r = requests.get(url)

    #use .json() on the request. This changes it to a dictionary that python can use.
    data = r.json()

    filterered_data = filter_data_by_date(data, start_date, end_date)

    return filterered_data

# function to make the graph and return the svg
def getGraph():
    pass

# use the app.route() decorator to create a Flask view function called index()
@app.route('/', methods=('GET','POST'))
def index():
    graphs = []
    svg_data = None
    symbols = getSymbols()
    if request.method == "POST":
        graphs.append("Hey")
        print("Symbol: " + request.form['symbols'])
        print("Chart: " + request.form['charts'])
        print("Series: " + request.form['times'])
        print("Start Date: " + request.form['start'])
        print("End Date: " + request.form['end'])
        # -- Adapted from original project 3 --
        stock_data = makeApiRequest(request.form['times'], request.form['symbols'], API_KEY, request.form['start'], request.form['end'])
        print(stock_data)
        key = list(stock_data.keys())[1]
        dates = stock_data[key].keys()
        open_values = []
        high_values = []
        low_values = []
        close_values = []
        for date in dates:
            open_values.append(float(stock_data[key][date]['1. open']))
            high_values.append(float(stock_data[key][date]['2. high']))
            low_values.append(float(stock_data[key][date]['3. low']))
            close_values.append(float(stock_data[key][date]['4. close']))
        if request.form['charts'] == "bar":
            chart = pygal.Bar()
        else:
            chart = pygal.Line()
        chart.title = "Data for " + request.form['symbols']
        chart.x_labels = dates
        chart.add('Open', open_values)
        chart.add('High', high_values)
        chart.add('Low', low_values)
        chart.add('Close', close_values)
        # Render to SVG and parse with lxml
        svg_data = chart.render_data_uri()

    return render_template('index.html', symbols=symbols, graphs=graphs, svg=svg_data)

app.run(host="0.0.0.0")
