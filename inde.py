"""
Aviator Game Tracker - Educational Tool
WARNING: This is for manual data logging only.
It DOES NOT predict outcomes or automate betting.
"""

import json
import os
from datetime import datetime
from collections import Counter
import statistics

# ============================================
# CONFIGURATION - YOU MUST UPDATE THIS
# ============================================
# IMPORTANT: I cannot provide this URL. 
# Replace with the actual address you use.
GAME_URL = "https://www.example.com/aviator"  # <-- CHANGE THIS
# ============================================

class AviatorTracker:
    """
    A simple tool to manually log and analyze Aviator game rounds.
    This is NOT a predictor - it only analyzes past data you input.
    """
    
    def __init__(self, save_file="aviator_history.json"):
        self.save_file = save_file
        self.history = []
        self.load_history()
    
    def load_history(self):
        """Load previously saved game history"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r') as f:
                    self.history = json.load(f)
                print(f"✅ Loaded {len(self.history)} previous rounds")
            except:
                print("⚠️ Could not load history, starting fresh")
                self.history = []
    
    def save_history(self):
        """Save game history to file"""
        with open(self.save_file, 'w') as f:
            json.dump(self.history, f, indent=2)
    
    def add_round(self, multiplier):
        """
        Manually record a completed round.
        Call this AFTER the plane has crashed.
        """
        if multiplier <= 0:
            crashed = True
        else:
            crashed = multiplier < 1.0
            
        round_data = {
            "id": len(self.history) + 1,
            "multiplier": round(multiplier, 2),
            "crashed_before_1x": crashed,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "url_tracked_from": GAME_URL
        }
        
        self.history.append(round_data)
        self.save_history()
        
        status = "💥 CRASH" if crashed else f"✈️ {multiplier:.2f}x"
        print(f"📝 Round {round_data['id']} recorded: {status}")
    
    def get_basic_stats(self):
        """Calculate basic statistics from recorded data"""
        if not self.history:
            return {"error": "No data recorded yet. Use add_round() first."}
        
        multipliers = [r["multiplier"] for r in self.history if r["multiplier"] > 0]
        crashes = sum(1 for r in self.history if r["crashed_before_1x"])
        total = len(self.history)
        
        return {
            "source_url": GAME_URL,
            "total_rounds_tracked": total,
            "average_multiplier": round(statistics.mean(multipliers), 2) if multipliers else 0,
            "median_multiplier": round(statistics.median(multipliers), 2) if multipliers else 0,
            "highest_recorded": max(multipliers) if multipliers else 0,
            "lowest_recorded": min(multipliers) if multipliers else 0,
            "crash_rate": f"{(crashes/total)*100:.1f}%" if total > 0 else "0%",
            "standard_deviation": round(statistics.stdev(multipliers), 2) if len(multipliers) > 1 else 0
        }
    
    def get_distribution(self):
        """Show how multipliers are distributed"""
        if not self.history:
            return {"error": "No data yet"}
        
        multipliers = [r["multiplier"] for r in self.history]
        distribution = {
            "Crash (<1.0x)": 0,
            "Low (1.0x - 1.99x)": 0,
            "Medium (2.0x - 4.99x)": 0,
            "High (5.0x - 9.99x)": 0,
            "Extreme (10.0x+)": 0
        }
        
        for m in multipliers:
            if m < 1.0:
                distribution["Crash (<1.0x)"] += 1
            elif m < 2.0:
                distribution["Low (1.0x - 1.99x)"] += 1
            elif m < 5.0:
                distribution["Medium (2.0x - 4.99x)"] += 1
            elif m < 10.0:
                distribution["High (5.0x - 9.99x)"] += 1
            else:
                distribution["Extreme (10.0x+)"] += 1
        
        total = len(multipliers)
        percentages = {k: f"{(v/total)*100:.1f}%" for k, v in distribution.items()}
        
        return {
            "counts": distribution,
            "percentages": percentages,
            "most_frequent_range": max(distribution, key=distribution.get)
        }
    
    def get_recent_rounds(self, count=10):
        """View the most recent rounds"""
        return self.history[-count:] if self.history else []
    
    def clear_history(self):
        """Reset all tracked data"""
        self.history = []
        self.save_history()
        print("🗑️ All history cleared")

    def export_to_csv(self, filename="aviator_export.csv"):
        """Export data to CSV for spreadsheet analysis"""
        if not self.history:
            print("No data to export")
            return
        
        import csv
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.history[0].keys())
            writer.writeheader()
            writer.writerows(self.history)
        print(f"📊 Data exported to {filename}")


# ============================================
# SIMPLE CONSOLE INTERFACE
# ============================================
def main():
    print("=" * 50)
    print("✈️  AVIATOR GAME TRACKER (Educational Tool)")
    print("=" * 50)
    print(f"Tracking from: {GAME_URL}")
    print("\n⚠️  DISCLAIMER:")
    print("- This app ONLY tracks data you manually enter")
    print("- It CANNOT predict future outcomes")
    print("- Past results do NOT influence future rounds")
    print("=" * 50)
    
    tracker = AviatorTracker()
    
    while True:
        print("\n📋 MENU:")
        print("1. Add a round (enter multiplier)")
        print("2. View statistics")
        print("3. View distribution")
        print("4. View recent rounds")
        print("5. Export to CSV")
        print("6. Clear all data")
        print("7. Exit")
        
        choice = input("\nChoose an option (1-7): ").strip()
        
        if choice == "1":
            try:
                mult = float(input("Enter multiplier (e.g., 2.34 or 0 for crash): "))
                tracker.add_round(mult)
            except ValueError:
                print("❌ Please enter a valid number")
        
        elif choice == "2":
            stats = tracker.get_basic_stats()
            print("\n📊 STATISTICS:")
            for key, value in stats.items():
                print(f"  {key.replace('_', ' ').title()}: {value}")
        
        elif choice == "3":
            dist = tracker.get_distribution()
            print("\n📈 DISTRIBUTION:")
            if "error" in dist:
                print(f"  {dist['error']}")
            else:
                for range_name, count in dist["counts"].items():
                    pct = dist["percentages"][range_name]
                    bar = "█" * (count // 2) if count > 0 else ""
                    print(f"  {range_name:25} {count:3} rounds ({pct:>6}) {bar}")
                print(f"\n  Most frequent: {dist['most_frequent_range']}")
        
        elif choice == "4":
            recent = tracker.get_recent_rounds(10)
            print("\n🕒 LAST 10 ROUNDS:")
            if not recent:
                print("  No data yet")
            for r in recent:
                status = "💥 CRASH" if r["crashed_before_1x"] else f"✈️ {r['multiplier']:.2f}x"
                print(f"  Round {r['id']:3}: {status}")
        
        elif choice == "5":
            tracker.export_to_csv()
        
        elif choice == "6":
            confirm = input("Are you sure? This cannot be undone (y/n): ")
            if confirm.lower() == "y":
                tracker.clear_history()
        
        elif choice == "7":
            print("\n👋 Goodbye! Remember: No tool can predict truly random outcomes.")
            break
        
        else:
            print("❌ Invalid option")

if __name__ == "__main__":
    main()
