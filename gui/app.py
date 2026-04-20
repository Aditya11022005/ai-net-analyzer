import sys
import os
import threading

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import customtkinter as ctk
from tkinter import ttk, messagebox
from main import run_network_scan
from scanner.reporter import save_report

class RaagNetworkScannerGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NetScan Intelligence Network Scanner")
        self.geometry("1000x700")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.results = []

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="NetScan Intelligence", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.pack(pady=20)

        self.target_entry = ctk.CTkEntry(self.sidebar_frame, placeholder_text="Target IP/Range/CIDR")
        self.target_entry.pack(pady=10, padx=20, fill="x")

        self.mode_var = ctk.StringVar(value="common")
        self.mode_menu = ctk.CTkOptionMenu(self.sidebar_frame, values=["fast", "common", "custom"], variable=self.mode_var, command=self.on_mode_change)
        self.mode_menu.pack(pady=10, padx=20, fill="x")

        self.custom_ports_entry = ctk.CTkEntry(self.sidebar_frame, placeholder_text="e.g. 80-443")
        self.custom_ports_entry.pack(pady=5, padx=20, fill="x")
        self.custom_ports_entry.configure(state="disabled")

        self.scan_btn = ctk.CTkButton(self.sidebar_frame, text="Start Scan", command=self.start_scan)
        self.scan_btn.pack(pady=20, padx=20, fill="x")

        self.export_btn = ctk.CTkButton(self.sidebar_frame, text="Export JSON", command=lambda: self.export("json"))
        self.export_btn.pack(pady=5, padx=20, fill="x")
        
        self.export_csv_btn = ctk.CTkButton(self.sidebar_frame, text="Export CSV", command=lambda: self.export("csv"))
        self.export_csv_btn.pack(pady=5, padx=20, fill="x")

        self.ai_btn = ctk.CTkButton(self.sidebar_frame, text="AI Assistant", command=self.switch_to_ai, fg_color="purple")
        self.ai_btn.pack(pady=20, padx=20, fill="x")

        # Main Content - Tabview
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.tabview.add("Scan Results")
        self.tabview.add("AI Assistant")

        self.content_frame = self.tabview.tab("Scan Results")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(1, weight=1)

        self.status_label = ctk.CTkLabel(self.content_frame, text="Developed by: Aditya Pande, Uday Sutar, Kushal Thakkar", text_color="gray", font=ctk.CTkFont(size=10))
        self.status_label.grid(row=3, column=0, pady=5, sticky="we", padx=20)

        # Progress Bar
        self.progress = ctk.CTkProgressBar(self.content_frame)
        self.progress.grid(row=0, column=0, sticky="e", padx=20)
        self.progress.set(0)

        # Table (Using standard ttk.Treeview as ctk doesn't have a table yet)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", borderwidth=0)
        style.map("Treeview", background=[('selected', '#1f538d')])

        self.tree = ttk.Treeview(self.content_frame, columns=("IP", "Hostname", "Type", "Risk", "Ports"), show='headings')
        self.tree.heading("IP", text="IP Address")
        self.tree.heading("Hostname", text="Hostname")
        self.tree.heading("Type", text="Device Type")
        self.tree.heading("Risk", text="Risk Level")
        self.tree.heading("Ports", text="Open Ports")
        
        self.tree.column("IP", width=120)
        self.tree.column("Hostname", width=150)
        self.tree.column("Type", width=150)
        self.tree.column("Risk", width=80)
        self.tree.column("Ports", width=250)
        
        self.tree.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)

        # Insight Panel
        self.insight_box = ctk.CTkTextbox(self.content_frame, height=150)
        self.insight_box.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        self.insight_box.insert("0.0", "NetScan Intelligence Insights will appear here after a scan...")

        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)

        # AI Tab setup
        self.ai_frame = self.tabview.tab("AI Assistant")
        self.ai_frame.grid_columnconfigure(0, weight=1)
        
        self.ai_query_entry = ctk.CTkEntry(self.ai_frame, placeholder_text="Ask NetScan Intelligence about networking...")
        self.ai_query_entry.pack(pady=10, padx=20, fill="x")
        
        self.ask_btn = ctk.CTkButton(self.ai_frame, text="Research Question", command=self.ask_ai)
        self.ask_btn.pack(pady=10)
        
        self.ai_output = ctk.CTkTextbox(self.ai_frame, height=300)
        self.ai_output.pack(pady=10, padx=20, fill="both", expand=True)

    def switch_to_ai(self):
        self.tabview.set("AI Assistant")

    def ask_ai(self):
        from main import ai_assistant
        query = self.ai_query_entry.get()
        if not query: return
        
        ans = ai_assistant.ask(query)
        self.ai_output.delete("0.0", "end")
        self.ai_output.insert("0.0", f"QUESTION: {ans['question']}\n\nEXPLANATION:\n{ans['explanation']}\n\nSUMMARY:\n{ans['summary']}\n\nSOURCE: {ans['source']} | CONFIDENCE: {ans['confidence']}%")

    def on_mode_change(self, val):
        if val == "custom":
            self.custom_ports_entry.configure(state="normal")
        else:
            self.custom_ports_entry.configure(state="disabled")

    def start_scan(self):
        target = self.target_entry.get()
        if not target:
            messagebox.showerror("Error", "Please enter a target!")
            return
        
        self.status_label.configure(text="Status: Scanning...", text_color="cyan")
        self.scan_btn.configure(state="disabled")
        self.progress.set(0.2)
        self.progress.start()
        
        # Run scan in thread to avoid UI freeze
        thread = threading.Thread(target=self.run_scan_thread, args=(target,))
        thread.start()

    def run_scan_thread(self, target):
        mode = self.mode_var.get()
        custom = self.custom_ports_entry.get() if mode == "custom" else None
        
        try:
            self.results = run_network_scan(target, mode, custom)
            self.after(0, self.update_ui_after_scan)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Scan Error", str(e)))
            self.after(0, self.reset_scan_ui)

    def update_ui_after_scan(self):
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Populate table
        for res in self.results:
            ports_str = ", ".join([str(p['port']) for p in res['ports']])
            self.tree.insert("", "end", values=(res['ip'], res['hostname'], res['device_type'], res['risk_level'], ports_str))
        
        self.progress.stop()
        self.progress.set(1.0)
        self.status_label.configure(text=f"Status: Scan Complete ({len(self.results)} hosts found)", text_color="green")
        self.scan_btn.configure(state="normal")

    def reset_scan_ui(self):
        self.progress.stop()
        self.progress.set(0)
        self.status_label.configure(text="Status: Ready", text_color="gray")
        self.scan_btn.configure(state="normal")

    def on_item_select(self, event):
        selected = self.tree.selection()
        if not selected: return
        item = self.tree.item(selected[0])
        ip = item['values'][0]
        
        # Find result object
        res = next((r for r in self.results if r['ip'] == ip), None)
        if res:
            self.insight_box.delete("0.0", "end")
            text = f"AI Insight for {ip}:\n\n{res['insight_summary']}\n\n"
            text += "SERVICES DETECTED:\n"
            for expl in res.get('ai_explanations', []):
                text += f"- Port {expl['port']}: {expl['summary']}\n"
            
            text += f"\nMAC Address: {res['mac']}\nStatus: {res['status']}"
            self.insight_box.insert("0.0", text)

    def export(self, fmt):
        if not self.results:
            messagebox.showwarning("Warning", "No results to export!")
            return
        path = save_report(self.results, fmt, "gui_report")
        messagebox.showinfo("Export Success", f"Report saved to:\n{path}")

if __name__ == "__main__":
    app = RaagNetworkScannerGUI()
    app.mainloop()
