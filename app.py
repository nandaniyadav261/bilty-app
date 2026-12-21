import streamlit as st
import urllib.parse
import json
import os
import io
import textwrap
from datetime import date

from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

st.set_page_config(
    page_title="Kiran Transport - Bilty Updater",
    page_icon="🚚",
    layout="centered",
)

# Force clean Light Mode styling across every Streamlit widget
st.markdown(
    """
    <style>
    /* Root page background & top header */
    .stApp, [data-testid="stHeader"], [data-testid="stAppViewContainer"] {
        background-color: #F4F6F9 !important;
        color: #0F172A !important;
    }
    .block-container {
        max-width: 780px;
        padding-top: 3.5rem !important;
        padding-bottom: 3rem !important;
    }
    /* Crisp white form card */
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #D8DEE9 !important;
        border-radius: 10px !important;
        padding: 1.5rem 1.75rem 1.25rem 1.75rem !important;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05) !important;
    }
    /* Section headings inside form */
    div[data-testid="stForm"] h3 {
        font-size: 0.92rem !important;
        font-weight: 700 !important;
        color: #1E3A5F !important;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        border-bottom: 1.5px solid #E5E9F0;
        padding-bottom: 0.35rem;
        margin-top: 1.1rem !important;
        margin-bottom: 0.75rem !important;
    }
    /* Force dark, clearly readable labels everywhere */
    label,
    div[data-testid="stWidgetLabel"] label,
    div[data-testid="stWidgetLabel"] p,
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        color: #1E293B !important;
    }
    /* Force white background & dark text on ALL inputs, date picker, and dropdowns */
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextInput"] > div > div,
    div[data-testid="stDateInput"] input,
    div[data-testid="stDateInput"] > div > div,
    div[data-testid="stNumberInput"] input,
    div[data-baseweb="input"],
    div[data-baseweb="select"],
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-color: #CBD5E1 !important;
    }
    div[data-testid="stTextInput"] input,
    div[data-testid="stDateInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-baseweb="select"] > div {
        border: 1px solid #CBD5E1 !important;
        border-radius: 6px !important;
    }
    /* Text inside dropdown menus & selected values */
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input,
    div[data-baseweb="popover"] li,
    ul[role="listbox"] li {
        color: #0F172A !important;
        background-color: #FFFFFF !important;
    }
    ul[role="listbox"] li:hover {
        background-color: #EEF2F7 !important;
    }
    /* Placeholder text */
    input::placeholder,
    div[data-baseweb="select"] input::placeholder {
        color: #64748B !important;
        opacity: 1 !important;
    }
    /* Dropdown arrow & calendar icons */
    div[data-baseweb="select"] svg,
    div[data-testid="stDateInput"] svg,
    div[data-testid="stExpander"] svg {
        fill: #334155 !important;
        color: #334155 !important;
    }
    /* Alignment expander card */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 6px !important;
    }
    /* Bold CN / Bilty No. box */
    div[data-testid="stTextInput"] input[aria-label="CN / Bilty No."],
    div[data-testid="stTextInput"] input[aria-label="**CN / Bilty No.**"] {
        font-weight: 800 !important;
        font-size: 1.05rem !important;
        letter-spacing: 0.5px;
        color: #0F172A !important;
        border: 1.8px solid #1E3A5F !important;
    }
    /* Primary submit button */
    div[data-testid="stFormSubmitButton"] button {
        background-color: #1E3A5F !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 6px !important;
        padding: 0.65rem 1rem !important;
        margin-top: 0.6rem;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background-color: #162C49 !important;
    }
    /* Header card */
    .brand-header {
        background: #FFFFFF;
        border-left: 5px solid #1E3A5F;
        border-top: 1px solid #D8DEE9;
        border-right: 1px solid #D8DEE9;
        border-bottom: 1px solid #D8DEE9;
        border-radius: 8px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 6px rgba(15, 23, 42, 0.04);
    }
    .brand-title {
        font-size: 1.45rem;
        font-weight: 800;
        color: #0F172A;
        margin: 0;
        line-height: 1.2;
    }
    .brand-sub {
        font-size: 0.88rem;
        color: #475569;
        margin: 0.25rem 0 0 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

HISTORY_FILE = "field_history.json"

# Matched to your folder filenames (.png) & image colors
TEMPLATES = {
    "LORRY COPY (Blue)": {
        "file": "lorry copy.png",
        "ink": colors.HexColor("#001A70"),
    },
    "CONSIGNER COPY (Green)": {
        "file": "consigner copy.png",
        "ink": colors.HexColor("#004D1A"),
    },
    "CONSIGNEE COPY (Pink)": {
        "file": "consignee copy.png",
        "ink": colors.HexColor("#8A0045"),
    },
}

DEFAULT_HISTORY = {
    "from_loc": ["ATUL"],
    "to_loc": ["KOLKATA"],
    "consignor": ["ATUL LTD ADH DOMESTIC BSR"],
    "consignor_gstin": ["24AABCA2390M1ZP"],
    "consignee": ["ATUL LTD-KOLKATA"],
    "consignee_gstin": ["19AABCA2390M1ZG"],
    "packing_method": ["BOXES"],
    "description": ["LAPOX HARDENER * POLYGRIP"],
    "packages": ["1107"],
    "actual_weight": ["18.000"],
    "charged_weight": ["18.000"],
    "rate": [],
    "freight_rs": [],
    "freight_p": ["00"],
    "truck_no": ["NL01AE4676"],
    "private_mark": [],
    "invoice_no": [],
    "invoice_val": [],
    "eway_bill": [],
    "whatsapp_no": [],
    "recipient_email": [],
}


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    merged = {k: list(v) for k, v in DEFAULT_HISTORY.items()}
                    for k, v in data.items():
                        if isinstance(v, list):
                            merged[k] = [x for x in v if str(x).strip()]
                    return merged
        except (json.JSONDecodeError, OSError):
            pass
    return {k: list(v) for k, v in DEFAULT_HISTORY.items()}


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def add_to_history(history, key, value):
    val = (value or "").strip()
    if not val:
        return
    if key not in history:
        history[key] = []
    if val in history[key]:
        history[key].remove(val)
    history[key].insert(0, val)


def field_with_history(label, key, history, placeholder="", container=st):
    """Single combo box: click the downward arrow for past entries, or type a new value."""
    options = [str(x).strip() for x in history.get(key, []) if str(x).strip()]
    val = container.selectbox(
        label,
        options=options,
        index=None,
        placeholder=placeholder,
        accept_new_options=True,
        key=f"cb_{key}",
    )
    return (val or "").strip()


def build_printed_pdf(selected_copies, d, adj_x=0, adj_y=0):
    """Draws the entered details directly onto the exact uploaded Bilty copy image(s)."""
    buf = io.BytesIO()
    c = None

    for copy_name in selected_copies:
        info = TEMPLATES[copy_name]
        img_path = info["file"]
        ink = info["ink"]

        if not os.path.exists(img_path):
            raise FileNotFoundError(f"Missing template image: {img_path}")

        img = Image.open(img_path)
        iw, ih = img.size

        # Scale page to standard A4 width (595 pt) keeping exact image aspect ratio
        pw = 595.0
        ph = pw * (ih / iw)

        if c is None:
            c = canvas.Canvas(buf, pagesize=(pw, ph))
        else:
            c.setPageSize((pw, ph))

        # Place the exact original blank template as full-page background
        c.drawImage(ImageReader(img), 0, 0, width=pw, height=ph)

        def draw_field(x_pct, y_pct, text, font="Helvetica-Bold", size=9.5, align="left", max_w_pct=0.45, wrap_chars=None):
            """Draws text inside a box, shrinking font or wrapping lines so it fits."""
            if not text:
                return
            text_str = str(text).strip()
            x = pw * x_pct + adj_x
            y = ph * y_pct + adj_y
            max_w = pw * max_w_pct
            c.setFillColor(ink)

            if wrap_chars:
                lines = textwrap.wrap(text_str, width=wrap_chars)[:2]
                c.setFont(font, size)
                for idx, line in enumerate(lines):
                    ly = y - (idx * (size + 2))
                    if align == "center":
                        c.drawCentredString(x, ly, line)
                    elif align == "right":
                        c.drawRightString(x, ly, line)
                    else:
                        c.drawString(x, ly, line)
            else:
                cur_size = size
                while cur_size > 6 and c.stringWidth(text_str, font, cur_size) > max_w:
                    cur_size -= 0.5
                c.setFont(font, cur_size)
                if align == "center":
                    c.drawCentredString(x, y, text_str)
                elif align == "right":
                    c.drawRightString(x, y, text_str)
                else:
                    c.drawString(x, y, text_str)

        # --- Top-right CN Box ---
        draw_field(0.848, 0.946, d["cn_no"], font="Helvetica-Bold", size=11, max_w_pct=0.13)
        draw_field(0.848, 0.925, d["cn_date"], font="Helvetica-Bold", size=9.5, max_w_pct=0.13)
        draw_field(0.848, 0.905, d["from_loc"], font="Helvetica-Bold", size=9, max_w_pct=0.13)
        draw_field(0.848, 0.885, d["to_loc"], font="Helvetica-Bold", size=9, max_w_pct=0.13)

        # --- Consignor & Consignee ---
        draw_field(0.035, 0.848, d["consignor"], font="Helvetica-Bold", size=9, wrap_chars=36)
        draw_field(0.145, 0.809, d["consignor_gstin"], font="Helvetica-Bold", size=8.5, max_w_pct=0.33)
        draw_field(0.510, 0.848, d["consignee"], font="Helvetica-Bold", size=9, wrap_chars=36)
        draw_field(0.615, 0.809, d["consignee_gstin"], font="Helvetica-Bold", size=8.5, max_w_pct=0.33)

        # --- Main Goods Table Row ---
        draw_field(0.055, 0.742, d["packages"], font="Helvetica-Bold", size=9, align="center", max_w_pct=0.06)
        draw_field(0.118, 0.742, d["packing_method"], font="Helvetica", size=8, align="center", max_w_pct=0.06)
        draw_field(0.165, 0.742, d["description"], font="Helvetica-Bold", size=9, wrap_chars=36)
        draw_field(0.595, 0.742, d["actual_weight"], font="Helvetica-Bold", size=8.5, align="center", max_w_pct=0.06)
        draw_field(0.655, 0.742, d["charged_weight"], font="Helvetica-Bold", size=8.5, align="center", max_w_pct=0.06)
        draw_field(0.728, 0.742, d["rate"], font="Helvetica", size=8.5, align="center", max_w_pct=0.06)
        draw_field(0.815, 0.742, d["freight_rs"], font="Helvetica-Bold", size=9, align="right", max_w_pct=0.07)
        draw_field(0.855, 0.742, d["freight_p"], font="Helvetica", size=8.5, align="center", max_w_pct=0.03)
        draw_field(0.935, 0.742, d["payment_mode"], font="Helvetica-Bold", size=7.5, align="center", max_w_pct=0.09)

        # --- Private Mark & Truck No. ---
        draw_field(0.625, 0.654, d["private_mark"], font="Helvetica-Bold", size=8.5, align="center", max_w_pct=0.11)
        draw_field(0.935, 0.678, d["truck_no"], font="Helvetica-Bold", size=8.5, align="center", max_w_pct=0.09)

        # --- Invoice No., Date, Value & E-Way Bill Row ---
        draw_field(0.145, 0.648, d["invoice_no"], font="Helvetica-Bold", size=8.5, max_w_pct=0.20)
        draw_field(0.455, 0.648, d["invoice_date"], font="Helvetica-Bold", size=8.5, max_w_pct=0.12)
        draw_field(0.115, 0.622, d["invoice_val"], font="Helvetica-Bold", size=8.5, max_w_pct=0.15)
        draw_field(0.420, 0.622, d["eway_bill"], font="Helvetica-Bold", size=8.5, max_w_pct=0.22)

        c.showPage()

    c.save()
    buf.seek(0)
    return buf.getvalue()


history = load_history()

# Classic header banner
st.markdown(
    """
    <div class="brand-header">
        <p class="brand-title">🚚 Kiran Transport Pvt. Ltd.</p>
        <p class="brand-sub">Consignment Note (Bilty) Updater &mdash; Click any <strong>&#x25BE;</strong> arrow to pick a saved entry or type a new one</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top controls row
top_l, top_r = st.columns([2, 1])
copy_choice = top_l.selectbox(
    "Copies to Print",
    [
        "All 3 Copies (Blue + Green + Pink PDF)",
        "LORRY COPY (Blue)",
        "CONSIGNER COPY (Green)",
        "CONSIGNEE COPY (Pink)",
    ],
)
with top_r:
    st.write("")
    with st.expander("⚙️ Alignment"):
        adj_x = st.number_input("Shift X", value=0, step=2)
        adj_y = st.number_input("Shift Y", value=0, step=2)

with st.form("bilty_form"):
    st.subheader("1. Basic Bilty Details")
    col1, col2 = st.columns(2)
    cn_no = col1.text_input("CN / Bilty No.", value="", placeholder="e.g. VPI-09188")
    cn_date = col2.date_input("Date", value=date.today())
    from_loc = field_with_history("From", "from_loc", history, "Select or type city", col1)
    to_loc = field_with_history("To", "to_loc", history, "Select or type city", col2)

    st.subheader("2. Consignor & Consignee")
    c_l, c_r = st.columns(2)
    consignor = field_with_history("Consignor", "consignor", history, "Select or type consignor", c_l)
    consignor_gstin = field_with_history("Consignor GSTIN", "consignor_gstin", history, "Enter GSTIN", c_l)
    consignee = field_with_history("Consignee", "consignee", history, "Select or type consignee", c_r)
    consignee_gstin = field_with_history("Consignee GSTIN", "consignee_gstin", history, "Enter GSTIN", c_r)

    st.subheader("3. Goods & Freight")
    g1, g2, g3 = st.columns([1, 1.1, 2.9])
    packages = field_with_history("No. of Declared", "packages", history, "e.g. 1107", g1)
    packing_method = field_with_history("Packing Method", "packing_method", history, "e.g. BOXES", g2)
    description = field_with_history("Description of Goods", "description", history, "Select or type goods", g3)

    f1, f2, f3, f4 = st.columns(4)
    actual_weight = field_with_history("Actual Wt.", "actual_weight", history, "18.000", f1)
    charged_weight = field_with_history("Charged Wt.", "charged_weight", history, "18.000", f2)
    rate = field_with_history("Rate", "rate", history, "Rate", f3)
    payment_mode = f4.selectbox("Payment Mode", ["TO BE BILLED", "PAID", "TO PAY"])

    a1, a2, a3, a4 = st.columns(4)
    freight_rs = field_with_history("Freight (Rs.)", "freight_rs", history, "Amount", a1)
    freight_p = field_with_history("Freight (P.)", "freight_p", history, "00", a2)
    truck_no = field_with_history("Truck No.", "truck_no", history, "e.g. NL01AE4676", a3)
    private_mark = field_with_history("Private Mark", "private_mark", history, "Mark", a4)

    st.subheader("4. Invoice & E-Way Bill")
    i1, i2 = st.columns(2)
    invoice_no = field_with_history("Invoice No.", "invoice_no", history, "e.g. 261574558", i1)
    invoice_date = i2.date_input("Invoice Date", value=date.today())
    invoice_val = field_with_history("Value (Rs.)", "invoice_val", history, "e.g. 4246649", i1)
    eway_bill = field_with_history("E-Way Bill No.", "eway_bill", history, "e.g. 682239724032", i2)

    st.subheader("5. Share Details (Optional)")
    s1, s2 = st.columns(2)
    whatsapp_no = field_with_history("WhatsApp Number", "whatsapp_no", history, "10-digit number", s1)
    recipient_email = field_with_history("Email Address", "recipient_email", history, "e.g. ktplcontact@gmail.com", s2)

    submitted = st.form_submit_button("Save, Generate Printable PDF & Share", use_container_width=True)

if submitted:
    cn_clean = cn_no.strip()
    if not cn_clean:
        st.warning("Please enter a **CN / Bilty No.** first.")
    else:
        for key, val in [
            ("from_loc", from_loc),
            ("to_loc", to_loc),
            ("consignor", consignor),
            ("consignor_gstin", consignor_gstin),
            ("consignee", consignee),
            ("consignee_gstin", consignee_gstin),
            ("packing_method", packing_method),
            ("description", description),
            ("packages", packages),
            ("actual_weight", actual_weight),
            ("charged_weight", charged_weight),
            ("rate", rate),
            ("freight_rs", freight_rs),
            ("freight_p", freight_p),
            ("truck_no", truck_no),
            ("private_mark", private_mark),
            ("invoice_no", invoice_no),
            ("invoice_val", invoice_val),
            ("eway_bill", eway_bill),
            ("whatsapp_no", whatsapp_no),
            ("recipient_email", recipient_email),
        ]:
            add_to_history(history, key, val)
        save_history(history)

        selected_list = list(TEMPLATES.keys()) if copy_choice.startswith("All 3") else [copy_choice]

        try:
            pdf_data = build_printed_pdf(
                selected_list,
                {
                    "cn_no": cn_clean,
                    "cn_date": cn_date.strftime("%d-%m-%Y"),
                    "from_loc": from_loc,
                    "to_loc": to_loc,
                    "consignor": consignor,
                    "consignor_gstin": consignor_gstin,
                    "consignee": consignee,
                    "consignee_gstin": consignee_gstin,
                    "packages": packages,
                    "packing_method": packing_method,
                    "description": description,
                    "actual_weight": actual_weight,
                    "charged_weight": charged_weight,
                    "rate": rate,
                    "freight_rs": freight_rs,
                    "freight_p": freight_p,
                    "payment_mode": payment_mode,
                    "truck_no": truck_no,
                    "private_mark": private_mark,
                    "invoice_no": invoice_no,
                    "invoice_date": invoice_date.strftime("%d-%m-%Y"),
                    "invoice_val": invoice_val,
                    "eway_bill": eway_bill,
                },
                adj_x=adj_x,
                adj_y=adj_y,
            )

            message = (
                f"*CONSIGNMENT NOTE UPDATE*\n"
                f"Kiran Transport Pvt. Ltd.\n"
                f"--------------------------\n"
                f"*CN No: {cn_clean}*\n"
                f"*Date:* {cn_date.strftime('%d-%m-%Y')}\n"
                f"*Route:* {from_loc} → {to_loc}\n"
                f"*Truck No:* {truck_no}\n"
                f"*Consignor:* {consignor}\n"
                f"*Consignee:* {consignee}\n"
                f"*Goods:* {description}\n"
                f"*Packages:* {packages} ({packing_method}) | *Weight:* {actual_weight} / {charged_weight}\n"
                f"*Invoice No:* {invoice_no} (Rs. {invoice_val})\n"
                f"*E-Way Bill:* {eway_bill}\n"
                f"*Payment Mode:* {payment_mode}\n"
            )

            encoded_msg = urllib.parse.quote(message)
            email_subject = urllib.parse.quote(f"Bilty Update: {cn_clean} ({from_loc} to {to_loc})")

            wa_prefix = f"91{whatsapp_no.strip()}" if whatsapp_no.strip() else ""
            wa_url = f"https://wa.me/{wa_prefix}?text={encoded_msg}"
            mail_url = f"mailto:{recipient_email.strip()}?subject={email_subject}&body={encoded_msg}"

            st.success(f"Ready! Generated **{copy_choice}** for CN No: **{cn_clean}**")

            st.download_button(
                label=f"🖨️ Download Printable PDF ({cn_clean}.pdf)",
                data=pdf_data,
                file_name=f"Bilty_{cn_clean}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

            c1, c2 = st.columns(2)
            c1.link_button("📲 Send on WhatsApp", wa_url, use_container_width=True)
            c2.link_button("✉️ Send via Email", mail_url, use_container_width=True)

        except FileNotFoundError as e:
            st.error(f"{e}. Please make sure `lorry copy.png`, `consigner copy.png`, and `consignee copy.png` are inside your `bilty app` folder.")