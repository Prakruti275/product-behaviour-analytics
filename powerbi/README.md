# Main Power BI project

For the ready-to-view report open [Product.pbix](Product.pbix). The source workflow follows.

Open [Product.pbip](Product.pbip) and select Home > Refresh. This is a seven-page project with embedded local snapshots, a TMSL semantic model, Power Query and 21 DAX measures. See [report-measures.dax](report-measures.dax) for the exact model calculations. Visits filters Journey via a one-to-many sid relationship. Orders is intentionally disconnected. Use the full 16-week simulation for retention. Later weeks include only cohorts with sufficient observation time. An aggregate rate weights by eligible cohort size. Rows with no returns may be absent from the detailed table.

[Walkthrough and regeneration](../BI-START.md). The older manual exercise below uses a separate star model. Its measures.dax file targets that lab only.

# Power BI Desktop build lab

Power BI combines a refreshable import, a relationship model and measures evaluated in each visual's filter context. Use the simulation for all six pages. Keep real invoice reporting in a separate report to avoid accidental pooling. This is a design and DAX exercise requiring Desktop.

## Prepare a star

1. Get Data > Text/CSV > Simulation_sessions.csv > Transform Data. Name it Visits. Keep sid and uid as text, day as date, ts and end as date/time, amount as fixed decimal, seconds and buyer as whole numbers. Trim category labels. Group a reference by sid and count rows. Investigate any count other than one before loading. Disable load on the audit reference.
2. Import Simulation.csv as Actions. Keep sid, uid, ts and action. In Power Query merge Actions with Visits on sid using Left Outer. Expand day, device, platform, channel and country. This assigns each event its session start date. Count unmatched records and stop if any remain. Do not expand amount from Visits.
3. Reference Visits for each of Devices (device only), Channels (channel only), Markets (country only) and People (uid and segment). Remove duplicate rows in each. Close & Apply. Create Calendar using measures.dax, mark as date table. Disable automatic duplicate relationships.
4. Model view should show two fact tables at different grains. Link each dimension key and Calendar[Date] one-to-many, single direction, to matching columns on both facts. Use People[uid] for user filters. Avoid a direct fact-to-fact relationship. Create WeekStart, Cohort and Age on Visits in order, then Stage on Actions. Sort Actions[action] by Stage. If Desktop detects circular sorting, instead create Stage in Power Query using List.PositionOf({"visit","view","cart","checkout","purchase"},[action])+1.
5. Paste each remaining measure separately using New measure. Format rates as percentages and Gross as GBP. Use a navy page heading on a white canvas. Add synced slicers for Calendar[Date], Devices[device], Markets[country] and People[segment]. Keep date context on the trend. Rolling measures here include history before slicer start. The Streamlit view truncates history to its selected range.

## Build and validate

|Page|Top row|Lower half and interaction|
|---|---|---|
|Executive|Cards for Users, Sessions, Conversion and Gross|Line of Users, WAU and MAU by Date. Add year, month and day hierarchy with drill enabled.|
|Engagement|Mean seconds, Frequency and Stickiness at selected end|Clustered bars by device and table of platform and mean seconds. Select a device to cross-filter.|
|Conversion|Sessions and Buyers|Funnel by action with Reached. Matrix by action with Drop. Check 11,447 starts and 1,770 purchase sessions.|
|Retention|Cohort size and week index|Matrix with Cohort rows, Age columns, Retained values and blue background scale. Keep full date history here and exclude incomplete weeks.|
|Features|Reach and Adoption|Horizontal bars by action sorted by adoption. Add device and channel tooltips.|
|Acquisition|Users, conversion and gross|Scatter with users on x and conversion on y, channel as detail and gross as size. Drill through on Channels[channel] to an engagement detail page with Back button.|

Cohort here means first full-history visit. Restrict the retention page to complete dates, remove date slicer sync there and compare week zero with 100%. Missing age groups can appear blank even for a complete week with no returns. Add a separate age dimension to densify if needed. Compare 4,000 users and 31.1% conversion at full scope. A user may trigger multiple stages, so never sum reach across them.

