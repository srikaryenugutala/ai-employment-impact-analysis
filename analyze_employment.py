import csv
from collections import defaultdict
import matplotlib.pyplot as plt

# ---------- Load data ----------
jobs_by_sector_year = defaultdict(dict)
risk_by_sector = {}

with open("employment_data.csv", "r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        year = int(row["year"])
        sector = row["sector"]
        jobs = float(row["jobs_thousands"])
        risk = row["ai_exposure_risk"]

        jobs_by_sector_year[sector][year] = jobs
        risk_by_sector[sector] = risk

years = sorted({y for sector_data in jobs_by_sector_year.values() for y in sector_data})
sectors = list(jobs_by_sector_year.keys())

# ---------- Calculate change over time ----------
change_by_sector = {}
for sector in sectors:
    first_year = min(jobs_by_sector_year[sector].keys())
    last_year = max(jobs_by_sector_year[sector].keys())
    start = jobs_by_sector_year[sector][first_year]
    end = jobs_by_sector_year[sector][last_year]
    percent_change = ((end - start) / start) * 100
    change_by_sector[sector] = percent_change

# ---------- Build report ----------
report_lines = []
report_lines.append("AI & EMPLOYMENT TRENDS REPORT")
report_lines.append("=" * 35)
report_lines.append(f"\nData Range: {min(years)} - {max(years)}")

report_lines.append("\nJob Change by Sector:")
for sector, change in sorted(change_by_sector.items(), key=lambda x: x[1]):
    direction = "declined" if change < 0 else "grew"
    report_lines.append(f"  {sector} ({risk_by_sector[sector]} AI risk): {direction} {abs(change):.1f}%")

# Group by risk level
risk_groups = defaultdict(list)
for sector, risk in risk_by_sector.items():
    risk_groups[risk].append(change_by_sector[sector])

report_lines.append("\nAverage Change by AI Exposure Risk:")
for risk in ["High", "Medium", "Low"]:
    if risk in risk_groups:
        avg_change = sum(risk_groups[risk]) / len(risk_groups[risk])
        report_lines.append(f"  {risk} risk sectors: {avg_change:+.1f}% average change")

most_declined = min(change_by_sector, key=change_by_sector.get)
most_grown = max(change_by_sector, key=change_by_sector.get)

report_lines.append("\nKey Insights:")
report_lines.append(f"  Most Declined Sector: {most_declined} ({change_by_sector[most_declined]:.1f}%)")
report_lines.append(f"  Most Grown Sector: {most_grown} ({change_by_sector[most_grown]:+.1f}%)")

report_text = "\n".join(report_lines)
print(report_text)

with open("employment_report.txt", "w") as f:
    f.write(report_text)

# ---------- Charts ----------
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Line chart: jobs over time by sector
colors = {"High": "#c62828", "Medium": "#f9a825", "Low": "#2e7d32"}
for sector in sectors:
    sector_years = sorted(jobs_by_sector_year[sector].keys())
    sector_jobs = [jobs_by_sector_year[sector][y] for y in sector_years]
    axes[0].plot(sector_years, sector_jobs, marker="o", label=sector,
                 color=colors[risk_by_sector[sector]])

axes[0].set_title("Jobs Over Time by Sector")
axes[0].set_ylabel("Jobs (thousands)")
axes[0].set_xlabel("Year")
axes[0].legend(fontsize=8)

# Bar chart: percent change by sector, colored by risk
sorted_sectors = sorted(change_by_sector, key=change_by_sector.get)
changes = [change_by_sector[s] for s in sorted_sectors]
bar_colors = [colors[risk_by_sector[s]] for s in sorted_sectors]

axes[1].barh(sorted_sectors, changes, color=bar_colors)
axes[1].set_title("% Job Change by Sector (2020-2025)")
axes[1].set_xlabel("% Change")
axes[1].axvline(0, color="black", linewidth=0.8)

plt.tight_layout()
plt.savefig("employment_charts.png", dpi=150)
print("\nCharts saved to employment_charts.png")
print("Full report saved to employment_report.txt")

plt.show()
