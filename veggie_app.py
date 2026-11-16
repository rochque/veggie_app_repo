from datetime import datetime
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

# Page configuration for mobile devices
st.set_page_config(
    page_title="Fresh Veggie Store", page_icon="🥬", layout="centered"
)

# --- TARGETED MINT GREEN & MOBILE-FRIENDLY LIGHT THEME CSS ---
st.markdown(
    """
    <style>
    /* Force absolute light background and dark text across the entire app */
    .stApp {
        background-color: #FFFFFF !important;
        color: #1B5E20 !important;
    }
    
    /* ONLY the order form container gets the rich mint/sage green background */
    [data-testid="stForm"] {
        background-color: #E2ECE9 !important;
        padding: 30px;
        border-radius: 16px;
        border: 2px solid #A5D6A7;
        box-shadow: 0 4px 12px rgba(46, 125, 50, 0.1);
    }
    
    /* Force ALL headers, subheaders, markdown text, and labels to be dark forest green */
    h1, h2, h3, h4, h5, h6, p, label, span, .stMarkdown {
        color: #1B5E20 !important;
    }
    
    /* Force text input boxes and dropdowns to be clean and readable */
    input, textarea, select {
        background-color: #FFFFFF !important;
        color: #1B5E20 !important;
    }
    
    /* Success and Info boxes */
    .stAlert {
        background-color: #C8E6C9 !important;
        color: #1B5E20 !important;
        border: 1px solid #81C784;
    }
    
    /* Primary buttons styling */
    div.stButton > button:first-child {
        background-color: #2E7D32 !important;
        color: white !important;
        border-radius: 8px;
        font-weight: bold;
        border: none;
        padding: 0.5rem 1rem;
    }
    div.stButton > button:first-child:hover {
        background-color: #1B5E20 !important;
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize Google Sheets Connection
conn = st.connection("gsheets", type=GSheetsConnection)
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1ydyVzTd2OP8pcj9vnjhAe6CWCw-ZR8y-D3EcotkG1D0/edit"
WORKSHEET_NAME = "Veggie_app_order"

# Initialize session state for multi-step order flow
if "step" not in st.session_state:
  st.session_state.step = "form"
if "order_data" not in st.session_state:
  st.session_state.order_data = {}


def save_order_to_gsheets(
    name, phone, address, delivery_location, order_details, total
):
  # Matching exact column order in your Google Sheet
  new_order = pd.DataFrame([{
      "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
      "Name": name,
      "Phone": phone,
      "Address": address,
      "Order": order_details,
      "Total": f"₱{total:.2f}",
      "Delivery Hub": delivery_location,
  }])

  try:
    # Read existing sheet data
    existing_data = conn.read(
        spreadsheet=SPREADSHEET_URL, worksheet=WORKSHEET_NAME, usecols=list(range(7))
    )
    existing_data = existing_data.dropna(how="all")

    # Append new order
    updated_df = pd.concat([existing_data, new_order], ignore_index=True)

    # Write back to Google Sheet
    conn.update(
        spreadsheet=SPREADSHEET_URL, worksheet=WORKSHEET_NAME, data=updated_df
    )
    return True
  except Exception as e:
    st.error(f"Error saving to Google Sheet: {e}")
    return False


# --- UI DESIGN ---
st.title("🥬 Fresh Farm Veggies")
st.write(
    "Direct from farm to your doorstep. No account or email login required!"
)

# Vegetable menu with prices (₱/kg) and verified image links
menu = {
    "Tomatoes": {
        "price": 120.00,
        "img": "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=200",
    },
    "Potatoes": {
        "price": 90.00,
        "img": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=200",
    },
    "Carrots": {
        "price": 100.00,
        "img": "https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=200",
    },
    "Onions": {
        "price": 150.00,
        "img": "https://images.unsplash.com/photo-1508747703725-719777637510?w=200",
    },
    "Cabbage": {
        "price": 80.00,
        "img": "https://images.unsplash.com/photo-1550989460-0adf9ea622e2?w=200",
    },
}

# --- STEP 1: ORDER FORM ---
if st.session_state.step == "form":
  with st.form("vegetable_order_form"):
    st.subheader("1. Your Delivery Details")
    name = st.text_input("Full Name")
    phone = st.text_input("Phone Number / GCash")
    address = st.text_area(
        "Detailed Delivery Address / Landmark (e.g. Purok, Barangay)"
    )

    st.subheader("2. Delivery Schedule & Hub")
    delivery_location = st.selectbox(
        "Select Delivery Route / Location:",
        [
            "Monday - Musuan, Dologon, Maramag, Bukidnon",
            "Wednesday - Malaybalay City, Bukidnon",
            "Friday - Cagayan de Oro City",
        ],
    )

    st.subheader("3. Select Quantities (kg)")
    quantities = {}

    for veg, details in menu.items():
      cols = st.columns([1, 2])
      with cols[0]:
        st.image(details["img"], width=90)
      with cols[1]:
        quantities[veg] = st.number_input(
            f"{veg} (₱{details['price']:.2f}/kg)",
            min_value=0.0,
            max_value=20.0,
            step=0.5,
            key=veg,
        )
      st.markdown("---")

    review_button = st.form_submit_button("Review Order")

    if review_button:
      if not name or not phone or not address:
        st.error(
            "Please fill in your name, phone number, and detailed"
            " address/landmark."
        )
      else:
        order_items = []
        total = 0
        for veg, qty in quantities.items():
          if qty > 0:
            cost = qty * menu[veg]["price"]
            order_items.append(f"{veg}: {qty}kg")
            total += cost

        if len(order_items) == 0:
          st.warning("Please select at least one vegetable.")
        else:
          st.session_state.order_data = {
              "name": name,
              "phone": phone,
              "address": address,
              "delivery_location": delivery_location,
              "order_summary": ", ".join(order_items),
              "total": total,
          }
          st.session_state.step = "confirm"
          st.rerun()

# --- STEP 2: CONFIRMATION SCREEN ---
elif st.session_state.step == "confirm":
  st.subheader("📋 Please Review Your Order")
  data = st.session_state.order_data

  st.info(
      f"**Name:** {data['name']}\n\n"
      f"**Phone:** {data['phone']}\n\n"
      f"**Delivery Address:** {data['address']}\n\n"
      f"**Scheduled Delivery:** {data['delivery_location']}\n\n"
      f"**Order Summary:** {data['order_summary']}\n\n"
      f"**Total Amount:** ₱{data['total']:.2f}"
  )

  col1, col2 = st.columns(2)

  with col1:
    if st.button("✅ Confirm & Place Order"):
      success = save_order_to_gsheets(
          data["name"],
          data["phone"],
          data["address"],
          data["delivery_location"],
          data["order_summary"],
          data["total"],
      )
      if success:
        st.session_state.step = "success"
        st.rerun()

  with col2:
    if st.button("✏️ Edit Order"):
      st.session_state.step = "form"
      st.rerun()

# --- STEP 3: SUCCESS SCREEN ---
elif st.session_state.step == "success":
  st.success("🎉 Thank you! Your order has been confirmed and successfully placed.")
  data = st.session_state.order_data
  st.info(
      f"**Scheduled Delivery:** {data['delivery_location']}\n\n"
      f"**Total:** ₱{data['total']:.2f}"
  )

  if st.button("Place Another Order"):
    st.session_state.step = "form"
    st.session_state.order_data = {}
    st.rerun()

# --- SECURE ADMIN SIDEBAR (HIDDEN FROM PUBLIC) ---
with st.sidebar:
  st.subheader("🔒 Admin Portal")
  admin_pass = st.text_input("Admin Password", type="password")

  # Change 'veggieadmin123' to whatever secure password you prefer
  if admin_pass == "veggieadmin123":
    st.success("Access Granted")
    if st.checkbox("View Confirmed Orders"):
      st.subheader("Live Google Sheet Orders")
      try:
        orders_df = conn.read(
            spreadsheet=SPREADSHEET_URL, worksheet=WORKSHEET_NAME, usecols=list(range(7))
        )
        st.dataframe(orders_df.dropna(how="all"))
      except Exception as e:
        st.info("Connecting to Google Sheet...")
  elif admin_pass != "":
    st.error("Incorrect Password")