# bilty-app
# 🚚 Kiran Transport Bilty Updater

A mobile-friendly **Streamlit** web application for generating, downloading, and sharing consignment notes (**Bilty**) as PDFs for **Kiran Transport Pvt. Ltd.**

## ✨ Features

- **Multi-Copy Generation:** Overlay consignment details onto three official templates:
  - `lorry copy.png`
  - `consigner copy.png`
  - `consignee copy.png`
- **Mobile-Responsive UI:** Clean form layout designed to work smoothly on both phones and desktops.
- **Auto-Fill History:** Saves commonly reused fields (CN No., routes, consignor/consignee, GSTIN, private mark) in `field_history.json` for faster entry.
- **Combined PDF Export:** Generates a single multi-page PDF containing all selected copies using `Pillow` and `ReportLab`.
- **Direct Mobile Sharing:** Uses the native **Web Share API** to share the actual `.pdf` file directly to WhatsApp, Email, and other apps from mobile browsers.

## 🛠️ Tech Stack

- **Python**
- **Streamlit** (Web UI & deployment)
- **Pillow (`PIL`)** (Image manipulation & text overlay)
- **ReportLab** (PDF generation)

## 📁 Project Structure

```text
bilty-app/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── lorry copy.png          # Lorry copy template image
├── consigner copy.png      # Consigner copy template image
├── consignee copy.png      # Consignee copy template image
├── field_history.json      # Auto-generated history of recent entries
└── README.md               # Project documentation
