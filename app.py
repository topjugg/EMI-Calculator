import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import math

# Page configuration
st.set_page_config(
    page_title="EMI Calculator Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Static CSS styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .stMetric {
        background-color: #2d3748 !important;
        color: #ffffff !important;
        padding: 1rem !important;
        border-radius: 10px !important;
        border: 1px solid #4a5568 !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3) !important;
    }
    div[data-testid="metric-container"] {
        background-color: #2d3748 !important;
        color: #ffffff !important;
        padding: 1rem !important;
        border-radius: 10px !important;
        border: 1px solid #4a5568 !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3) !important;
    }
    div[data-testid="metric-container"] > div {
        color: #ffffff !important;
    }
    div[data-testid="metric-container"] label {
        color: #e2e8f0 !important;
    }
</style>
""", unsafe_allow_html=True)

# Database functions
def init_database():
    conn = sqlite3.connect('emi_calculator.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emi_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_amount REAL,
            interest_rate REAL,
            tenure_months INTEGER,
            emi REAL,
            total_interest REAL,
            total_payment REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_calculation(loan_amount, interest_rate, tenure_months, emi, total_interest, total_payment):
    conn = sqlite3.connect('emi_calculator.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO emi_history (loan_amount, interest_rate, tenure_months, emi, total_interest, total_payment)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (loan_amount, interest_rate, tenure_months, emi, total_interest, total_payment))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect('emi_calculator.db')
    df = pd.read_sql_query('SELECT * FROM emi_history ORDER BY timestamp DESC', conn)
    conn.close()
    return df

def delete_record(record_id):
    conn = sqlite3.connect('emi_calculator.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM emi_history WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()

# EMI calculation functions
def calculate_emi(principal, annual_rate, tenure_months):
    monthly_rate = annual_rate / (12 * 100)
    if monthly_rate == 0:
        return principal / tenure_months
    
    emi = (principal * monthly_rate * (1 + monthly_rate)**tenure_months) / ((1 + monthly_rate)**tenure_months - 1)
    return emi

def generate_amortization_schedule(principal, annual_rate, tenure_months, emi):
    monthly_rate = annual_rate / (12 * 100)
    schedule = []
    balance = principal
    
    for month in range(1, tenure_months + 1):
        interest_payment = balance * monthly_rate
        principal_payment = emi - interest_payment
        balance -= principal_payment
        
        schedule.append({
            'Month': month,
            'EMI': round(emi, 2),
            'Interest': round(interest_payment, 2),
            'Principal': round(principal_payment, 2),
            'Balance': round(max(0, balance), 2)
        })
    
    return schedule

# Initialize database
init_database()

# Initialize session state for settings
if 'currency' not in st.session_state:
    st.session_state.currency = "£ GBP"

# Currency symbols mapping
currency_symbols = {
    "₹ INR": "₹",
    "$ USD": "$",
    "€ EUR": "€",
    "£ GBP": "£"
}

# Main app
st.markdown('<h1 class="main-header">💰 EMI Calculator Dashboard</h1>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("🎛️ Navigation")
    page = st.selectbox("Choose Section", ["Calculator", "History", "Settings"])
    
    # Show current settings in sidebar
    st.markdown("---")
    st.write(f"💱 Currency: {st.session_state.currency}")

if page == "Calculator":
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📊 Loan Input")
        with st.container():
            loan_amount = st.number_input("💵 Loan Amount", min_value=1000, max_value=10000000, value=500000, step=1000)
            interest_rate = st.number_input("📈 Annual Interest Rate (%)", min_value=0.1, max_value=50.0, value=8.5, step=0.1)
            
            tenure_type = st.selectbox("📅 Tenure Type", ["Years", "Months"])
            if tenure_type == "Years":
                tenure_input = st.number_input("Loan Tenure", min_value=1, max_value=30, value=20)
                tenure_months = tenure_input * 12
            else:
                tenure_months = st.number_input("Loan Tenure (Months)", min_value=1, max_value=360, value=240)
            
            calculate_btn = st.button("🧮 Calculate EMI", use_container_width=True)
    
    with col2:
        st.subheader("📋 Results")
        
        if calculate_btn:
            # Calculate EMI
            emi = calculate_emi(loan_amount, interest_rate, tenure_months)
            total_payment = emi * tenure_months
            total_interest = total_payment - loan_amount
            
            # Save to database
            save_calculation(loan_amount, interest_rate, tenure_months, emi, total_interest, total_payment)
            
            # Display results
            col_a, col_b, col_c = st.columns(3)
            
            # Get currency symbol
            currency_symbol = currency_symbols[st.session_state.currency]
            
            with col_a:
                st.metric("💳 Monthly EMI", f"{currency_symbol}{emi:,.2f}")
            with col_b:
                st.metric("💰 Total Interest", f"{currency_symbol}{total_interest:,.2f}")
            with col_c:
                st.metric("💸 Total Payment", f"{currency_symbol}{total_payment:,.2f}")
            
            # Pie chart
            st.subheader("📊 Payment Breakdown")
            fig_pie = px.pie(
                values=[loan_amount, total_interest],
                names=['Principal', 'Interest'],
                title="Principal vs Interest",
                color_discrete_sequence=['#667eea', '#764ba2']
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
            # Amortization schedule
            st.subheader("📈 Amortization Schedule")
            schedule = generate_amortization_schedule(loan_amount, interest_rate, tenure_months, emi)
            df_schedule = pd.DataFrame(schedule)
            
            # Show first 12 months by default
            st.dataframe(df_schedule.head(12), use_container_width=True)
            
            # Download button for schedule
            csv_schedule = df_schedule.to_csv(index=False)
            st.download_button(
                label="📥 Download Full Schedule",
                data=csv_schedule,
                file_name=f"amortization_schedule_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )

elif page == "History":
    st.subheader("📚 Calculation History")
    
    history_df = get_history()
    
    if not history_df.empty:
        # Get currency symbol for history display
        currency_symbol = currency_symbols[st.session_state.currency]
        
        # Create a copy for display formatting
        display_df = history_df.copy()
        display_df['timestamp'] = pd.to_datetime(display_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
        display_df['loan_amount'] = display_df['loan_amount'].apply(lambda x: f"{currency_symbol}{x:,.2f}")
        display_df['emi'] = display_df['emi'].apply(lambda x: f"{currency_symbol}{x:,.2f}")
        display_df['total_interest'] = display_df['total_interest'].apply(lambda x: f"{currency_symbol}{x:,.2f}")
        display_df['total_payment'] = display_df['total_payment'].apply(lambda x: f"{currency_symbol}{x:,.2f}")
        
        # Display table
        st.dataframe(
            display_df[['timestamp', 'loan_amount', 'interest_rate', 'tenure_months', 'emi', 'total_interest', 'total_payment']],
            use_container_width=True
        )
        
        # Export option - use original data without formatting
        csv_history = history_df.to_csv(index=False)
        st.download_button(
            label="📤 Export History to CSV",
            data=csv_history,
            file_name=f"emi_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        # Delete records
        st.subheader("🗑️ Delete Records")
        record_to_delete = st.selectbox("Select Record ID to Delete", display_df['id'].tolist())
        if st.button("Delete Selected Record", type="secondary"):
            delete_record(record_to_delete)
            st.success("Record deleted successfully!")
            st.rerun()
    else:
        st.info("No calculation history found. Start by calculating some EMIs!")

elif page == "Settings":
    st.subheader("⚙️ Application Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💱 Currency Settings")
        new_currency = st.selectbox(
            "Select Currency", 
            ["₹ INR", "$ USD", "€ EUR", "£ GBP"],
            index=["₹ INR", "$ USD", "€ EUR", "£ GBP"].index(st.session_state.currency)
        )
        
        if st.button("Apply Currency", use_container_width=True):
            st.session_state.currency = new_currency
            st.success(f"Currency changed to {new_currency}")
            st.rerun()
    

    
    st.markdown("---")
    st.subheader("📊 Current Settings")
    st.write(f"**Currency:** {st.session_state.currency}")
    
    if st.button("🔄 Reset to Defaults"):
        st.session_state.currency = "£ GBP"
        st.success("Settings reset to defaults!")
        st.rerun()

