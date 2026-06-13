# ============================================================================
# Smart Home Energy Monitoring System - Main Entry Point
# ============================================================================
#
#   ███████╗███╗   ██╗███████╗██████╗  ██████╗ ██╗   ██╗
#   ██╔════╝████╗  ██║██╔════╝██╔══██╗██╔════╝ ╚██╗ ██╔╝
#   █████╗  ██╔██╗ ██║█████╗  ██████╔╝██║  ███╗ ╚████╔╝
#   ██╔══╝  ██║╚██╗██║██╔══╝  ██╔══██╗██║   ██║  ╚██╔╝
#   ███████╗██║ ╚████║███████╗██║  ██║╚██████╔╝   ██║
#   ╚══════╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝    ╚═╝
#
#   Smart Home Energy Monitoring System v1.0
#
# Usage:
#   python main.py                  → Interactive menu
#   python main.py --mode normal    → Run specific mode directly
#   python main.py --mode high      → High usage simulation
#   python main.py --mode multi     → Multi-appliance simulation
#   python main.py --mode overload  → Overload simulation
#   python main.py --report         → Generate report from existing data
#
# ============================================================================

import argparse
import http.server
import json
import os
import sys
import threading
import time
import webbrowser
from functools import partial

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from python_simulation.config import (
    SIMULATION_MODES,
    DASHBOARD_DIR,
    DATA_DIR,
    JSON_REALTIME_FILE,
    CSV_LOG_FILE,
    CURRENCY_SYMBOL,
    ELECTRICITY_RATE,
)
from python_simulation.simulator import EnergySimulator
from python_simulation.report_generator import generate_pdf_report, generate_csv_summary


# --------------------------------------------------------------------------
# Custom HTTP Request Handler
# --------------------------------------------------------------------------
# Serves the dashboard files AND the real-time data JSON
# --------------------------------------------------------------------------
class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    """
    Custom HTTP handler that serves:
    - Dashboard files (HTML, CSS, JS) from the dashboard/ directory
    - Real-time data from data/realtime_data.json via /api/data endpoint
    - CSV log data via /api/csv endpoint
    """

    def __init__(self, *args, project_root: str = "", **kwargs):
        self.project_root = project_root
        super().__init__(*args, directory=project_root, **kwargs)

    def do_GET(self):
        """Handle GET requests with custom routing."""

        # API endpoint: real-time data
        if self.path == "/api/data":
            self._serve_json(JSON_REALTIME_FILE)
            return

        # API endpoint: CSV data
        if self.path == "/api/csv":
            self._serve_file(CSV_LOG_FILE, "text/csv")
            return

        # Dashboard files: serve from dashboard/ directory
        if self.path == "/" or self.path == "/index.html":
            self._serve_file(
                os.path.join(DASHBOARD_DIR, "index.html"), "text/html"
            )
            return

        if self.path == "/styles.css":
            self._serve_file(
                os.path.join(DASHBOARD_DIR, "styles.css"), "text/css"
            )
            return

        if self.path == "/app.js":
            self._serve_file(
                os.path.join(DASHBOARD_DIR, "app.js"), "application/javascript"
            )
            return

        # Fallback to default handler for other files
        super().do_GET()

    def _serve_json(self, filepath: str):
        """Serve a JSON file with proper headers."""
        if os.path.exists(filepath):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.end_headers()
            with open(filepath, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "No data yet. Simulation starting..."}).encode())

    def _serve_file(self, filepath: str, content_type: str):
        """Serve a file with specific content type."""
        if os.path.exists(filepath):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            with open(filepath, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"File not found")

    def log_message(self, format, *args):
        """Suppress HTTP request logs to keep console clean."""
        pass  # Comment this line to see HTTP requests in console


# --------------------------------------------------------------------------
# Dashboard Server
# --------------------------------------------------------------------------
def start_dashboard_server(port: int = 8000) -> http.server.HTTPServer:
    """
    Start the local HTTP server for the web dashboard.
    
    Args:
        port: Port number (default: 8000)
    
    Returns:
        HTTPServer instance
    """
    handler = partial(DashboardHandler, project_root=PROJECT_ROOT)
    server = http.server.HTTPServer(("localhost", port), handler)

    # Run server in a daemon thread (stops when main program exits)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    return server


# --------------------------------------------------------------------------
# Interactive Menu
# --------------------------------------------------------------------------
def show_menu():
    """Display the interactive mode selection menu."""
    print()
    print("  ╔══════════════════════════════════════════════════════════╗")
    print("  ║     🏠 Smart Home Energy Monitoring System v1.0        ║")
    print("  ╠══════════════════════════════════════════════════════════╣")
    print("  ║                                                        ║")
    print("  ║   Select Simulation Mode:                              ║")
    print("  ║                                                        ║")
    print("  ║   [1] 🟢 Normal Usage                                  ║")
    print("  ║       Typical household: lights, fan, TV, fridge       ║")
    print("  ║                                                        ║")
    print("  ║   [2] 🟡 High Usage                                    ║")
    print("  ║       Heavy appliances: AC, iron, geyser               ║")
    print("  ║                                                        ║")
    print("  ║   [3] 🔵 Multi-Appliance                               ║")
    print("  ║       Many devices running simultaneously              ║")
    print("  ║                                                        ║")
    print("  ║   [4] 🔴 Overload Condition                            ║")
    print("  ║       Dangerous: all heavy appliances on               ║")
    print("  ║                                                        ║")
    print("  ║   [5] 📄 Generate Report (from existing data)          ║")
    print("  ║                                                        ║")
    print("  ║   [0] ❌ Exit                                           ║")
    print("  ║                                                        ║")
    print("  ╚══════════════════════════════════════════════════════════╝")
    print()


def get_mode_from_choice(choice: str) -> str:
    """Map menu choice number to simulation mode name."""
    mapping = {"1": "normal", "2": "high", "3": "multi", "4": "overload"}
    return mapping.get(choice, None)


# --------------------------------------------------------------------------
# Main Application
# --------------------------------------------------------------------------
def main():
    """Main application entry point."""

    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="Smart Home Energy Monitoring System - Simulation & Dashboard"
    )
    parser.add_argument(
        "--mode", type=str, choices=["normal", "high", "multi", "overload"],
        help="Simulation mode to run directly (skips interactive menu)"
    )
    parser.add_argument(
        "--readings", type=int, default=100,
        help="Number of readings to simulate (default: 100)"
    )
    parser.add_argument(
        "--port", type=int, default=8000,
        help="Dashboard server port (default: 8000)"
    )
    parser.add_argument(
        "--no-dashboard", action="store_true",
        help="Run simulation without starting the dashboard server"
    )
    parser.add_argument(
        "--report", action="store_true",
        help="Generate report from existing CSV data and exit"
    )

    args = parser.parse_args()

    # --- Report Generation Mode ---
    if args.report:
        print("\n  📄 Generating reports from existing data...")
        csv_path = generate_csv_summary()
        pdf_path = generate_pdf_report()
        if pdf_path:
            print(f"\n  ✅ Reports generated successfully!")
        else:
            print(f"\n  ⚠️  Run a simulation first to generate data.")
        return

    # --- Direct Mode (from command line) ---
    if args.mode:
        run_simulation(args.mode, args.readings, args.port, not args.no_dashboard)
        return

    # --- Interactive Menu Mode ---
    while True:
        show_menu()
        choice = input("  Enter your choice [0-5]: ").strip()

        if choice == "0":
            print("\n  👋 Goodbye! Save energy, save the planet! 🌍\n")
            break

        elif choice == "5":
            print("\n  📄 Generating reports...")
            csv_path = generate_csv_summary()
            pdf_path = generate_pdf_report()
            if pdf_path:
                print(f"\n  ✅ Reports generated! Check the outputs/ folder.")
            else:
                print(f"\n  ⚠️  Run a simulation first to generate data.")
            input("\n  Press Enter to continue...")
            continue

        mode = get_mode_from_choice(choice)
        if mode is None:
            print("\n  ⚠️  Invalid choice. Please try again.")
            continue

        # Ask for number of readings
        try:
            num = input(f"  Number of readings (default 100, press Enter): ").strip()
            num_readings = int(num) if num else 100
        except ValueError:
            num_readings = 100

        run_simulation(mode, num_readings, args.port, True)

        input("\n  Press Enter to return to menu...")

        # Clear old CSV data for next simulation run
        if os.path.exists(CSV_LOG_FILE):
            os.remove(CSV_LOG_FILE)
        if os.path.exists(JSON_REALTIME_FILE):
            os.remove(JSON_REALTIME_FILE)


def run_simulation(mode: str, num_readings: int, port: int, start_dashboard: bool):
    """
    Run a simulation with optional dashboard.
    
    Args:
        mode: Simulation mode ('normal', 'high', 'multi', 'overload')
        num_readings: Number of readings to simulate
        port: Dashboard server port
        start_dashboard: Whether to start the web dashboard
    """
    from python_simulation.config import READING_INTERVAL

    # Clear previous data
    if os.path.exists(CSV_LOG_FILE):
        os.remove(CSV_LOG_FILE)
    if os.path.exists(JSON_REALTIME_FILE):
        os.remove(JSON_REALTIME_FILE)

    # Start dashboard server
    server = None
    if start_dashboard:
        try:
            server = start_dashboard_server(port)
            dashboard_url = f"http://localhost:{port}"
            print(f"\n  🌐 Dashboard started at: {dashboard_url}")
            print(f"  📊 Open your browser to view real-time data.\n")

            # Open browser after a short delay
            def open_browser():
                time.sleep(1.5)
                webbrowser.open(dashboard_url)

            browser_thread = threading.Thread(target=open_browser, daemon=True)
            browser_thread.start()

        except OSError as e:
            print(f"\n  ⚠️  Could not start dashboard server on port {port}: {e}")
            print(f"  Try a different port with --port <number>")
            start_dashboard = False

    # Run simulation
    try:
        simulator = EnergySimulator(mode=mode)
        readings = simulator.run(num_readings=num_readings, print_output=True)

        # Generate reports after initial batch completes
        print(f"\n  📄 Generating reports...")
        generate_pdf_report(readings)
        generate_csv_summary(readings)

        if start_dashboard and server:
            print(f"\n  🌐 Dashboard is live at http://localhost:{port}")
            print(f"  📡 Continuing to generate live readings...")
            print(f"  Press Ctrl+C to stop.\n")

            # Keep generating new readings so the dashboard stays alive
            try:
                while True:
                    time.sleep(READING_INTERVAL)
                    reading = simulator.take_reading()
                    simulator.print_reading(reading)
            except KeyboardInterrupt:
                print(f"\n  ⏹  Dashboard server stopped.")

    except KeyboardInterrupt:
        print(f"\n\n  ⏹  Simulation interrupted by user.")
        # Still generate reports from whatever data we collected
        print(f"  📄 Generating reports from collected data...")
        generate_pdf_report()
        generate_csv_summary()

    finally:
        if server:
            server.shutdown()


# ============================================================================
# Entry Point
# ============================================================================
if __name__ == "__main__":
    main()
