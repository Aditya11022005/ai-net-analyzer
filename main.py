import time
import json
from scanner.host_discovery import discover_hosts
from scanner.port_scanner import scan_ports, get_ports_to_scan
from scanner.ai_insights import analyze_device
from scanner.utils import log_scan, save_scan_result, get_last_scan
from scanner.mac_lookup import get_vendor
from core.ai.answer_engine import NetScanAI
from core.ai.dns_analyzer import analyze_domain_full

# Initialize NetScan Intelligence
ai_assistant = NetScanAI()
ai_assistant.initialize()

def run_network_scan(target, scan_mode="common", custom_range=None):
    """
    Complete scan workflow:
    1. Discover hosts
    2. Scan ports for each host
    3. Analyze each host with NetScan Intelligence
    4. Log and Save results
    """
    start_time = time.time()
    print(f"[*] Starting NetScan Intelligence Scan on {target}...")
    
    # 0. Get last scan for comparison
    last_scan_data = get_last_scan(target)
    previous_hosts = {}
    if last_scan_data:
        try:
            prev_raw = json.loads(last_scan_data)
            previous_hosts = {h['ip']: h for h in prev_raw}
        except: pass

    # 1. Discover hosts
    hosts = discover_hosts(target)
    if not hosts:
        log_scan(target, 0, status="Failed", error="No hosts found")
        return []

    port_list = get_ports_to_scan(scan_mode, custom_range)
    
    final_results = []
    for host in hosts:
        print(f"[*] Scanning ports for {host['ip']}...")
        open_ports = scan_ports(host['ip'], port_list)
        
        # 3. AI Insights
        insights = analyze_device(host['ip'], host['hostname'], open_ports)
        
        # 3.5 New AI Explanations for open ports
        explanations = []
        for p in open_ports:
            expl = ai_assistant.explain_service(p['service'], p['port'])
            explanations.append({
                "port": p['port'],
                "summary": expl['summary'],
                "source": expl['source']
            })
        
        # 3.6 MAC Vendor Lookup
        vendor = get_vendor(host['mac'])
        
        # 3.7 Comparison Logic
        change_flag = "New" if host['ip'] not in previous_hosts else "No Change"
        
        # 3.8 Advanced Domain Analysis (if applicable)
        dns_data = None
        if host.get('mac') == "Remote Target":
            dns_data = analyze_domain_full(host['hostname'])
        
        # Merge data
        host_data = {
            **host, 
            **insights, 
            'vendor': vendor,
            'change_flag': change_flag,
            'dns_analysis': dns_data,
            'ports': open_ports, 
            'ai_explanations': explanations
        }
        final_results.append(host_data)

    duration = round(time.time() - start_time, 2)
    print(f"[+] Scan completed in {duration}s. {len(final_results)} hosts discovered.")
    
    # 4. Log and save
    log_scan(target, duration)
    save_scan_result(target, json.dumps(final_results))
    
    return final_results

if __name__ == "__main__":
    # Test run
    results = run_network_scan("127.0.0.1", "fast")
    print(json.dumps(results, indent=2))
