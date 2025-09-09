#!/usr/bin/env python3
"""
Cloud Monitor Project Startup Script
This script helps you start both the backend and frontend services.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    """Print the project banner."""
    print("=" * 60)
    print("🚀 Cloud Monitor - AWS Cloud Infrastructure Monitoring")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 10):
        print("❌ Error: Python 3.10 or higher is required.")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def check_backend_dependencies():
    """Check if backend dependencies are installed."""
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("❌ Error: Backend directory not found.")
        sys.exit(1)
    
    requirements_file = backend_dir / "requirements.txt"
    if not requirements_file.exists():
        print("❌ Error: Backend requirements.txt not found.")
        sys.exit(1)
    
    print("✅ Backend dependencies file found")

def check_frontend_dependencies():
    """Check if frontend dependencies are installed."""
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Error: Frontend directory not found.")
        sys.exit(1)
    
    package_json = frontend_dir / "package.json"
    if not package_json.exists():
        print("❌ Error: Frontend package.json not found.")
        sys.exit(1)
    
    print("✅ Frontend dependencies file found")

def start_backend():
    """Start the FastAPI backend server."""
    print("\n🔧 Starting Backend Server...")
    print("   Backend will be available at: http://localhost:8000")
    print("   API Documentation: http://localhost:8000/docs")
    print()
    
    try:
        # Change to backend directory and start the server
        os.chdir("backend")
        print("   Starting with: python main.py")
        print("   Press Ctrl+C to stop the backend server")
        print()
        
        # Start the backend server from the backend directory
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n   Backend server stopped.")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error starting backend: {e}")
    finally:
        os.chdir("..")

def start_frontend():
    """Start the React frontend development server."""
    print("\n🎨 Starting Frontend Development Server...")
    print("   Frontend will be available at: http://localhost:5173")
    print()
    
    try:
        # Change to frontend directory and start the dev server
        os.chdir("frontend")
        print("   Starting with: npm run dev")
        print("   Press Ctrl+C to stop the frontend server")
        print()
        
        # Start the frontend dev server
        subprocess.run(["npm", "run", "dev"], check=True)
    except KeyboardInterrupt:
        print("\n   Frontend server stopped.")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error starting frontend: {e}")
    finally:
        os.chdir("..")

def show_menu():
    """Show the main menu."""
    print("Choose an option:")
    print("1. Start Backend Server Only")
    print("2. Start Frontend Development Server Only")
    print("3. Start Both (Backend + Frontend)")
    print("4. Install Frontend Dependencies")
    print("5. Exit")
    print()

def install_frontend_deps():
    """Install frontend dependencies."""
    print("\n📦 Installing Frontend Dependencies...")
    try:
        os.chdir("frontend")
        print("   Running: npm install")
        subprocess.run(["npm", "install"], check=True)
        print("   ✅ Frontend dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error installing dependencies: {e}")
    finally:
        os.chdir("..")

def main():
    """Main function."""
    print_banner()
    
    # Check prerequisites
    check_python_version()
    check_backend_dependencies()
    check_frontend_dependencies()
    
    while True:
        show_menu()
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == "1":
                start_backend()
            elif choice == "2":
                start_frontend()
            elif choice == "3":
                print("\n🚀 Starting both services...")
                print("   Backend: http://localhost:8000")
                print("   Frontend: http://localhost:5173")
                print("   Press Ctrl+C to stop both servers")
                print()
                
                # Start backend in background
                backend_process = None
                try:
                    os.chdir("backend")
                    backend_process = subprocess.Popen([sys.executable, "main.py"])
                    os.chdir("..")
                    
                    # Wait a moment for backend to start
                    time.sleep(3)
                    
                    # Start frontend
                    start_frontend()
                except KeyboardInterrupt:
                    print("\n   Stopping both servers...")
                    if backend_process:
                        backend_process.terminate()
                        backend_process.wait()
                    print("   Both servers stopped.")
                break
            elif choice == "4":
                install_frontend_deps()
            elif choice == "5":
                print("\n👋 Goodbye!")
                break
            else:
                print("   ❌ Invalid choice. Please enter 1-5.")
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
