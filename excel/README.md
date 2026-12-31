# Excel and Sheets lab

Open Retail.xlsx in a version of Excel supporting XLOOKUP. Dashboard uses the full cleaned UCI customer sample. Raw shows the first 500 lines for inspection. The complete input is data/retail_raw.csv. Clean contains invoice totals after Python cleaning. The final December covers nine days. Compare complete months before making a seasonal claim.

1. On Practice, paste another Clean invoice into the yellow cell. All three formulas should agree. Change it to an unknown key and check the missing response. A lookup returns the first match, so invoice keys must be unique.
2. Select Clean B6:H3422. Insert a PivotTable on a new worksheet. Put country in Rows, frequency in Columns and gross in Values using Sum. Reconcile the grand total to Dashboard D8. Then add month as a filter, exclude December 2011 and compare the UK share. Use Count of invoice for order volume. Distinct buyers require distinct count in the data model.
3. Trace COUNTIFS and SUMIFS on Dashboard. The criterion uses yyyy-mm text to avoid mixing December in two different years. Formatting colours show relative monthly gross. Use Refresh All after updating a connected pivot.

## Power Query

Data > Get Data > From Text/CSV > retail_raw.csv > Transform. Promote headers once. Set identifiers to Text and InvoiceDate to Date/Time. Set Quantity to Whole Number and UnitPrice to Decimal with a dot decimal locale. Remove exact duplicates across all columns before dropping descriptions. Exclude null customers, invoice numbers beginning C, quantities and prices at or below zero. Add a custom column [Quantity] * [UnitPrice]. Group in Advanced mode by CustomerID, InvoiceNo and Country, summing that column and taking the minimum timestamp. Round each invoice to two decimals. Load to a new worksheet. Compare count and gross with Dashboard. Refresh replays these steps for a replacement CSV.

## Google Sheets

Import data/UCI_sessions.csv into a tab called Orders with comma separators and verify J is numeric. On a separate report enter a market in A2. Use the following in adjacent cells.

    =COUNTIFS(Orders!F2:F,A2)
    =SUMIFS(Orders!J2:J,Orders!F2:F,A2)
    =COUNTUNIQUE(FILTER(Orders!B2:B,Orders!F2:F=A2))
    =QUERY(Orders!A1:P,"select F, sum(J) group by F order by sum(J) desc label sum(J) 'Gross GBP'",1)

Place QUERY in an empty area with space below. Select its result and insert a bar chart. Add a filter view on Orders to inspect a market without changing other readers' views. Formula totals still use every matching row. Avoid sharing user-level data in public reports.
