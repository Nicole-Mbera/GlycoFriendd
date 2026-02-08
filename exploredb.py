"""
GlycoFriend - Database Explorer
================================
This script helps you explore and understand the data structure 
you created in Phase 1.
"""

import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

# Set up visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("=" * 70)
print("GLYCOFRIEND DATABASE EXPLORER")
print("=" * 70)

# Connect to database
conn = sqlite3.connect('glycofriend.db')

# =============================================================================
# 1. DATABASE OVERVIEW
# =============================================================================
print("\n[1] DATABASE STRUCTURE")
print("-" * 70)

# Get all tables
tables_query = """
SELECT name FROM sqlite_master 
WHERE type='table' 
ORDER BY name;
"""
tables = pd.read_sql(tables_query, conn)
print("Tables in database:")
for table in tables['name']:
    print(f"  → {table}")

# =============================================================================
# 2. PATIENT EVENTS TABLE
# =============================================================================
print("\n[2] PATIENT EVENTS (All logged activities)")
print("-" * 70)

events_df = pd.read_sql("SELECT * FROM patient_events ORDER BY datetime", conn)
print(f"Total events: {len(events_df)}")
print(f"\nEvent breakdown by category:")
print(events_df['event_category'].value_counts())

print(f"\nSample events:")
print(events_df[['datetime', 'event_category', 'event_type', 'value']].head(15))

# =============================================================================
# 3. GLUCOSE READINGS TABLE
# =============================================================================
print("\n[3] GLUCOSE READINGS")
print("-" * 70)

glucose_df = pd.read_sql("SELECT * FROM glucose_readings ORDER BY datetime", conn)
print(f"Total glucose readings: {len(glucose_df)}")
print(f"Date range: {glucose_df['datetime'].min()} to {glucose_df['datetime'].max()}")

stats = glucose_df['glucose_value'].describe()
print(f"\nGlucose Statistics:")
print(stats)

print(f"\nSample glucose readings:")
print(glucose_df[['datetime', 'glucose_value', 'reading_type']].head(10))

# =============================================================================
# 4. KEY INSIGHTS FROM THE DATA
# =============================================================================
print("\n[4] KEY DATA PATTERNS")
print("-" * 70)

# Find pre-meal and post-meal pairs
pre_post_query = """
SELECT 
    datetime,
    event_type,
    value as glucose_value
FROM patient_events
WHERE event_category = 'Glucose'
    AND (event_type LIKE 'Pre-%' OR event_type LIKE 'Post-%')
ORDER BY datetime;
"""

pre_post_df = pd.read_sql(pre_post_query, conn)
print("\nPre/Post Meal Glucose Pairs:")
print(pre_post_df.head(10))

# Calculate basic meal spikes
print("\nIdentifying glucose spikes after meals...")
breakfast_pre = events_df[events_df['event_type'] == 'Pre-breakfast glucose']['value'].mean()
breakfast_post = events_df[events_df['event_type'] == 'Post-breakfast glucose']['value'].mean()
lunch_pre = events_df[events_df['event_type'] == 'Pre-lunch glucose']['value'].mean()
lunch_post = events_df[events_df['event_type'] == 'Post-lunch glucose']['value'].mean()

print(f"\nAverage Glucose Changes:")
print(f"  Breakfast: {breakfast_pre:.1f} → {breakfast_post:.1f} (+{breakfast_post-breakfast_pre:.1f} mg/dL)")
print(f"  Lunch: {lunch_pre:.1f} → {lunch_post:.1f} (+{lunch_post-lunch_pre:.1f} mg/dL)")

# =============================================================================
# 5. DATA QUALITY METRICS
# =============================================================================
print("\n[5] DATA QUALITY ASSESSMENT")
print("-" * 70)

# Check for gaps in monitoring
glucose_df['datetime'] = pd.to_datetime(glucose_df['datetime'])
glucose_df = glucose_df.sort_values('datetime')
glucose_df['time_diff'] = glucose_df['datetime'].diff()

# Find gaps larger than 6 hours
large_gaps = glucose_df[glucose_df['time_diff'] > pd.Timedelta(hours=6)]
print(f"\nMonitoring gaps > 6 hours: {len(large_gaps)}")
if len(large_gaps) > 0:
    print("Gap details:")
    print(large_gaps[['datetime', 'time_diff']])

# Check missing values
print(f"\nMissing values check:")
print(f"  Events with NULL values: {events_df['value'].isna().sum()}")
print(f"  Glucose readings with NULL: {glucose_df['glucose_value'].isna().sum()}")

# =============================================================================
# 6. QUICK VISUALIZATIONS
# =============================================================================
print("\n[6] CREATING VISUALIZATIONS...")
print("-" * 70)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1: Glucose over time
ax1 = axes[0, 0]
glucose_plot = glucose_df.copy()
glucose_plot['datetime'] = pd.to_datetime(glucose_plot['datetime'])
ax1.plot(glucose_plot['datetime'], glucose_plot['glucose_value'], marker='o', linestyle='-', linewidth=2)
ax1.axhline(y=100, color='g', linestyle='--', alpha=0.5, label='Target: 100 mg/dL')
ax1.axhline(y=140, color='r', linestyle='--', alpha=0.5, label='High: 140 mg/dL')
ax1.set_title('Glucose Levels Over Time', fontsize=14, fontweight='bold')
ax1.set_xlabel('Date/Time')
ax1.set_ylabel('Glucose (mg/dL)')
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='x', rotation=45)

# Plot 2: Distribution of glucose values
ax2 = axes[0, 1]
ax2.hist(glucose_df['glucose_value'], bins=15, edgecolor='black', alpha=0.7, color='skyblue')
ax2.axvline(glucose_df['glucose_value'].mean(), color='red', linestyle='--', 
            linewidth=2, label=f'Mean: {glucose_df["glucose_value"].mean():.1f}')
ax2.set_title('Glucose Distribution', fontsize=14, fontweight='bold')
ax2.set_xlabel('Glucose (mg/dL)')
ax2.set_ylabel('Frequency')
ax2.legend()
ax2.grid(True, alpha=0.3)

# Plot 3: Event types breakdown
ax3 = axes[1, 0]
event_counts = events_df['event_category'].value_counts()
colors = ['#FF9999', '#66B2FF', '#99FF99', '#FFCC99']
ax3.bar(event_counts.index, event_counts.values, color=colors, edgecolor='black', alpha=0.8)
ax3.set_title('Event Types Logged', fontsize=14, fontweight='bold')
ax3.set_xlabel('Event Category')
ax3.set_ylabel('Count')
ax3.grid(True, alpha=0.3, axis='y')

# Plot 4: Pre vs Post meal glucose
ax4 = axes[1, 1]
meal_types = ['Breakfast', 'Lunch', 'Supper']
pre_values = [breakfast_pre, lunch_pre, 
              events_df[events_df['event_type'] == 'Pre-supper glucose']['value'].mean()]
post_values = [breakfast_post, lunch_post, 
               events_df[events_df['event_type'] == 'Post-supper glucose']['value'].mean()]

x = range(len(meal_types))
width = 0.35
ax4.bar([i - width/2 for i in x], pre_values, width, label='Pre-meal', color='lightblue', edgecolor='black')
ax4.bar([i + width/2 for i in x], post_values, width, label='Post-meal', color='salmon', edgecolor='black')
ax4.set_title('Pre vs Post Meal Glucose', fontsize=14, fontweight='bold')
ax4.set_xlabel('Meal')
ax4.set_ylabel('Glucose (mg/dL)')
ax4.set_xticks(x)
ax4.set_xticklabels(meal_types)
ax4.legend()
ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('phase1_data_visualization.png', dpi=150, bbox_inches='tight')
print("✓ Visualization saved to: phase1_data_visualization.png")

conn.close()

print("\n" + "=" * 70)
print("EXPLORATION COMPLETE!")
print("=" * 70)
print("\n📊 Key Takeaways:")
print("  1. You have a clean, normalized database ready for analysis")
print("  2. The data shows clear meal-related glucose patterns")
print("  3. You can now move to Phase 2: Statistical Analysis")
print("\n💡 Next Steps:")
print("  → Calculate glycemic deltas for each meal")
print("  → Compute glucose variability metrics")
print("  → Build correlation matrices between events and glucose")
print("=" * 70)