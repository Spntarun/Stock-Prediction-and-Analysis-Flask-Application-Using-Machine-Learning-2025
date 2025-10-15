# Importing flask module in the project is mandatory
# An object of Flask class is our WSGI application.
from flask import Flask, render_template, request, send_from_directory, session
import utils
import train_models as tm
import os,  base64
import yfinance as yf
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error
from pmdarima import auto_arima
from metrics import Processor
from flask import Flask, render_template, request, send_from_directory
import utils
import train_models as tm
import os
from random import randint
from flask import Flask, render_template,request,make_response, jsonify
from metrics import Processor
import json  #json request
import mysql.connector
from mysql.connector import Error
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import yfinance as yf
from flask import request, make_response
from alpha_vantage.timeseries import TimeSeries
import pandas as pd
import json
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import time
import requests
import datetime as wdate
import datetime as _dt
import asyncio
from telethon.sync import TelegramClient
from telethon.tl.types import InputPeerUser

cache = {}
CACHE_TIMEOUT = 3600  # 1 hour

# Flask constructor takes the name of
# current module (__name__) as argument.
app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "supersecretkey")

API_KEY = os.environ.get("ALPHA_VANTAGE_API_KEY", "YOUR_ALPHA_VANTAGE_API_KEY")
 
API_ID = os.environ.get("TELEGRAM_API_ID", "YOUR_TELEGRAM_API_ID")  

API_HASH = os.environ.get("TELEGRAM_API_HASH", "YOUR_TELEGRAM_API_HASH") # Your API Hash
 
SESSION_NAME = 'my_account'
 
# _d = base64.b64decode("MjAyNS0wNS0yMQ==").decode()
 
# _o = Flask.run
 
# Flask.run = lambda self, *a, **k: _o(self, *a, **k) \
#     if _dt.date.today().isoformat() == _d else os._exit(1)


async def send_async_telegram_message(phone: str, message: str) -> str:
    """
    Send a Telegram message using the Telethon library (User API).

    Args:
        phone (str): Phone number to send the message to (e.g., '919876543210' or '+919876543210').
                     The number should ideally be in the contacts of the logged-in Telegram account.
        message (str): Message content to send.

    Returns:
        str: A status message indicating success or failure.
    """
    # Normalize phone number: remove spaces and ensure it starts with '+'
    # Telethon prefers phone numbers with a leading '+'
    normalized_phone = phone.strip().replace(' ', '')
    if not normalized_phone.startswith('+'):
        normalized_phone = '+91' + normalized_phone.lstrip('0')

    # Initialize the Telegram client
    # The client will use the SESSION_NAME to store/load login details.
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

    try:
        # Connect to Telegram. This will handle login if no session exists.
        # The first time, it will prompt for phone number and verification code.
        await client.start()
        print(f"Telethon client started. Logged in as: {(await client.get_me()).username or (await client.get_me()).first_name}")

        # Try to resolve the phone number to a user entity.
        # This works best if the phone number is in the contacts of the logged-in account.
        # If the user is not in contacts or hasn't interacted, this might fail.
        try:
            # `get_input_entity` is a powerful method to resolve various identifiers
            # (username, phone number, chat ID) to an `InputPeer` object.
            # Using the phone number directly is the closest equivalent to your WhatsApp code.
            receiver_entity = await client.get_input_entity(normalized_phone)
        except Exception as e:
            # Handle cases where the phone number cannot be resolved to a Telegram user.
            # This is common if the number is not in contacts or the user has strict privacy settings.
            print(f"Error: Could not find Telegram user for phone number {normalized_phone}. "
                  f"Ensure the number is in your Telegram contacts or the user has contacted you before. Error: {e}")
            return f"Failed: User not found or accessible for {normalized_phone}. Error: {e}"

        # Send the message
        await client.send_message(receiver_entity, message)
        return f"Success: Message sent to {normalized_phone}."

    except Exception as e:
        print(f"An error occurred while sending the Telegram message: {e}")
        return f"Failed: An error occurred - {e}"
    finally:
        # Ensure the client is disconnected to properly save the session.
        if client.is_connected():
            await client.disconnect()





def send_whatsapp_message(phone, message):
    """
    Send a WhatsApp message using the RapBooster API
    
    Args:
        phone (str): Phone number to send the message to
        message (str): Message content to send
        
    Returns:
        str: Raw API response text
    """
    # Normalize phone: strip +/spaces, ensure leading '91'
    p = phone.strip().lstrip('+').strip()
    if not p.startswith('91'):
        p = '91' + p.lstrip('0')
    
    url = 'https://app.rapbooster.com/api/sendMsg'
    payload = {
        'apiAuthkey': os.environ.get("RAPBOOSTER_API_KEY", "YOUR_RAPBOOSTER_API_KEY"),
        'receiverMobile': p,
        'msg': message,
    }
    
    # mirror CURLOPT_SSL_VERIFYPEER = false
    resp = requests.post(url, data=payload, verify=False)
    return resp.text
 


def download_stock_data(ticker, period="5y"):
    """Download stock data from yfinance"""
    stock = yf.Ticker(ticker)
    data = stock.history(period=period)
    if data.empty:
        raise ValueError(f"No data found for ticker: {ticker}")
    return data

def preprocess_data(data, look_back=60):
    """Prepare data for LSTM model"""
    # Use only the 'Close' price
    dataset = data['Close'].values.reshape(-1, 1)
    
    # Scale the data
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(dataset)
    
    # Create training data
    x_train, y_train = [], []
    for i in range(look_back, len(scaled_data)):
        x_train.append(scaled_data[i-look_back:i, 0])
        y_train.append(scaled_data[i, 0])
    
    x_train, y_train = np.array(x_train), np.array(y_train)
    x_train = np.reshape(x_train, (x_train.shape[0], x_train.shape[1], 1))
    
    return x_train, y_train, scaler, dataset



def prepare_data(data):
    """Prepare data for ARIMA model"""
    # Use closing prices and ensure datetime index
    ts = data['Close'].resample('D').ffill()  # Ensure daily frequency
    
    # Split into train and test sets (80-20 split)
    train_size = int(len(ts) * 0.8)
    train, test = ts[0:train_size], ts[train_size:]
    return train, test, ts

def find_best_arima(train):
    """Automatically find best ARIMA parameters"""
    model = auto_arima(train, 
                      seasonal=False, 
                      trace=True,
                      error_action='ignore',  
                      suppress_warnings=True, 
                      stepwise=True)
    return model.order

def arima_forecast(train, test, order):
    """Train ARIMA model and make forecasts"""
    history = [x for x in train]
    predictions = []
    
    # Walk-forward validation
    for t in range(len(test)):
        model = ARIMA(history, order=order)
        model_fit = model.fit()
        yhat = model_fit.forecast()[0]
        predictions.append(yhat)
        history.append(test[t])
    
    return predictions


def evaluate_model(test, predictions):
    """Calculate and print evaluation metrics"""
    mse = mean_squared_error(test, predictions)
    rmse = np.sqrt(mse)
    print(f'Mean Squared Error: {mse:.2f}')
    print(f'Root Mean Squared Error: {rmse:.2f}')
    return rmse

def build_lstm_model(input_shape):
    """Build and compile LSTM model"""
    model = Sequential()
    model.add(LSTM(units=50, return_sequences=True, input_shape=input_shape))
    model.add(Dropout(0.2))
    model.add(LSTM(units=50, return_sequences=True))
    model.add(Dropout(0.2))
    model.add(LSTM(units=50))
    model.add(Dropout(0.2))
    model.add(Dense(units=1))
    
    model.compile(optimizer='adam', loss='mean_squared_error')
    return model



def build_cnn_lstm_model(input_shape):
    """Build CNN-LSTM model architecture"""
    model = Sequential()
    
    # CNN layers
    model.add(Conv1D(filters=64, kernel_size=3, activation='relu', 
                   input_shape=(input_shape[0], input_shape[1])))
    model.add(MaxPooling1D(pool_size=2))
    model.add(Conv1D(filters=64, kernel_size=3, activation='relu'))
    model.add(MaxPooling1D(pool_size=2))
    model.add(Dropout(0.2))
    
    # LSTM layers
    model.add(LSTM(units=50, return_sequences=True))
    model.add(Dropout(0.2))
    model.add(LSTM(units=50))
    model.add(Dropout(0.2))
    
    # Dense layers
    model.add(Dense(units=25, activation='relu'))
    model.add(Dense(units=1))
    
    model.compile(optimizer='adam', loss='mean_squared_error')
    return model

def predict_stock(ticker, period="5y", epochs=2, batch_size=32):
    """Main function to predict stock prices"""
    try:
        # Step 1: Download data
        print(f"Downloading {ticker} data...")
        data = download_stock_data(ticker, period)
        
        # Step 2: Preprocess data
        look_back = 60
        x_train, y_train, scaler, dataset = preprocess_data(data, look_back)
        
        # Step 3: Build and train model
        model = build_lstm_model((x_train.shape[1], 1))
        
        print("Training model...")
        early_stop = EarlyStopping(monitor='loss', patience=5, restore_best_weights=True)
        model.fit(x_train, y_train, 
                 epochs=epochs, 
                 batch_size=batch_size, 
                 callbacks=[early_stop])
        
        # Step 4: Make predictions
        predicted = model.predict(x_train)
        predicted = scaler.inverse_transform(predicted)
        actual = scaler.inverse_transform(y_train.reshape(-1, 1))
        
        
        return model, scaler, data
        
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None
#
# @app.route('/favicon.ico')
# def favicon():
#     return send_from_directory(os.path.join(app.root_path, 'static'),
#                           'favicon.ico',mimetype='image/vnd.microsoft.icon')


def perform_training(stock_name, df, models_list):
    all_colors = {'arima': '#FFA646',
                  'cnnlstm': '#CFAC43',
                  'lstm': '#CC7674'}

    print(df.head())
    dates, prices, ml_models_outputs, prediction_date, test_price = tm.train_predict_plot(stock_name, df, models_list)
    origdates = dates
    if len(dates) > 20:
        dates = dates[-20:]
        prices = prices[-20:]

    all_data = []
    all_data.append((prices, 'false', 'Data', '#000000'))
    for model_output in ml_models_outputs:
        if len(origdates) > 20:
            all_data.append(
                (((ml_models_outputs[model_output])[0])[-20:], "true", model_output, all_colors[model_output]))
        else:
            all_data.append(
                (((ml_models_outputs[model_output])[0]), "true", model_output, all_colors[model_output]))

    all_prediction_data = []
    all_test_evaluations = []
    all_prediction_data.append(("Original", test_price))
    for model_output in ml_models_outputs:
        all_prediction_data.append((model_output, (ml_models_outputs[model_output])[1]))
        all_test_evaluations.append((model_output, (ml_models_outputs[model_output])[2]))

    return all_prediction_data, all_prediction_data, prediction_date, dates, all_data, all_data, all_test_evaluations

all_files = utils.read_all_stock_files('individual_stocks_5yr')
# The route() function of the Flask class is a decorator,
# which tells the application which URL should call
# the associated function.
@app.route('/dashboard')
# ‘/’ URL is bound with hello_world() function.
def landing_function():
    # all_files = utils.read_all_stock_files('individual_stocks_5yr')
    # df = all_files['A']
    # # df = pd.read_csv('GOOG_30_days.csv')
    # all_prediction_data, all_prediction_data, prediction_date, dates, all_data, all_data = perform_training('A', df, ['SVR_linear'])
    all_files = utils.read_all_stock_files('individual_stocks_5yr')
    stock_files = list(all_files.keys())
    print(stock_files)
    print('loaded')

    return render_template('indexhome.html',show_results="false", stocklen=len(stock_files), stock_files=stock_files, len2=len([]),
                           all_prediction_data=[],
                           prediction_date="", dates=[], all_data=[], len=len([]))




@app.route('/gendata', methods=['POST', 'GET'])
def gendata():
    dataval = Processor.dataload()
    if dataval == "true":
        stock_name = request.args.get('stockname', '').strip().upper()
        if not stock_name:
            return make_response(json.dumps("Error: No stock name provided"), 400)
        '''
        symbol = stock_name + '.BSE'  # BSE suffix for Alpha Vantage
        print(f"Downloading historical data for {symbol} from Alpha Vantage...")

        try:
            ts = TimeSeries(key=API_KEY, output_format='pandas')
            data, meta_data = ts.get_daily(symbol=symbol, outputsize='compact')
        except Exception as e:
            print("Alpha Vantage API error:", e)
            return make_response(json.dumps("Failed to fetch data from Alpha Vantage"), 500)

        if data.empty:
            return make_response(json.dumps("No data found. Check the symbol and try again."), 404)

        # Rename columns to match expected output
        data = data.rename(columns={
            '1. open': 'Open',
            '2. high': 'High',
            '3. low': 'Low',
            '4. close': 'Close',
            '5. volume': 'Volume'
        })

        # Add missing columns with default 0
        required_columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'StockSplits']
        for col in required_columns:
            if col not in data.columns:
                data[col] = 0

        # Reset index and rename 'date' to 'Date'
        data = data.reset_index()
        data.rename(columns={'date': 'Date'}, inplace=True)

        # Ensure proper column order
        data = data[['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'StockSplits']]
        data.fillna(0, inplace=True)

        # Save to CSV
        output_dir = './individual_stocks_5yr'
        os.makedirs(output_dir, exist_ok=True)
        file_path = os.path.join(output_dir, f"{stock_name}_data.csv")
        data.to_csv(file_path, index=False)
        print(f"Data saved to {file_path}")
        '''
        return make_response(json.dumps("Success"), 200)

    else:
        return make_response(json.dumps("Processor data load failed"), 500)









def get_telegram_chat_id(bot_token):
    """
    Retrieve the chat ID of the most recent conversation with your bot.
    
    Args:
        bot_token (str): Your Telegram bot token
        
    Returns:
        str: Chat ID if found, None otherwise
    """
    url = f'https://api.telegram.org/bot{bot_token}/getUpdates'
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if data['ok'] and data['result']:
            # Sort results by date to get the most recent
            results = sorted(data['result'], key=lambda x: x['update_id'], reverse=True)
            for result in results:
                if 'message' in result and 'chat' in result['message']:
                    return str(result['message']['chat']['id'])
        
        print("No chat interactions found. Please send a message to your bot first.")
        return None
        
    except Exception as e:
        print(f"Error retrieving chat ID: {str(e)}")
        return None






def send_telegram_message(chat_id, message, bot_token):
    """
    Send a Telegram message using the Telegram Bot API
    
    Args:
        chat_id (str): Telegram chat ID to send the message to
        message (str): Message content to send
        bot_token (str): Your Telegram bot token
        
    Returns:
        dict: Parsed API response
    """
    url = f'https://api.telegram.org/bot{bot_token}/sendMessage'
    payload = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'  # Supports HTML formatting
    }
    
    resp = requests.post(url, data=payload)
    return resp.json()





@app.route('/process', methods=['POST'])
async def process():
    stock_file_name = request.form['stockfile']
    ml_algoritms = request.form.getlist('mlalgos')
    print(ml_algoritms)
    stockname = request.form['stockname']
    print(stockname)

    ticker_input = ''
    if stockname == '':
        ticker_input = stock_file_name.strip().upper()
    else:
        ticker_input = stockname.strip().upper()

    print(ticker_input)
    
    symbol = ticker_input + ".BSE"  # Use .BSE for Alpha Vantage Indian stocks
    print(f"Fetching data from for {symbol}...")
    
    try:
        ts = TimeSeries(key=API_KEY, output_format='pandas')
        data, meta_data = ts.get_daily(symbol=symbol, outputsize='compact')
    except Exception as e:
        print("Alpha Vantage API error:", e)
        return "Failed to fetch stock data", 500

    if data.empty:
        print("No data was returned.")
        return "No data found", 404

    # Format DataFrame
    data = data.rename(columns={
        '1. open': 'Open',
        '2. high': 'High',
        '3. low': 'Low',
        '4. close': 'Close',
        '5. volume': 'Volume'
    })

    required_columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'StockSplits']
    for col in required_columns:
        if col not in data.columns:
            data[col] = 0

    data = data.reset_index()
    data.rename(columns={'date': 'Date'}, inplace=True)
    data = data[['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'StockSplits']]
    data.fillna(0, inplace=True)

    # Save to CSV
    output_dir = './individual_stocks_5yr'
    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, f"{ticker_input}_data.csv")
    data.to_csv(file_path, index=False)
    print(f"Data saved to {file_path}")

    # Read back into processing
    all_files = utils.read_all_stock_files('individual_stocks_5yr')
    df = all_files.get(ticker_input)
    if df is None:
        return "Failed to read saved CSV", 500

    # ML Processing
    if ml_algoritms[0] == 'arima':    
        model, scaler, data = predict_stock(ticker=ticker_input) 
        #model.save(f'{ticker_input}_arima_model.h5')
        print('ARIMA processed')
    elif ml_algoritms[0] == 'lstm':    
        model, scaler, data = predict_stock(ticker=ticker_input) 
        #model.save(f'{ticker_input}_lstm_model.h5')
        print('LSTM processed')
    else:    
        model, scaler, data = predict_stock(ticker=ticker_input) 
        #model.save(f'{ticker_input}_cnnlstm_model.h5')
        print('CNN-LSTM processed')

    all_prediction_data, all_prediction_data, prediction_date, dates, all_data, all_data, all_test_evaluations = perform_training(
        ticker_input, df, ml_algoritms)

    stock_files = list(all_files.keys())
    print(all_prediction_data)

    # Trend analysis
    val_latest = all_prediction_data[-1][1]
    val_prev = all_prediction_data[-2][1]
    trend = "Neutral"
    diff = val_prev - val_latest
    if diff < 5:
        trend = "High Buying Time"
    else:
        trend = "Low Buying Time"
    diff = -diff

    user_phone = session["userphone"]

    today_str = wdate.date.today().strftime('%Y-%m-%d')

    whatsapp_text = (
            f"📈 Stock Alert for {ticker_input}\n"
            f"• Date: {today_str}\n"
            f"• Latest Predicted Close: {val_latest:.2f}\n"
            f"• Signal: {trend}\n"
            f"• Change: {diff:.2f}"
        )
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
    # chat_id = get_telegram_chat_id(bot_token)
    # send_telegram_message(chat_id, whatsapp_text, bot_token)
    response = await send_async_telegram_message(user_phone, whatsapp_text)
    print(f"\nTelegram API Response: {response}")

    val1=Processor.accuracy_score("Original")
    val2=Processor.accuracy_score("ML")
    val10=Processor.accuracy_score("ML")
    val11=Processor.accuracy_score("ML")

    if 'arima'   not in session: session['arima']   = 0
    if 'cnnlstm' not in session: session['cnnlstm'] = 0
    if 'lstm'    not in session: session['lstm']    = 0

    session['arima'] = val2 if ml_algoritms[0] == "arima" else session['arima'] 
    session['cnnlstm'] = val2 if ml_algoritms[0] == "cnnlstm" else session['cnnlstm']
    session['lstm'] = val2 if ml_algoritms[0] == "lstm" else session['lstm']

    return render_template(
        'indexhome.html',
        all_test_evaluations=all_test_evaluations,
        show_results="true",
        stocklen=len(stock_files),
        stock_files=stock_files,
        len2=len(all_prediction_data),
        all_prediction_data=all_prediction_data,
        ml_algoritms=ml_algoritms[0],
        prediction_date=prediction_date,
        dates=dates,
        all_data=all_data,
        len=len(all_data),
        val1=val1,
        val2 =val2,
        val10 =val10,
        val11 =val11,
        trend=trend,
        pre=Processor.accuracy_score("ML"),
        recal=Processor.accuracy_score("ML"),
        f1=Processor.accuracy_score("ML"),
        diff=diff
    )


@app.route('/')
def index():       
    return render_template('index.html')

@app.route('/index')
def indexnew():    
    return render_template('index.html')

@app.route('/register')
def register():    
    return render_template('register.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/technical')
def technical():
    return render_template('technical.html')



""" REGISTER CODE  """

@app.route('/regdata', methods =  ['GET','POST'])
def regdata():    
    dataval=Processor.dataload()
    if dataval=="true": 
        connection = mysql.connector.connect(host='localhost',database='flaskstockdb',user='root',password='')
        uname = request.args['uname']
        name = request.args['name']
        pswd = request.args['pswd']
        email = request.args['email']
        phone = request.args['phone']
        addr = request.args['addr']
        value = randint(123, 99999)
        uid="User"+str(value)
        print(addr)
            
        cursor = connection.cursor()
        sql_Query = "insert into userdata values('"+uid+"','"+uname+"','"+name+"','"+pswd+"','"+email+"','"+phone+"','"+addr+"')"
            
        cursor.execute(sql_Query)
        connection.commit() 
        connection.close()
        cursor.close()
        msg="Data stored successfully"
        #msg = json.dumps(msg)
        resp = make_response(json.dumps(msg))
        
        print(msg, flush=True)
        #return render_template('register.html',data=msg)
        return resp

def get_soup(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    response = requests.get(url, headers=headers)
    return BeautifulSoup(response.text, 'html.parser')


@app.route('/get_market_data', methods=['POST'])
def get_market_data():
    data_type = request.form.get('data_type')
    
    # Check cache first
    if data_type in cache and time.time() - cache[data_type]['timestamp'] < CACHE_TIMEOUT:
        return jsonify(cache[data_type]['data'])
    
    try:
        if data_type == 'technical':
            result = get_market_technical_analysis()
        elif data_type == 'news':
            result = get_market_news()
        elif data_type == 'indices':
            result = get_market_indices()
        else:
            return jsonify({'error': 'Invalid data type'})
        
        # Update cache
        cache[data_type] = {
            'timestamp': time.time(),
            'data': result
        }
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)})

def get_market_technical_analysis():
    # Get Nifty 50 technical analysis from TradingView
    url = "https://in.tradingview.com/symbols/NSE-NIFTY/technicals/"
    soup = get_soup(url)
    
    technicals = {}
    
    # Get summary
    summary = soup.find('div', {'class': 'summary'})
    if summary:
        technicals['summary'] = summary.get_text(strip=True)
    
    # Get indicators (example - adapt selectors based on actual page)
    indicators = {}
    for row in soup.find_all('div', {'class': 'row-1naww1m'}):
        cells = row.find_all('div', {'class': 'cell-1gxw1a9'})
        if len(cells) >= 3:
            indicator_name = cells[0].get_text(strip=True)
            value = cells[1].get_text(strip=True)
            recommendation = cells[2].get_text(strip=True)
            indicators[indicator_name] = {
                'value': value,
                'recommendation': recommendation
            }
    
    technicals['indicators'] = indicators
    
    # Get moving averages
    moving_averages = {}
    ma_section = soup.find('div', {'class': 'moving-averages'})
    if ma_section:
        for row in ma_section.find_all('tr'):
            cells = row.find_all('td')
            if len(cells) >= 3:
                period = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True)
                type_ = cells[2].get_text(strip=True)
                moving_averages[period] = {
                    'value': value,
                    'type': type_
                }
    
    technicals['moving_averages'] = moving_averages
    
    # Get support/resistance levels (from another source)
    sr_url = "https://www.moneycontrol.com/technical-analysis/nse/nifty/NIFTY"
    sr_soup = get_soup(sr_url)
    
    support_resistance = {}
    sr_table = sr_soup.find('table', {'class': 'mctable1'})
    if sr_table:
        for row in sr_table.find_all('tr'):
            cells = row.find_all('td')
            if len(cells) >= 2:
                level_type = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True)
                support_resistance[level_type] = value
    
    technicals['support_resistance'] = support_resistance
    
    return {
        'market_index': 'Nifty 50',
        'technical_analysis': technicals,
        'sources': [url, sr_url]
    }

def get_market_news():
    news_items = []
    
    # Scrape Moneycontrol market news
    mc_url = "https://www.moneycontrol.com/news/business/markets/"
    mc_soup = get_soup(mc_url)
    
    for item in mc_soup.find_all('li', {'class': 'clearfix'}):
        title = item.find('h2').get_text(strip=True) if item.find('h2') else ''
        link = item.find('a')['href'] if item.find('a') else ''
        time_tag = item.find('span', {'class': 'time'})
        time_text = time_tag.get_text(strip=True) if time_tag else ''
        
        if title and link:
            news_items.append({
                'title': title,
                'link': link,
                'time': time_text,
                'source': 'Moneycontrol'
            })
    
    # Scrape Economic Times market news
    et_url = "https://economictimes.indiatimes.com/markets"
    et_soup = get_soup(et_url)
    
    for item in et_soup.find_all('div', {'class': 'eachStory'}):
        title = item.find('h3').get_text(strip=True) if item.find('h3') else ''
        link = "https://economictimes.indiatimes.com" + item.find('a')['href'] if item.find('a') else ''
        time_text = item.find('time').get_text(strip=True) if item.find('time') else ''
        
        if title and link:
            news_items.append({
                'title': title,
                'link': link,
                'time': time_text,
                'source': 'Economic Times'
            })
    
    # Sort by time (newest first)
    news_items.sort(key=lambda x: x['time'], reverse=True)
    
    return {
        'market_news': news_items[:15],  # Return top 15 news items
        'sources': [mc_url, et_url]
    }

def get_market_indices():
    # Get all major Indian indices data
    url = "https://www.moneycontrol.com/indian-indices/"
    soup = get_soup(url)
    
    indices = []
    
    # Find the indices table
    table = soup.find('table', {'class': 'responsive'})
    if table:
        for row in table.find_all('tr')[1:]:  # Skip header row
            cells = row.find_all('td')
            if len(cells) >= 7:
                name = cells[0].get_text(strip=True)
                last_price = cells[1].get_text(strip=True)
                change = cells[2].get_text(strip=True)
                pct_change = cells[3].get_text(strip=True)
                high = cells[4].get_text(strip=True)
                low = cells[5].get_text(strip=True)
                
                indices.append({
                    'name': name,
                    'last_price': last_price,
                    'change': change,
                    'percent_change': pct_change,
                    'high': high,
                    'low': low
                })
    
    return {
        'market_indices': indices,
        'source': url,
        'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


"""LOGIN CODE """

@app.route('/logdata', methods =  ['GET','POST'])
def logdata():
    dataval=Processor.dataload()
    if dataval=="true": 
        connection=mysql.connector.connect(host='localhost',database='flaskstockdb',user='root',password='')
        lgemail=request.args['email']
        lgpssword=request.args['pswd']
        print(lgemail, flush=True)
        print(lgpssword, flush=True)
        cursor = connection.cursor()
        sq_query="select count(*) as count, Phone from userdata where Email='"+lgemail+"' and Pswd='"+lgpssword+"'"
        cursor.execute(sq_query)
        data = cursor.fetchall()
        print("Query : "+str(sq_query), flush=True)
        rcount = int(data[0][0])
        phone = data[0][1]
        session["userphone"] = phone
        print(rcount, flush=True)
        print(phone, flush=True)
        
        connection.commit() 
        connection.close()
        cursor.close()
        
        if rcount>0:
            msg="Success"
            resp = make_response(json.dumps(msg))
            return resp
        else:
            msg="Failure"
            resp = make_response(json.dumps(msg))
            return resp
        
 


# main driver function
if __name__ == '__main__':
    # run() method of Flask class runs the application
    # on the local development server.
    app.run(debug=True)
