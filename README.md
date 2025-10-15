# Stock Prediction and Analysis Flask Application

This Flask application provides stock prediction using various machine learning models (ARIMA, LSTM, CNN-LSTM) and integrates with external APIs for fetching real-time stock data, market news, technical analysis, and sending notifications via Telegram and WhatsApp.

## Features

- **Stock Prediction:** Predict stock prices using ARIMA, LSTM, and CNN-LSTM models.
- **Real-time Data:** Fetch stock data from Alpha Vantage.
- **Market Analysis:** Get technical analysis, market news, and indices data by scraping various financial websites.
- **Notifications:** Send stock alerts via Telegram and WhatsApp.
- **User Authentication:** Register and login functionality for users.

## Setup Instructions



### 2. Create a Virtual Environment and Install Dependencies

It is highly recommended to use a virtual environment to manage dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows: `venv\Scripts\activate`
pip install -r req.txt
pip install -r vnrequirements.txt
```

### 3. Database Setup

This application uses a MySQL database.

- **Create Database:** Create a MySQL database named `flaskstockdb`.
- **Import Schema:** Import the `flaskstockdb.sql` file into your newly created database.

### 4. API Key Configuration

This application uses several external APIs. You **must** configure these API keys as environment variables.

- **Alpha Vantage API:**
    - Get an API key from [Alpha Vantage](https://www.alphavantage.co/).
    - Set the environment variable:
        `ALPHA_VANTAGE_API_KEY=YOUR_ALPHA_VANTAGE_API_KEY`

- **Telegram API (for Telethon):**
    - Create a Telegram app to get `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org/).
    - Set the environment variables:
        `TELEGRAM_API_ID=YOUR_TELEGRAM_API_ID`
        `TELEGRAM_API_HASH=YOUR_TELEGRAM_API_HASH`

- **Telegram Bot API (for `send_telegram_message`):**
    - Create a new bot with BotFather on Telegram to get a bot token.
    - Set the environment variable:
        `TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN`

- **RapBooster API (for WhatsApp messages):**
    - Obtain an API key from [RapBooster](https://rapbooster.com/).
    - Set the environment variable:
        `RAPBOOSTER_API_KEY=YOUR_RAPBOOSTER_API_KEY`

- **Flask Secret Key:**
    - Set a strong secret key for Flask sessions:
        `FLASK_SECRET_KEY=YOUR_FLASK_SECRET_KEY`

**How to set environment variables:**

**On Linux/macOS:**

```bash
export ALPHA_VANTAGE_API_KEY="YOUR_ALPHA_VANTAGE_API_KEY"
export TELEGRAM_API_ID="YOUR_TELEGRAM_API_ID"
export TELEGRAM_API_HASH="YOUR_TELEGRAM_API_HASH"
export TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
export RAPBOOSTER_API_KEY="YOUR_RAPBOOSTER_API_KEY"
export FLASK_SECRET_KEY="YOUR_FLASK_SECRET_KEY"
```

**On Windows (Command Prompt):**

```cmd
set ALPHA_VANTAGE_API_KEY="YOUR_ALPHA_VANTAGE_API_KEY"
set TELEGRAM_API_ID="YOUR_TELEGRAM_API_ID"
set TELEGRAM_API_HASH="YOUR_TELEGRAM_API_HASH"
set TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
set RAPBOOSTER_API_KEY="YOUR_RAPBOOSTER_API_KEY"
set FLASK_SECRET_KEY="YOUR_FLASK_SECRET_KEY"
```

**On Windows (PowerShell):**

```powershell
$env:ALPHA_VANTAGE_API_KEY="YOUR_ALPHA_VANTAGE_API_KEY"
$env:TELEGRAM_API_ID="YOUR_TELEGRAM_API_ID"
$env:TELEGRAM_API_HASH="YOUR_TELEGRAM_API_HASH"
$env:TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
$env:RAPBOOSTER_API_KEY="YOUR_RAPBOOSTER_API_KEY"
$env:FLASK_SECRET_KEY="YOUR_FLASK_SECRET_KEY"
```

For persistent environment variables, you might add these to your `.bashrc`, `.zshrc`, or system environment variables.

### 5. Running the Application

```bash
python app.py
```

The application will typically run on `http://127.0.0.1:5000/`.

## Project Structure

- `app.py`: Main Flask application file containing routes, API integrations, and ML model calls.
- `train_models.py`: Contains functions for training and predicting with different ML models.
- `utils.py`: Utility functions for data handling.
- `metrics.py`: Functions for evaluating model performance.
- `individual_stocks_5yr/`: Directory to store downloaded stock data CSVs.
- `static/`: Contains static files like CSS, JavaScript, images, etc.
- `templates/`: Contains HTML templates for the web interface.
- `flaskstockdb.sql`: SQL dump for the MySQL database schema.
- `req.txt`, `vnrequirements.txt`: Python dependency lists.
- `.env.example`: (Optional, but recommended) A template file for environment variables to guide users.

## Important Notes

- **Security:** Ensure your API keys are kept secure and never committed directly to your repository. Use environment variables as instructed.
- **Telethon Session:** The `my_account.session` file is created by Telethon to store your Telegram session. Do not share this file.
- **Data Scraping:** The application scrapes data from various financial websites. Be aware of the terms of service of these websites. Excessive scraping might lead to your IP being blocked.
- **Model Files:** The `.h5` files (e.g., `5PAISA_arima_model.h5`) are trained machine learning models. These are typically generated after training.

## Contribution

Feel free to fork the repository, make improvements, and submit pull requests.