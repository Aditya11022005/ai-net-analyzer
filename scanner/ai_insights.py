def analyze_device(ip, hostname, ports):
    """
    RAAG AI Rule-based Insight Engine.
    Analyzes open ports and hostname to guess device type and risk level.
    """
    open_ports = [p['port'] for p in ports]
    insights = []
    device_type = "General Purpose Device"
    risk_level = "Low"

    # Rules for Device Type
    if 80 in open_ports or 443 in open_ports:
        device_type = "Web Server"
        insights.append("Device is hosting web services (HTTP/HTTPS).")
    
    if 9100 in open_ports or "printer" in hostname.lower():
        device_type = "Printer"
        insights.append("Common printer port 9100 detected.")

    if 22 in open_ports:
        insights.append("Secure Shell (SSH) is enabled for remote administration.")
        if risk_level == "Low": risk_level = "Medium"

    if 3389 in open_ports:
        device_type = "Windows Workstation/Server"
        insights.append("Remote Desktop Protocol (RDP) is exposed.")
        risk_level = "Medium"

    if 445 in open_ports or 139 in open_ports:
        insights.append("File sharing (SMB/NetBIOS) services are active.")
        if risk_level == "Low": risk_level = "Medium"

    if 3306 in open_ports or 5432 in open_ports:
        device_type = "Database Server"
        insights.append("Database management services detected.")
        risk_level = "High"

    if len(open_ports) > 10:
        insights.append("Large number of ports open. Device may have extensive service exposure.")
        risk_level = "High"

    # Specific Heuristic Summaries
    if not open_ports:
        summary = "No open ports detected. This device is likely a standard client with a firewall enabled."
    else:
        summary = f"Detected as a {device_type}. { ' '.join(insights) }"

    return {
        'device_type': device_type,
        'risk_level': risk_level,
        'insight_summary': summary
    }
