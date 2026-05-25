import streamlit as st
from FSM import CoffeeFSM

# Konfigurasi Halaman Streamlit
st.set_page_config(page_title="Logic Coffee", page_icon="☕", layout="centered")

# --- Inisialisasi Session State ---
# Agar data percakapan dan status mesin (FSM) tidak hilang saat halamaan direfresh
if "fsm" not in st.session_state:
    st.session_state.fsm = CoffeeFSM()
    # Panggil step pertama kali untuk memicu pesan sapaan awal (State IDLE -> ORDERING)
    st.session_state.fsm.step() 
    
if "messages" not in st.session_state:
    # Masukkan pesan sapaan awal bot ke dalam riwayat obrolan
    initial_response = st.session_state.fsm.get_response()
    st.session_state.messages = [{"role": "assistant", "content": initial_response}]

# --- Tampilan Sidebar (Keranjang Belanja) ---
with st.sidebar:
    st.title("🛒 Keranjang Anda")
    cart = st.session_state.fsm.cart
    
    if not cart:
        st.info("Keranjang masih kosong.")
    else:
        for item in cart:
            subtotal = item['qty'] * item['price']
            st.write(f"{item['emoji']} **{item['item'].capitalize()}**")
            st.write(f"{item['qty']} x Rp {item['price']:,} = **Rp {subtotal:,}**")
            st.write("---")
            
        total_harga = st.session_state.fsm.calculate_total()
        st.success(f"**Total Pembayaran: Rp {total_harga:,}**")

# --- Tampilan Utama Chatbot ---
st.title("☕ Chatbot Logic Coffee")
st.caption("Pesan kopi favoritmu dengan mengetikkan pesanan di bawah ini.")

# Tampilkan riwayat percakapan
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- Input Pengguna ---
if prompt := st.chat_input("Ketik pesanan Anda (contoh: pesan 2 latte dan 1 teh)..."):
    
    # 1. Tampilkan pesan pengguna di UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Masukkan input pengguna ke dalam sistem FSM
    st.session_state.fsm.step(prompt)
    bot_response = st.session_state.fsm.get_response()

    # 3. Tampilkan balasan bot di UI
    st.session_state.messages.append({"role": "assistant", "content": bot_response})
    with st.chat_message("assistant"):
        st.markdown(bot_response)
        
    # 4. Refresh halaman secara otomatis agar Sidebar (Keranjang) langsung terupdate
    st.rerun()