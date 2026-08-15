"""
🌈 NEON DINER — the craziest cafe website ever made 🌈
Run with:  streamlit run cafe_app.py
"""

import json
import random
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------------
# DATA LAYER  (same spirit as the original cafe.py, streamlit-ified)
# ------------------------------------------------------------------

DB_FILE = Path("cafe_data.json")

DEFAULT_MENU = [
    {"item no": 1001, "item name": "Radioactive Ramen Burger", "price": 249, "heat": 3, "tag": "chef's chaos"},
    {"item no": 1002, "item name": "Electric Blue Slushie", "price": 99, "heat": 1, "tag": "brain freeze guaranteed"},
    {"item no": 1003, "item name": "Cosmic Cotton Candy Fries", "price": 149, "heat": 1, "tag": "sweet & salty riot"},
    {"item no": 1004, "item name": "Neon Nacho Volcano", "price": 199, "heat": 4, "tag": "erupts on arrival"},
    {"item no": 1005, "item name": "Glitter Ghost Pepper Wings", "price": 279, "heat": 5, "tag": "sign a waiver"},
    {"item no": 1006, "item name": "Unicorn Milkshake Supreme", "price": 179, "heat": 1, "tag": "tastes like a rainbow"},
    {"item no": 1007, "item name": "Midnight Mystery Mocha", "price": 159, "heat": 2, "tag": "nobody knows what's in it"},
    {"item no": 1008, "item name": "Disco Donut Tower", "price": 229, "heat": 1, "tag": "stacked 5 high"},
]


def load_db():
    if DB_FILE.exists():
        try:
            return json.loads(DB_FILE.read_text())
        except Exception:
            pass
    fresh = {"menu": DEFAULT_MENU, "orders": []}
    DB_FILE.write_text(json.dumps(fresh, indent=2))
    return fresh


def save_db(db):
    DB_FILE.write_text(json.dumps(db, indent=2))


def new_no():
    return random.randint(1000, 9999)


if "db" not in st.session_state:
    st.session_state.db = load_db()
if "cart" not in st.session_state:
    st.session_state.cart = {}  # item_no -> qty
if "admin_ok" not in st.session_state:
    st.session_state.admin_ok = False
if "last_order" not in st.session_state:
    st.session_state.last_order = None

db = st.session_state.db

# ------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------

st.set_page_config(page_title="NEON DINER 🍔⚡", page_icon="🍔", layout="wide")

# ------------------------------------------------------------------
# THE LOOK — Neon Diner design tokens
#   colors: midnight navy bg, hot-pink + cyan + mustard neon, cream ink
#   type: Bungee (display/signage), Poppins (body), Space Mono (receipts)
#   motion: flickering signage, checkerboard drift, floating junk food,
#           card lift, confetti + printer receipt on checkout
# ------------------------------------------------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Poppins:wght@400;600;800&family=Space+Mono:wght@400;700&display=swap');

:root{
  --navy:#161327;
  --navy2:#1f1a3b;
  --pink:#ff2e88;
  --cyan:#00eaff;
  --mustard:#ffd23f;
  --cream:#fff7e6;
  --chrome:#d7d7e0;
}

html, body, [class*="css"]{
  font-family:'Poppins', sans-serif;
}

/* ---------- animated checkerboard diner floor backdrop ---------- */
.stApp{
  background-color:var(--navy);
  background-image:
    linear-gradient(135deg, rgba(255,46,136,0.06) 25%, transparent 25%),
    linear-gradient(225deg, rgba(0,234,255,0.06) 25%, transparent 25%),
    linear-gradient(45deg, rgba(255,46,136,0.06) 25%, transparent 25%),
    linear-gradient(315deg, rgba(0,234,255,0.06) 25%, transparent 25%);
  background-position: 40px 0, 40px 0, 0 0, 0 0;
  background-size: 80px 80px;
  background-repeat: repeat;
  animation: floorDrift 14s linear infinite;
}
@keyframes floorDrift{
  0%{background-position: 40px 0, 40px 0, 0 0, 0 0;}
  100%{background-position: 40px 80px, 40px 80px, 0 80px, 0 80px;}
}

/* ---------- floating junk-food particles ---------- */
.float-layer{position:fixed; inset:0; pointer-events:none; z-index:0; overflow:hidden;}
.float-item{position:absolute; font-size:28px; opacity:0.35; animation: floatUp linear infinite;}
@keyframes floatUp{
  0%{transform:translateY(110vh) rotate(0deg); opacity:0;}
  10%{opacity:0.35;}
  90%{opacity:0.35;}
  100%{transform:translateY(-10vh) rotate(360deg); opacity:0;}
}

/* ---------- neon signage title ---------- */
.neon-title{
  font-family:'Bungee', cursive;
  font-size:clamp(2.6rem, 6vw, 5rem);
  text-align:center;
  color:var(--cream);
  letter-spacing:2px;
  text-shadow:
    0 0 6px var(--pink),
    0 0 18px var(--pink),
    0 0 36px var(--pink),
    0 0 4px var(--cyan);
  animation: flicker 3.2s infinite;
  margin-bottom:0;
}
@keyframes flicker{
  0%, 19%, 21%, 23%, 54%, 56%, 100%{ opacity:1; }
  20%, 22%, 55%{ opacity:0.4; }
}
.neon-sub{
  text-align:center;
  font-family:'Space Mono', monospace;
  color:var(--cyan);
  letter-spacing:4px;
  text-transform:uppercase;
  font-size:0.9rem;
  margin-top:-6px;
}

/* ---------- OPEN sign ---------- */
.open-sign{
  display:inline-block;
  border:3px solid var(--mustard);
  border-radius:10px;
  padding:6px 22px;
  font-family:'Bungee', cursive;
  color:var(--mustard);
  text-shadow:0 0 10px var(--mustard), 0 0 22px var(--mustard);
  box-shadow: 0 0 14px var(--mustard) inset, 0 0 14px var(--mustard);
  animation: pulseGlow 1.6s ease-in-out infinite;
}
@keyframes pulseGlow{
  0%,100%{ filter:brightness(1); }
  50%{ filter:brightness(1.5); }
}

/* ---------- menu cards ---------- */
.diner-card{
  background:linear-gradient(160deg, var(--navy2), #14112a);
  border:2px solid rgba(255,255,255,0.08);
  border-radius:16px;
  padding:18px 18px 14px 18px;
  margin-bottom:14px;
  transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
  position:relative;
}
.diner-card:hover{
  transform: translateY(-6px) rotate(-0.4deg);
  border-color:var(--pink);
  box-shadow: 0 10px 28px rgba(255,46,136,0.35), 0 0 0 1px rgba(0,234,255,0.2);
}
.diner-card h3{
  font-family:'Bungee', cursive;
  color:var(--cream);
  font-size:1.05rem;
  margin:0 0 6px 0;
  line-height:1.25;
}
.diner-tag{
  font-family:'Space Mono', monospace;
  color:var(--cyan);
  font-size:0.75rem;
  text-transform:uppercase;
  letter-spacing:1px;
}
.diner-price{
  font-family:'Space Mono', monospace;
  color:var(--mustard);
  font-size:1.3rem;
  font-weight:700;
  margin-top:8px;
}
.price-tag{
  position:absolute; top:-10px; right:14px;
  background:var(--pink);
  color:var(--cream);
  padding:4px 10px;
  border-radius:999px;
  font-family:'Space Mono', monospace;
  font-size:0.7rem;
  box-shadow:0 0 10px var(--pink);
  transform: rotate(6deg);
}

/* ---------- buttons ---------- */
.stButton>button{
  font-family:'Bungee', cursive !important;
  background: linear-gradient(90deg, var(--pink), #ff5fa8) !important;
  color:var(--cream) !important;
  border:none !important;
  border-radius:10px !important;
  padding:0.55em 1.1em !important;
  letter-spacing:1px;
  box-shadow:0 0 12px rgba(255,46,136,0.55);
  transition: transform .15s ease, box-shadow .15s ease;
}
.stButton>button:hover{
  transform: scale(1.05) translateY(-2px);
  box-shadow:0 0 22px rgba(255,46,136,0.9);
}
.stButton>button:active{ transform: scale(0.97); }

/* ---------- receipt ---------- */
.receipt{
  background:var(--cream);
  color:#1a1a1a;
  font-family:'Space Mono', monospace;
  padding:22px 24px;
  border-radius:4px;
  max-width:420px;
  margin: 10px auto;
  box-shadow: 0 10px 30px rgba(0,0,0,0.45);
  clip-path: polygon(
    0% 2%, 4% 0%, 8% 2%, 12% 0%, 16% 2%, 20% 0%, 24% 2%, 28% 0%, 32% 2%, 36% 0%,
    40% 2%, 44% 0%, 48% 2%, 52% 0%, 56% 2%, 60% 0%, 64% 2%, 68% 0%, 72% 2%, 76% 0%,
    80% 2%, 84% 0%, 88% 2%, 92% 0%, 96% 2%, 100% 0%,
    100% 100%, 0% 100%
  );
}
.receipt hr{ border:none; border-top:1.5px dashed #1a1a1a44; margin:8px 0;}
.receipt .rline{ display:flex; justify-content:space-between; font-size:0.92rem;}

/* sidebar jukebox vibe */
section[data-testid="stSidebar"]{
  background: linear-gradient(180deg, #14112a, #1f1a3b);
  border-right: 2px solid var(--pink);
}
section[data-testid="stSidebar"] * { color: var(--cream) !important; }

/* headings inside app */
h1,h2,h3{ color:var(--cream); }

/* metric styling */
[data-testid="stMetricValue"]{ color:var(--mustard) !important; font-family:'Space Mono', monospace; }
</style>

<div class="float-layer">
  <div class="float-item" style="left:4%;  animation-duration:9s;  animation-delay:0s;">🍟</div>
  <div class="float-item" style="left:14%; animation-duration:12s; animation-delay:1s;">🍔</div>
  <div class="float-item" style="left:24%; animation-duration:8s;  animation-delay:2s;">🥤</div>
  <div class="float-item" style="left:34%; animation-duration:11s; animation-delay:0.5s;">⭐</div>
  <div class="float-item" style="left:46%; animation-duration:10s; animation-delay:3s;">🍩</div>
  <div class="float-item" style="left:58%; animation-duration:13s; animation-delay:1.5s;">✨</div>
  <div class="float-item" style="left:68%; animation-duration:9s;  animation-delay:2.5s;">🌭</div>
  <div class="float-item" style="left:78%; animation-duration:12s; animation-delay:0.8s;">🍿</div>
  <div class="float-item" style="left:88%; animation-duration:10s; animation-delay:1.8s;">🍕</div>
</div>
""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# HERO
# ------------------------------------------------------------------

st.markdown('<div class="neon-title">NEON DINER</div>', unsafe_allow_html=True)
st.markdown('<div class="neon-sub">est. never · powered by chaos</div>', unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center; margin:14px 0 26px 0;'><span class='open-sign'>★ OPEN ★</span></div>",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# NAVIGATION
# ------------------------------------------------------------------

with st.sidebar:
    st.markdown("### 🎛️ JUKEBOX MENU")
    page = st.radio(
        "Go to",
        ["🍔 Menu", "🛒 Cart & Checkout", "🧾 Track My Order", "👨‍🍳 Admin Kitchen"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    cart_count = sum(st.session_state.cart.values())
    st.metric("Items in cart", cart_count)
    st.caption("Every order gets a confetti launch. No exceptions.")

# ------------------------------------------------------------------
# PAGE: MENU
# ------------------------------------------------------------------

if page == "🍔 Menu":
    st.subheader("Tonight's Unhinged Specials")
    menu = [m for m in db["menu"] if "item name" in m]

    if not menu:
        st.info("The kitchen is empty. Visit Admin Kitchen to add something wild.")
    else:
        cols = st.columns(3)
        for i, item in enumerate(menu):
            with cols[i % 3]:
                heat = "🔥" * item.get("heat", 1)
                st.markdown(
                    f"""
                    <div class="diner-card">
                      <div class="price-tag">#{item['item no']}</div>
                      <h3>{item['item name']}</h3>
                      <div class="diner-tag">{item.get('tag','')}</div>
                      <div class="diner-tag">{heat}</div>
                      <div class="diner-price">₹{item['price']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("➕ ADD TO CART", key=f"add_{item['item no']}"):
                    st.session_state.cart[item["item no"]] = (
                        st.session_state.cart.get(item["item no"], 0) + 1
                    )
                    st.toast(f"{item['item name']} tossed into your cart!", icon="🎉")

# ------------------------------------------------------------------
# PAGE: CART & CHECKOUT
# ------------------------------------------------------------------

elif page == "🛒 Cart & Checkout":
    st.subheader("Your Cart")

    if not st.session_state.cart:
        st.info("Cart's empty. Go cause some chaos on the Menu page.")
    else:
        menu_by_no = {m["item no"]: m for m in db["menu"] if "item name" in m}
        total = 0
        to_delete = []

        for item_no, qty in st.session_state.cart.items():
            item = menu_by_no.get(item_no)
            if not item:
                to_delete.append(item_no)
                continue
            c1, c2, c3, c4 = st.columns([4, 2, 2, 1])
            c1.markdown(f"**{item['item name']}**")
            new_qty = c2.number_input(
                "Qty", min_value=0, max_value=20, value=qty, key=f"qty_{item_no}", label_visibility="collapsed"
            )
            line_total = item["price"] * new_qty
            c3.markdown(f"₹{line_total}")
            if c4.button("🗑️", key=f"del_{item_no}"):
                new_qty = 0
            if new_qty == 0:
                to_delete.append(item_no)
            else:
                st.session_state.cart[item_no] = new_qty
                total += line_total

        for item_no in to_delete:
            st.session_state.cart.pop(item_no, None)

        st.markdown("---")
        st.metric("Total due", f"₹{total}")

        customer = st.text_input("Name for the order", placeholder="e.g. Chaos Agent 42")

        if st.button("🚀 BLAST OFF — PLACE ORDER", disabled=(total == 0 or not customer)):
            order = {
                "order no": new_no(),
                "customer": customer,
                "order": [
                    {
                        "item name": menu_by_no[i]["item name"],
                        "price": menu_by_no[i]["price"],
                        "quantity": q,
                    }
                    for i, q in st.session_state.cart.items()
                    if i in menu_by_no
                ],
            }
            db["orders"].append(order)
            save_db(db)
            st.session_state.last_order = order
            st.session_state.cart = {}

            # confetti blast
            components.html(
                """
                <canvas id="c" style="position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:9999;"></canvas>
                <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js"></script>
                <script>
                  var myCanvas = document.getElementById('c');
                  var jsConfetti = confetti.create(myCanvas, {resize:true, useWorker:true});
                  jsConfetti({particleCount:180, spread:100, origin:{y:0.4},
                    colors:['#ff2e88','#00eaff','#ffd23f','#fff7e6']});
                  setTimeout(function(){
                    jsConfetti({particleCount:120, spread:140, origin:{y:0.6}});
                  }, 350);
                </script>
                """,
                height=0,
            )
            st.balloons()

        if st.session_state.last_order:
            o = st.session_state.last_order
            st.success(f"Order #{o['order no']} placed! Printing your receipt below... 🧾")
            with st.spinner("Receipt printer warming up..."):
                time.sleep(0.6)

            lines = "".join(
                f"<div class='rline'><span>{li['item name']} x{li['quantity']}</span>"
                f"<span>₹{li['price']*li['quantity']}</span></div>"
                for li in o["order"]
            )
            grand_total = sum(li["price"] * li["quantity"] for li in o["order"])
            st.markdown(
                f"""
                <div class="receipt">
                  <div style="text-align:center; font-weight:700;">🍔 NEON DINER 🍔</div>
                  <div style="text-align:center; font-size:0.8rem;">order no: {o['order no']}</div>
                  <hr>
                  <div class="rline"><span>customer</span><span>{o['customer']}</span></div>
                  <hr>
                  {lines}
                  <hr>
                  <div class="rline" style="font-weight:700;"><span>TOTAL</span><span>₹{grand_total}</span></div>
                  <div style="text-align:center; margin-top:10px; font-size:0.75rem;">thanks for the chaos. come again ⚡</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------------
# PAGE: TRACK ORDER
# ------------------------------------------------------------------

elif page == "🧾 Track My Order":
    st.subheader("Look Up a Receipt")
    order_no = st.text_input("Order number", placeholder="e.g. 4821")

    if st.button("🔎 FIND MY ORDER") and order_no:
        match = [o for o in db["orders"] if str(o["order no"]) == order_no.strip()]
        if match:
            o = match[0]
            lines = "".join(
                f"<div class='rline'><span>{li['item name']} x{li['quantity']}</span>"
                f"<span>₹{li['price']*li['quantity']}</span></div>"
                for li in o["order"]
            )
            grand_total = sum(li["price"] * li["quantity"] for li in o["order"])
            st.markdown(
                f"""
                <div class="receipt">
                  <div style="text-align:center; font-weight:700;">🍔 NEON DINER 🍔</div>
                  <div style="text-align:center; font-size:0.8rem;">order no: {o['order no']}</div>
                  <hr>
                  <div class="rline"><span>customer</span><span>{o['customer']}</span></div>
                  <hr>
                  {lines}
                  <hr>
                  <div class="rline" style="font-weight:700;"><span>TOTAL</span><span>₹{grand_total}</span></div>
                </div>
                """,
                unsafe_allow_html=True,   
            )
        else:
            st.error("No order found with that number. Double-check and try again.")

# ------------------------------------------------------------------
# PAGE: ADMIN KITCHEN
# ------------------------------------------------------------------

elif page == "👨‍🍳 Admin Kitchen":
    st.subheader("Kitchen Control Room")

    if not st.session_state.admin_ok:
        pw = st.text_input("Kitchen password", type="password", placeholder="hint: chef123")
        if st.button("Unlock"):
            if pw == "chef123":
                st.session_state.admin_ok = True   
                st.rerun()
            else:
                st.error("Nope. The chef is not impressed.")
    else:
        tab1, tab2, tab3 = st.tabs(["➕ Add Item", "✏️ Edit / Delete", "📜 All Orders"])

        with tab1:
            with st.form("add_item_form", clear_on_submit=True):
                name = st.text_input("Item name")
                price = st.number_input("Price (₹)", min_value=1, step=1)
                heat = st.slider("Chaos level 🔥", 1, 5, 2)
                tag = st.text_input("One-line tag", placeholder="e.g. banned in 3 states")
                submitted = st.form_submit_button("Add to menu")
                if submitted and name:
                    db["menu"].append(
                        {
                            "item name": name,
                            "price": int(price),
                            "item no": new_no(),
                            "heat": heat,
                            "tag": tag,
                        }
                    )
                    save_db(db)
                    st.success(f"Added '{name}' to the menu!")

        with tab2:
            menu = [m for m in db["menu"] if "item name" in m]
            if not menu:
                st.info("Nothing on the menu yet.")
            else:
                labels = {f"#{m['item no']} — {m['item name']}": m for m in menu}
                choice = st.selectbox("Pick an item", list(labels.keys()))
                target = labels[choice]

                new_name = st.text_input("Name", value=target["item name"])
                new_price = st.number_input("Price (₹)", min_value=1, value=int(target["price"]))
                c1, c2 = st.columns(2)
                if c1.button("💾 Save changes"):
                    target["item name"] = new_name
                    target["price"] = int(new_price)
                    save_db(db)
                    st.success("Updated!")
                    st.rerun()
                if c2.button("🗑️ Delete item"):
                    db["menu"] = [m for m in db["menu"] if m.get("item no") != target["item no"]]
                    save_db(db)
                    st.success("Deleted!")
                    st.rerun()

        with tab3:
            if not db["orders"]:
                st.info("No orders placed yet.")
            else:
                for o in reversed(db["orders"]):
                    total = sum(li["price"] * li["quantity"] for li in o["order"])
                    with st.expander(f"Order #{o['order no']} — {o['customer']} — ₹{total}"):
                        for li in o["order"]:
                            st.write(f"- {li['item name']} x{li['quantity']} = ₹{li['price']*li['quantity']}")

        if st.button("🚪 Lock kitchen"):
            st.session_state.admin_ok = False
            st.rerun()