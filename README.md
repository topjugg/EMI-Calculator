# EMI Calculator Dashboard

A modern, responsive EMI (Equated Monthly Installment) calculator built with Python, Streamlit, and SQLite.

## Features

### 🎯 Core Functionality
- **EMI Calculation**: Calculate monthly EMI using the standard formula
- **Amortization Schedule**: Detailed month-by-month payment breakdown
- **Payment Visualization**: Interactive pie chart showing principal vs interest
- **Calculation History**: SQLite database to store and retrieve past calculations

### 🎨 Modern UI/UX
- Clean, responsive dashboard with sidebar navigation
- Gradient color theme with rounded cards and subtle shadows
- Hover effects on buttons and interactive elements
- Mobile-friendly responsive design

### 📊 Data Management
- SQLite database for persistent storage
- Export functionality for CSV downloads
- Delete records from history
- Sortable and searchable history table

### 🔧 Additional Features
- Currency selector (₹, $, €, £)
- Tenure input in years or months
- Real-time calculation results
- Professional styling with custom CSS

## Installation & Setup

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Usage

### Calculate EMI
1. Navigate to the "Calculator" section
2. Enter loan amount, interest rate, and tenure
3. Click "Calculate EMI" to see results
4. View the amortization schedule and payment breakdown chart

### View History
1. Go to the "History" section
2. Browse past calculations
3. Export data as CSV
4. Delete unwanted records

### Settings
- Change currency display
- Toggle between light/dark themes (future enhancement)

## EMI Formula

The application uses the standard EMI formula:

```
EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
```

Where:
- P = Principal loan amount
- r = Monthly interest rate (annual rate / 12 / 100)
- n = Tenure in months

## Database Schema

The SQLite database contains an `emi_history` table with:
- `id`: Primary key
- `loan_amount`: Principal amount
- `interest_rate`: Annual interest rate
- `tenure_months`: Loan tenure in months
- `emi`: Calculated monthly EMI
- `total_interest`: Total interest payable
- `total_payment`: Total amount to be paid
- `timestamp`: Calculation date and time

## Technology Stack

- **Frontend**: Streamlit (UI, charts, tables)
- **Backend**: Python (calculation logic)
- **Database**: SQLite (data persistence)
- **Visualization**: Plotly (interactive charts)
- **Data Processing**: Pandas (CSV export, data manipulation)

## File Structure

```
EMI CALCULATOR/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── README.md          # Project documentation
└── emi_calculator.db  # SQLite database (created automatically)
```

## Future Enhancements

- User authentication system
- Dark/Light mode toggle implementation
- Multiple loan comparison
- Email notifications for payment reminders
- Advanced filtering and search in history
- Loan eligibility calculator
- Integration with banking APIs



