import streamlit as st
import requests

# 1. SETUP & CONFIG
API_URL = "https://final-backend-32h8.onrender.com" # <--- Update this!

st.set_page_config(page_title="RFID Arcade System Demo", layout="wide")

# Initialize login state
if "token" not in st.session_state:
    st.session_state.token = None
if "role" not in st.session_state:
    st.session_state.role = None

# --- SIDEBAR & AUTH ---
with st.sidebar:
    st.title("🕹️ Arcade Control")
    if not st.session_state.token:
        st.subheader("Login to API")
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        if st.button("Authenticate", use_container_width=True):
            # Hit your login route
            res = requests.post(f"{API_URL}/token", data={"username": user, "password": pw})
            if res.status_code == 200:
                data = res.json()
                st.session_state.token = data["access_token"]
                st.success("Connected!")
                st.rerun()
            else:
                st.error("Check credentials or CORS settings")
    else:
        st.success("Logged In")
        if st.button("Logout"):
            st.session_state.token = None
            st.rerun()

# --- MAIN INTERFACE ---
if not st.session_state.token:
    st.warning("Please login to see the dashboard demo.")
    st.info("💡 Tip: Use your 'admin' credentials from the database.")
else:
    # Set headers for all subsequent calls
    headers = {"Authorization": f"Bearer {st.session_state.token}"}

    tab1, tab2, tab3 = st.tabs(["📊 Ops (Punch/Status)", "💳 Management (Recharge)", "⚙️ Admin Settings"])

    with tab1:
        st.header("Machine Operations")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Check Card")
            card_id = st.text_input("Scan Card ID")
            if st.button("Fetch Status"):
                r = requests.get(f"{API_URL}/ops/card-status/{card_id}", headers=headers)
                if r.status_code == 200:
                    c = r.json()
                    st.metric(label="Current Balance", value=f"${c['balance']}")
                    st.write(f"**Owner:** {c['owner']}")
                else:
                    st.error("Card not found in your arcade branch.")

        with col2:
            st.subheader("Simulate Game Punch")
            # Note: Machine ID would usually come from the hardware client
            m_id = st.number_input("Machine ID", value=1)
            if st.button("TAP CARD"):
                # Your punch logic
                payload = {"card_id": card_id}
                r = requests.post(f"{API_URL}/ops/punch", json=payload, headers=headers)
                if r.status_code == 200:
                    st.balloons()
                    st.success(f"Game Started: {r.json()['game']}")
                    st.write(f"Remaining: ${r.json()['remaining_balance']}")
                else:
                    st.error(r.json().get("detail", "Punch Failed"))

    with tab2:
        st.header("Recharge Station")
        r_card = st.text_input("Card to Recharge")
        amount = st.number_input("Amount ($)", min_value=1.0)
        if st.button("Add Funds"):
            # Assuming your recharge endpoint is /ops/recharge
            r = requests.post(f"{API_URL}/ops/recharge", 
                              json={"card_id": r_card, "amount": amount}, 
                              headers=headers)
            if r.status_code == 200:
                st.success("Funds added successfully!")

    with tab3:
        st.header("Admin System Logs")
        st.write("This section would show arcade-wide analytics.")
        if st.button("View Global Transactions"):
            # Call your admin-only history route
            st.info("Call: GET /admin/history")