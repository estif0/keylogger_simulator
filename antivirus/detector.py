#!/usr/bin/env python3
"""
KEYLOGGER DETECTOR - CLEAN DEMO VERSION
Shows each threat only once with highest severity
"""

import os
import sys
import time
from pathlib import Path

# ============================================
# CONFIGURATION
# ============================================
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Only scan specific folders, not recursively
SCAN_PATHS = [PROJECT_ROOT]  # Only the main folder, not subfolders

# Skip these folders completely
SKIP_FOLDERS = ["venv", ".git", "__pycache__", ".vscode", ".idea", "node_modules"]

# Known signatures of our demo malware
KNOWN_THREATS = {
    "keylog_demo.txt": {
        "reason": "Keylogger log file",
        "severity": "HIGH",
        "type": "Log File",
    },
    ".malware_marker.txt": {
        "reason": "Malware marker file",
        "severity": "HIGH",
        "type": "Marker",
    },
    "malware_config.ini": {
        "reason": "Malware configuration",
        "severity": "MEDIUM",
        "type": "Config",
    },
    "keylogger.py": {
        "reason": "Keylogger source code",
        "severity": "CRITICAL",
        "type": "Source Code",
    },
}


# ============================================
# MODULE 1: Clean scanner
# ============================================
class CleanScanner:
    def __init__(self):
        self.found_threats = {}  # Use dict to avoid duplicates: {path: threat_info}
        self.scan_stats = {"files_scanned": 0, "scan_time": 0}

    def quick_scan(self):
        """Fast scan - shows each file only once"""
        print("[SCANNER] Scanning for demo malware...")
        start_time = time.time()

        for scan_path in SCAN_PATHS:
            if not os.path.exists(scan_path):
                continue

            # List files in the folder and subfolders (recursive)
            try:
                for root, dirs, files in os.walk(scan_path):
                    # Skip unwanted folders
                    dirs[:] = [d for d in dirs if d not in SKIP_FOLDERS]

                    for filename in files:
                        full_path = os.path.join(root, filename)
                        self.scan_stats["files_scanned"] += 1
                        self._analyze_file(full_path, filename)

            except Exception as e:
                print(f"[ERROR] Could not scan {scan_path}: {e}")

        self.scan_stats["scan_time"] = int(time.time() - start_time)
        return len(self.found_threats)

    def _analyze_file(self, filepath, filename):
        """Analyze a single file - choose best detection reason"""
        threats_found = []

        # 1. Check against known threats
        for threat_name, threat_info in KNOWN_THREATS.items():
            if threat_name == filename:
                threats_found.append(
                    {
                        "path": filepath,
                        "reason": threat_info["reason"],
                        "type": threat_info["type"],
                        "severity": threat_info["severity"],
                        "detection_method": "Known Signature",
                    }
                )
                break

        # 2. Check file content if not already found
        if not threats_found:
            content_check = self._check_file_content(filepath)
            if content_check:
                threats_found.append(content_check)

        # 3. If we found threats, keep only the highest severity one
        if threats_found:
            # Sort by severity: CRITICAL > HIGH > MEDIUM > LOW
            severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
            best_threat = max(
                threats_found, key=lambda x: severity_order.get(x["severity"], 0)
            )

            self.found_threats[filepath] = best_threat

    def _check_file_content(self, filepath):
        """Quick content check"""
        try:
            if os.path.getsize(filepath) > 10000:  # 10KB max
                return None

            with open(filepath, "r", errors="ignore") as f:
                content = f.read(1000).lower()

                # Check for keylogger indicators
                if "keylogger" in content or "keystroke" in content:
                    return {
                        "path": filepath,
                        "reason": "Contains keylogger references",
                        "type": "Content Match",
                        "severity": "MEDIUM",
                        "detection_method": "Heuristic",
                    }

                # Check for timestamp patterns
                if "[" in content and "]" in content and ":" in content:
                    if any(x in content for x in ["am", "pm", "00:"]):
                        return {
                            "path": filepath,
                            "reason": "Contains log timestamps",
                            "type": "Suspicious",
                            "severity": "LOW",
                            "detection_method": "Pattern",
                        }

        except:
            pass

        return None


# ============================================
# MODULE 2: Report generator
# ============================================
class CleanReport:
    def show_banner(self):
        """Show clean banner"""
        print("\n" + "=" * 70)
        print("        🛡️  KEYLOGGER DETECTOR - EDUCATIONAL DEMO")
        print("=" * 70)

    def generate(self, threats_dict, stats):
        """Generate clean report"""
        self.show_banner()

        print(f"📊 Scan Time: {time.strftime('%H:%M:%S')}")
        print(f"📁 Scanned: {stats['files_scanned']} files")
        print(f"⏱️  Duration: {stats['scan_time']:.2f} seconds")

        print("\n" + "=" * 70)
        print("🔍 DETECTION RESULTS")
        print("=" * 70)

        if threats_dict:
            threats_list = list(threats_dict.values())

            # Sort by severity
            severity_order = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
            threats_list.sort(
                key=lambda x: severity_order.get(x["severity"], 0), reverse=True
            )

            print(f"\n🚨 Found {len(threats_list)} potential threats:\n")

            for i, threat in enumerate(threats_list, 1):
                # Get filename only for display
                filename = os.path.basename(threat["path"])

                # Color code severity
                severity = threat["severity"]
                severity_display = ""
                if severity == "CRITICAL":
                    severity_display = "🔴 CRITICAL"
                elif severity == "HIGH":
                    severity_display = "🟠 HIGH"
                elif severity == "MEDIUM":
                    severity_display = "🟡 MEDIUM"
                else:
                    severity_display = "⚪ LOW"

                print(f"{i}. {filename}")
                print(f"   📍 Path: {threat['path']}")
                print(f"   📝 Reason: {threat['reason']}")
                print(f"   🏷️  Type: {threat['type']}")
                print(f"   ⚠️  Severity: {severity_display}")
                print(f"   🔍 Method: {threat.get('detection_method', 'Unknown')}")
                print()

            print("=" * 70)
            print("\n💡 DEMO NOTES:")
            print("• These are simulated threats for educational purposes")
            print("• Real malware would be more stealthy")
            print("• Always verify before taking action")

        else:
            print("\n✅ No threats detected in project folder")
            print("\n💡 The system appears clean for this demo.")

        print("\n" + "=" * 70)


# ============================================
# MODULE 3: Main detector
# ============================================
class CleanDetector:
    def __init__(self):
        self.scanner = CleanScanner()
        self.report = CleanReport()

    def run_scan(self):
        """Run clean scan"""
        print("🔄 Starting educational malware detection demo...")
        print(f"📂 Scanning: {PROJECT_ROOT}")
        print("-" * 50)

        # Run scan
        threat_count = self.scanner.quick_scan()

        # Generate report
        self.report.generate(self.scanner.found_threats, self.scanner.scan_stats)

        # Save summary
        self._save_summary(threat_count)

        return threat_count

    def _save_summary(self, threat_count):
        """Save simple summary"""
        try:
            summary_file = os.path.join(PROJECT_ROOT, "detection_summary.txt")
            with open(summary_file, "w") as f:
                f.write("=" * 50 + "\n")
                f.write("MALWARE DETECTION SUMMARY\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Scan Time: {time.ctime()}\n")
                f.write(f"Location: {PROJECT_ROOT}\n")
                f.write(f"Files Scanned: {self.scanner.scan_stats['files_scanned']}\n")
                f.write(f"Threats Found: {threat_count}\n\n")

                if threat_count > 0:
                    f.write("DETECTED THREATS:\n")
                    f.write("-" * 50 + "\n")
                    for threat in self.scanner.found_threats.values():
                        f.write(f"• {os.path.basename(threat['path'])}\n")
                        f.write(f"  Reason: {threat['reason']}\n")
                        f.write(f"  Severity: {threat['severity']}\n\n")

                f.write("=" * 50 + "\n")
                f.write("Note: Educational simulation only\n")
                f.write("Created for Computer System Security course\n")

            print(f"\n📄 Summary saved to: {summary_file}")

        except Exception as e:
            print(f"[NOTE] Could not save summary: {e}")


# ============================================
# Main execution
# ============================================
def main():
    """Main function"""
    print("=" * 60)
    print("EDUCATIONAL MALWARE DETECTOR")
    print("For Computer System Security Course")
    print("=" * 60)

    print(f"\nScanning project folder:")
    print(f"  {PROJECT_ROOT}")
    print("\nThis will check for simulated malware files.")

    response = input("\nStart detection? (y/n): ").lower()
    if response != "y":
        print("Scan cancelled.")
        return

    # Run detector
    detector = CleanDetector()
    threats_found = detector.run_scan()

    # Final message
    if threats_found > 0:
        print(f"\n🎓 DEMO COMPLETE: Found {threats_found} simulated threats")
        print("   Perfect for showing how antivirus detection works!")
    else:
        print("\n✅ No threats found - system appears clean")

    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
