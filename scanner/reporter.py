import json
import csv
import os

def export_to_json(results, filename):
    with open(filename, 'w') as f:
        json.dump(results, f, indent=4)

def export_to_csv(results, filename):
    if not results:
        return
    
    keys = results[0].keys()
    with open(filename, 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(results)

def export_to_txt(results, filename):
    with open(filename, 'w') as f:
        f.write("NetScan Intelligence Network Scanner - Scan Report\n")
        f.write("="*40 + "\n\n")
        for host in results:
            f.write(f"IP: {host['ip']}\n")
            f.write(f"Hostname: {host['hostname']}\n")
            f.write(f"MAC: {host['mac']}\n")
            f.write(f"Status: {host['status']}\n")
            f.write(f"Type: {host['device_type']}\n")
            f.write(f"Risk: {host['risk_level']}\n")
            f.write(f"Insights: {host['insight_summary']}\n")
            f.write(f"Open Ports: {', '.join([str(p['port']) for p in host['ports']])}\n")
            f.write("-" * 20 + "\n")

def save_report(results, format, base_filename):
    if not os.path.exists("exports"):
        os.makedirs("exports")
    
    path = os.path.join("exports", f"{base_filename}.{format}")
    
    if format == 'json':
        export_to_json(results, path)
    elif format == 'csv':
        export_to_csv(results, path)
    elif format == 'txt':
        export_to_txt(results, path)
    
    return path
