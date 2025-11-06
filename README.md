# APITesting
BDD-style automation tests for Crypto REST API (`public/get-candlestick`) and WebSocket API (`book.{instrument_name}.{depth}`) using Python + Behave.

## Project Structure
APITesting/
├── features/
│   ├── rest/
│   │   └── candlestick.feature
│   ├── websocket/
│   │   └── order_book.feature
│   ├──steps/
│   │   ├── candlestick_steps.py
│   │   ├── order_book_steps.py
│   │   └── common_steps.py
│   └── environment.py
├── lib/
│   ├── rest/
│   │   ├── api_client.py
│   │   └── validators.py
│   ├── websocket/
│   │   ├── websocket_client.py
│   │   ├── message_handlers.py
│   │   └── validators.py
│   ├── config.py
│   └── common_validators.py
├── test_data/
│   ├── rest/
│   │   └── test_data.json
│   └── websocket/
│   │   └── test_data.json
├── utils/
│   ├── logger.py
│   └── helpers.py
├── run_tests.py
├── requirements.txt
├── setup_instruction.txt
├── .gitignore.txt
└── README.md

# Setup Instructions
1. Install dependencies:
   ```bash
   pip install -r requirements.txt

# Test Coverage
REST API: Parameterized tests for valid/invalid parameters, response structure.
WebSocket API: Subscription/unsubscription, data depth validation, error handling.

# Run tests:
REST API tests: behave features/get_candlestick.feature
WebSocket API tests: behave features/book_websocket.feature
All tests: behave

-----------------------------------------------------------------------
# More about how to run test:

Run test by python command:

# run all
python run_tests.py all

# only run the feature of rest
python run_tests.py rest

# only run the feature of websocket
python run_tests.py websocket

# only run the scenarios of specified tags
python run_tests.py rest --tags first

# output format:
python run_tests.py all --format progress

Run test by behave:

#only run specified feature as below candlestick.feature:
behave features/rest/candlestick.feature

# only run the test of 'tags=first'
behave --tags=first features/

# generate report:
behave -f html -o reports/test_report.html