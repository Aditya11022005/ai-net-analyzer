# MAC OUI to Vendor Mapping (Common OUIs for demo)
MAC_VENDORS = {
    "00:00:0C": "Cisco",
    "00:05:5E": "Dell",
    "00:0C:29": "VMware",
    "00:50:56": "VMware",
    "00:14:22": "Dell",
    "00:16:3E": "Xen",
    "00:1A:11": "Google",
    "00:1D:60": "ASUS",
    "00:21:70": "Dell",
    "00:24:81": "Huawei",
    "00:25:90": "Supermicro",
    "00:25:BC": "Dell",
    "14:10:9F": "Apple",
    "3C:D9:2B": "HP",
    "44:AD:D9": "TP-Link",
    "70:35:60": "ASUS",
    "8C:85:90": "Apple",
    "A4:77:33": "Samsung",
    "B8:27:EB": "Raspberry Pi Foundation",
    "DC:A6:32": "Raspberry Pi Foundation",
    "E4:5F:01": "Raspberry Pi Foundation",
    "FC:FB:FB": "Cisco"
}

def get_vendor(mac):
    """
    Get vendor name from MAC address using OUI mapping.
    """
    if not mac or mac == "Unknown":
        return "Unknown Vendor"
    
    # Normalize MAC and extract OUI (First 3 bytes)
    mac = mac.upper().replace("-", ":")
    oui = ":".join(mac.split(":")[:3])
    
    return MAC_VENDORS.get(oui, "Unknown Manufacturer")
