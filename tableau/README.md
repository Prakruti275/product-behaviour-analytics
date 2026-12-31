# Packaged Tableau project

Open [Product.twbx](Product.twbx) with Tableau Reader or Desktop. The package includes three SQL snapshots and six worksheets. The simulated dashboard shows visits reaching each stage, unique users by channel and mean observed seconds by device. The real dashboard compares monthly gross, unique buyers by market and mean order by frequency band. December 2011 only covers nine days. The source CSVs are embedded under Data. Both dashboard tabs and all six charts were checked in Tableau Reader. Maximize Reader to give the market labels more space.

[Walkthrough and regeneration](../BI-START.md). The following authoring exercise extends the packaged views with interactive controls and cohort calculations.

# Tableau authoring lab

Tableau turns dimensions into groupings and measures into aggregated marks. Use a local workbook in Tableau Desktop or another available Tableau authoring environment. Avoid publishing extracts to a public service.

1. Connect to Text File and select Simulation_sessions.csv. Check uid and sid are string dimensions, day is Date, amount and seconds are numeric measures. Set week start to Monday. Create a worksheet with continuous DAY(day) across Columns and COUNTD(uid) on Rows. Use a line mark and add country and device filters.
2. Create the following calculated fields individually.

       Converted = COUNTD(IF [buyer]=1 THEN [uid] END)/COUNTD([uid])
       First week = { FIXED [uid] : MIN(DATETRUNC('week',[day])) }
       Age = DATEDIFF('week',[First week],DATETRUNC('week',[day]))
       Cohort size = { FIXED [First week] : COUNTD([uid]) }
       Retention = COUNTD([uid])/MIN([Cohort size])
       Complete = DATEADD('day',6,DATETRUNC('week',[day])) <= { FIXED : MAX([day]) }

3. Place discrete First week on Rows, discrete Age on Columns, Retention on Colour and Label and Complete=True on Filters. Use square marks. FIXED executes before ordinary dimension filters. Add device and country to context for matching denominators. Keep date off this sheet to preserve entry history. Check the first column equals 100%.
4. Make an integer parameter Minimum users, starting at 100. Create Keep market as COUNTD([uid]) >= [Minimum users]. Put channel on Rows, Converted on Columns and Keep market=True on Filters. Show parameter control. Compare rank with user volume in tooltips.
5. Add Simulation.csv as a separate data source. Put action on Rows and COUNTD(sid) on Columns, manually order visit, view, cart, checkout, purchase. Validate that no later bar exceeds an earlier one. Use uid instead of sid to study reach.
6. Build a tiled dashboard with filters above the trend, channel bars left and cohort grid right. Add a select action from channel bars to the trend and grid, clearing to all values. Check the action filter context before interpreting retention. Use a second dashboard for the funnel.
7. Create three story points showing the full trend, the largest loss and the proposed test. State the simulated provenance on every dashboard. As an exercise replace conversion with AVG(seconds) and explain why the best channel might change.
