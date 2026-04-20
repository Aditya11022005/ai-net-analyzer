import sys
import os

# Add parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, render_template, request, jsonify, redirect, url_for
from main import run_network_scan, ai_assistant
from scanner.reporter import save_report
import json

app = Flask(__name__)

# Global variable to store last scan results (in-memory for demo)
last_results = []

@app.route('/')
def dashboard():
    # Summaries for dashboard cards
    alive_count = len(last_results)
    high_risk_count = len([r for r in last_results if r['risk_level'] == 'High'])
    
    # Port & Vendor distribution for Chart.js
    port_counts = {}
    vendor_counts = {}
    new_hosts = 0
    for res in last_results:
        # Vendor stats
        v = res.get('vendor', 'Unknown')
        vendor_counts[v] = vendor_counts.get(v, 0) + 1
        
        # New host stats
        if res.get('change_flag') == 'New':
            new_hosts += 1

        for p in res['ports']:
            port_counts[p['port']] = port_counts.get(p['port'], 0) + 1
    
    return render_template('dashboard.html', 
                           results=last_results, 
                           alive_count=alive_count, 
                           high_risk=high_risk_count,
                           new_hosts=new_hosts,
                           port_counts=json.dumps(port_counts),
                           vendor_counts=json.dumps(vendor_counts),
                           suggestions=["What is an IP address?", "What are common ports?", "How does a firewall work?"])

@app.route('/report/pdf')
def generate_pdf_report():
    # Since reportlab failed, we'll provide a 'Print-Friendly' HTML version
    return render_template('pdf_report.html', results=last_results)

@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    query = request.form.get('query')
    if not query:
        return redirect(url_for('dashboard'))
    answer = ai_assistant.ask(query)
    return render_template('ai_research.html', answer=answer)

@app.route('/explain/<ip>')
def explain(ip):
    host = next((h for h in last_results if h['ip'] == ip), None)
    if not host:
        return "Host not found", 404
    return render_template('explanation.html', host=host)

@app.route('/scan', methods=['POST'])
def scan():
    global last_results
    target = request.form.get('target')
    mode = request.form.get('mode', 'common')
    
    if not target:
        return redirect(url_for('dashboard'))
    
    last_results = run_network_scan(target, mode)
    return redirect(url_for('dashboard'))

@app.route('/export/<fmt>')
def export(fmt):
    if not last_results:
        return "No results to export", 400
    path = save_report(last_results, fmt, "web_report")
    return jsonify({"status": "success", "path": path})

if __name__ == "__main__":
    print("\n" + "="*50)
    print("  NETSCAN INTELLIGENCE WEB DASHBOARD")
    print(f"  Access here: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)
