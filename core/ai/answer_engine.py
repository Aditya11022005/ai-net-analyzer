import os
from .loader import load_books
from .chunker import process_knowledge_base
from .vectorizer import SearchEngine

class NetScanAI:
    def __init__(self, books_dir="data/books"):
        self.books_dir = books_dir
        self.engine = SearchEngine()
        self.is_initialized = False

    def initialize(self):
        """
        Load books, chunk them, and prepare search engine.
        """
        print("[*] RAAG AI: Initializing Knowledge Base...")
        kb = load_books(self.books_dir)
        if not kb:
            # Add some default knowledge if directory is empty
            self._create_default_knowledge()
            kb = load_books(self.books_dir)
            
        chunks = process_knowledge_base(kb)
        if chunks:
            self.engine.fit(chunks)
            self.is_initialized = True
            print(f"[+] RAAG AI: Loaded {len(chunks)} knowledge chunks.")
        else:
            print("[!] RAAG AI: No knowledge found.")

    def _create_default_knowledge(self):
        """Create a basic text file if no books are found to ensure demo works."""
        if not os.path.exists(self.books_dir):
            os.makedirs(self.books_dir)
        
        default_path = os.path.join(self.books_dir, "networking_basics.txt")
        if not os.path.exists(default_path):
            with open(default_path, "w") as f:
                f.write("""
                IP Address: An Internet Protocol (IP) address is a numerical label assigned to each device 
                connected to a computer network that uses the Internet Protocol for communication. 
                IP addresses serve two main functions: host or network interface identification and location addressing.

                Port Scanning: Port scanning is a technique used to identify open ports and services 
                on a network host. It helps in network discovery and security auditing.

                DNS: The Domain Name System (DNS) is a hierarchical and decentralized naming system 
                for computers, services, or other resources connected to the Internet or a private network. 
                It translates human-readable domain names like google.com to IP addresses.

                Firewall: A firewall is a network security system that monitors and controls 
                incoming and outgoing network traffic based on predetermined security rules.

                SSH: Secure Shell (SSH) is a cryptographic network protocol for operating network services 
                securely over an unsecured network. It is typically used for remote login and 
                command-line execution.

                HTTP/HTTPS: Hypertext Transfer Protocol (HTTP) is the foundation of data communication 
                for the World Wide Web. HTTPS is the secure version using SSL/TLS encryption.
                """)

    def ask(self, query):
        """
        Ask a question and get a structured AI-style answer.
        """
        if not self.is_initialized:
            self.initialize()

        results = self.engine.search(query)
        
        if not results:
            return {
                "question": query,
                "explanation": "I'm sorry, I couldn't find any information on that in my local knowledge base.",
                "summary": "No information found.",
                "confidence": 0,
                "source": "None"
            }

        # Combine top results (mostly take the first one or top 2)
        primary_result = results[0]
        explanation = primary_result['chunk']['text']
        
        # Simple rule-based summary (extract first sentence)
        summary = explanation.split('.')[0] + "."
        
        return {
            "question": query,
            "explanation": explanation,
            "summary": summary,
            "confidence": primary_result['score'],
            "source": primary_result['chunk']['source']
        }

    def explain_service(self, service_name, port=None):
        """
        Generate an explanation for a specific service or port found during a scan.
        """
        query = f"What is {service_name}?" if not port else f"What is {service_name} port {port}?"
        return self.ask(query)
