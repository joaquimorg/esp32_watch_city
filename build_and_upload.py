import os
import sys
import subprocess
import time

try:
    import serial.tools.list_ports
except ImportError:
    print("PySerial is not installed. Please install it using 'pip install pyserial'")
    sys.exit(1)

def run_command(command, description):
    print(f"\n[{description}] Running: {command}")
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    for line in process.stdout:
        print(line, end='')
        
    process.wait()
    if process.returncode != 0:
        print(f"\n❌ Error during {description}. Exit code: {process.returncode}")
        sys.exit(1)
    print(f"\n✅ {description} completed successfully.")

def get_com_port():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No COM ports found. Is the ESP32 plugged in?")
        sys.exit(1)
        
    print("\n--- Available COM Ports ---")
    for i, port in enumerate(ports):
        print(f"[{i + 1}] {port.device} - {port.description}")
        
    if len(ports) == 1:
        choice = input(f"\nOnly one port found. Use {ports[0].device}? (Y/n): ").strip().lower()
        if choice == '' or choice == 'y':
            return ports[0].device
            
    while True:
        try:
            choice = input(f"\nSelect a COM port (1-{len(ports)}): ")
            index = int(choice) - 1
            if 0 <= index < len(ports):
                return ports[index].device
            else:
                print("Invalid selection.")
        except ValueError:
            print("Please enter a number.")

def main():
    print("=======================================")
    print("   🏙️ Watch City - Build & Upload     ")
    print("=======================================\n")
    
    # 1. Pack Sprites
    run_command("python pack_sprites.py", "Packing Sprites & Maps")
    
    # 2. Select Port
    com_port = get_com_port()
    print(f"\nSelected Port: {com_port}")
    print("Preparing to build and upload...")
    
    # 3. Compile and Upload with PlatformIO
    pio_command = f"pio run -t upload --upload-port {com_port}"
    run_command(pio_command, "PlatformIO Firmware Build & Upload")
    
    print("\n=======================================")
    print(" 🎉 All Done! The city is now alive! 🎉")
    print("=======================================")

if __name__ == "__main__":
    main()
