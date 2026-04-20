# Network Scanner Intelligence System
### “Authorized Network Discovery and Insight System”

NetScan Intelligence is a comprehensive network scanning and analysis tool designed for educational purposes and authorized network assessments. It provides a modular approach to host discovery, port scanning, and service identification, topped with a rule-based AI insight engine that categorizes devices and assesses potential service exposures.

## 🚀 Features
- **Multi-Interface**: CLI, Desktop GUI (CustomTkinter), and Web Application (Flask).
- **Core Scanner**: ICMP Ping and ARP scanning for local networks.
- **Smart Port Analysis**: Identifies services and assesses risk levels (Low/Medium/High).
- **NetScan AI Assistant**: A local knowledge-based assistant for networking research.
- **Context-Aware Explanations**: Explains scanned ports and services using local books/notes.
- **Offline Knowledge Base**: Loads PDFs and Text files locally using TF-IDF for retrieval.
- **Export Formats**: JSON, CSV, and TXT reports.

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.8+
- Scapy (requires Npcap on Windows or root privileges on Linux for ARP scanning)

### Installation
1. Clone the repository or download the source.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
- **CLI**: `python cli/app.py`
- **GUI**: `python gui/app.py`
- **Web App**: `python webapp/app.py`

## 📂 Project Structure
- `scanner/`: Core logic (discovery, scanning, static insights).
- `core/ai/`: NetScan AI Engine (loader, chunker, vectorizer, retriever).
- `data/books/`: Local knowledge base (place your PDFs/TXTs here).
- `cli/`: Command-line interface with AI research menu.
- `gui/`: Desktop application with AI Assistant tab.
- `webapp/`: Flask web application with dashboard and AI research pages.

## ⚖️ Ethical Use Note
This tool is strictly for **authorized educational use only**. Do not use it on networks you do not own or have explicit permission to scan. It does not contain any exploitation or malicious capabilities.

---
**Developer Credits**: Aditya Pande, Uday Sutar, Kushal Thakkar
