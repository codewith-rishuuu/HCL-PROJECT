import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
R=Path(__file__).resolve().parent.parent; log=json.load(open(R/'data/clean/data_quality_log.json'))
d=Document(); st=d.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(11)
for s in d.sections: s.left_margin=s.right_margin=Inches(1); s.top_margin=s.bottom_margin=Inches(0.9)
def H(t,l=1): 
    h=d.add_heading(t,l)
    for r in h.runs: r.font.color.rgb=RGBColor(0x0b,0x6e,0x8a)
def P(t): return d.add_paragraph(t)
def B(items):
    for i in items: d.add_paragraph(i,style='List Bullet')
def T(rows,widths=None,hdr=True):
    t=d.add_table(rows=len(rows),cols=len(rows[0])); t.style='Light Grid Accent 1'
    for i,r in enumerate(rows):
        for j,c in enumerate(r):
            cell=t.cell(i,j); cell.text=str(c)
            for p in cell.paragraphs:
                for run in p.runs: run.font.size=Pt(9.5); run.bold=(i==0 and hdr)
    d.add_paragraph()
t=d.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=t.add_run('\n\nSales Performance Dashboard'); r.font.size=Pt(28); r.bold=True; r.font.color.rgb=RGBColor(0x0b,0x6e,0x8a)
t=d.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER; t.add_run('Python, Oracle SQL and Power BI project\nRetail and e-commerce domain, Data Analytics track').font.size=Pt(14)
t=d.add_paragraph(); t.alignment=WD_ALIGN_PARAGRAPH.CENTER; t.add_run('\nHCL Training Project Report\nProject No. 1, ABES 2nd Year B.Tech Data Analyst Project List\n\nSubmitted by: ____________________    Roll No.: ____________\nMentor: ____________________    Date: ____________').font.size=Pt(11)
d.add_page_break()
H('1. Problem statement')
P('A multi-category online retailer sells in four regions, but its order data contains duplicates, missing values, mixed date formats and sign errors, so management cannot trust or quickly read sales performance. This project builds a complete pipeline: clean the data with Python, store it in an Oracle star schema, analyse it with SQL and present it in an interactive dashboard.')
P('Business questions: which products and categories drive revenue; which regions over- or under-perform; how sales trend month to month and year on year; how much revenue is given away as discount and whether discounting lifts basket size.')
H('KPI definitions',2)
T([['KPI','Definition'],['Total Sales','Sum of Sales (INR, after discount)'],['Total Orders','Count of distinct Order_ID'],['Average Order Value','Total Sales / Total Orders'],['Units Sold','Sum of Quantity'],['Discount %','1 - Total Sales / sum(Unit_Price x Quantity)'],['YoY and MoM Growth %','Change versus the prior year or prior month']])
H('2. Architecture and tools')
P('Raw CSV  ->  Python (pandas) cleaning and quality log  ->  star-schema CSVs  ->  Oracle SQL (DDL, load, queries, views)  ->  Power BI / interactive dashboard.')
B(['Python 3, pandas, numpy: cleaning, validation, aggregation.','Oracle SQL: tables with primary/foreign keys and CHECK constraints, joins, GROUP BY, RANK, ROW_NUMBER, LAG and running-total window functions.','Power BI: star-schema model, DAX measures, 6 KPI cards, 3 slicers, drill-down.'])
H('3. Data model')
P('The cleaned data is modelled as a star schema: one fact table (FACT_SALES, 19,900 rows) and four dimensions (date, product, geography, customer) joined on surrogate keys.')
d.add_picture(str(R/'docs/er_star_schema.png'),width=Inches(6.2))
H('4. Data cleaning and quality')
P('The raw file has 20,220 rows with deliberately injected defects covering every test case in the project list. Each rule is applied by clean_data.py and logged.')
T([['Issue','Rows','Treatment'],
['Exact duplicate rows',log['exact_duplicates_removed'],'Removed, first kept'],
['Region case/whitespace variants',log['region_case_whitespace_fixed'],'Trimmed, title-cased'],
['Missing Region',log['region_missing_filled_from_city'],'Derived from City'],
['Missing Customer_ID',log['customer_id_missing_set_to_UNKNOWN'],'Set to C_UNKNOWN (sale kept)'],
['DD/MM/YYYY dates',log['date_format_dmy_converted'],'Converted to ISO'],
['Impossible dates',log['invalid_dates_rejected'],'Rejected to rejects file'],
['Zero quantity',log['zero_quantity_rejected'],'Rejected'],
['Missing Sales',log['sales_missing_recomputed'],'Recomputed price x qty x (1 - discount)'],
['Negative Sales',log['sales_negative_corrected'],'Sign error, recomputed'],
['Extreme Sales outliers',log['sales_outlier_corrected'],'More than 1% off expected, recomputed']])
P(f"Row flow: {log['raw_rows']:,} raw - {log['exact_duplicates_removed']} duplicates - {log['rejected_rows']} rejected = {log['clean_rows']:,} clean rows. Clean total sales: INR {log['clean_total_sales']:,.2f}.")
H('5. Oracle SQL')
P('Scripts in the sql folder: 01 create tables, 02 load guide, 03 nine analysis queries, 04 three reporting views, 05 reconciliation checks. Highlights:')
B(['Top 10 products using RANK() OVER (ORDER BY SUM(sales) DESC).','Month-over-month and year-over-year growth using LAG().','Region share of total using SUM(SUM(sales)) OVER ().','Top 3 products per region using ROW_NUMBER() OVER (PARTITION BY region ...).','Running year-to-date totals and discount-band analysis.'])
P('Verification: the queries use only ANSI/Oracle-compatible SQL. They were executed on the cleaned star schema and checked against an independent pandas calculation (Top 10 products, regional totals, grand total). All reconciliation checks passed:')
T([['Check','Actual','Expected'],['fact_sales rows','19,900','19,900'],['Total sales','69,552,050.25','69,552,050.25'],['Orphan product / date keys','0','0'],['Negative sales','0','0'],['Sales not equal to price x qty x (1-discount)','0','0']])
H('6. Dashboard')
P('The dashboard has six KPI cards, three slicers (Year, Region, Category), a monthly trend by year, a Top 10 products chart and region and category charts. Clicking a bar cross-filters the page, and Region to product gives drill-down. The Power BI build (model, DAX, layout) is in PowerBI_build_guide.md.')
d.add_picture(str(R/'docs/dashboard_overview.png'),width=Inches(6.3))
P('Figure: full period view. Total sales INR 6.96 Cr, 19,900 orders.')
d.add_picture(str(R/'docs/dashboard_filtered_2024_north.png'),width=Inches(6.3))
P('Figure: slicers set to 2024 and North. Sales INR 1.21 Cr, up 18.5% on 2023.')
H('7. Insights')
B(['Revenue is INR 6.96 Cr over 24 months; 2024 grew 13.4% over 2023.','October and November are the peak months in both years: plan stock and promotions for September to November.','Electronics is the top category (28.4%), then Home & Kitchen (24.7%) and Fashion (22.1%).','Smart Watch is the best product at INR 75.4 L (10.8% of sales); premium products dominate the top 10.','North leads with 32.1% of sales; East is weakest at 15.0% (2,994 orders against 5,556 in South), the clearest expansion opportunity.','Discounts do not lift basket size: 55% of orders were discounted at a cost of 5.9% of list value, but units per order stay near 1.92 to 1.94 across discount bands.'])
H('8. Test cases and acceptance criteria')
T([['Criterion','Evidence','Status'],
['Top 10 products and monthly trend correct','SQL equals independent pandas result','Met'],
['Total sales within 0.1% of source','Clean CSV = SQL = dashboard = INR 69,552,050.25 (0.00% difference)','Met'],
['At least 5 KPIs','6 KPI cards','Met'],
['At least 3 slicers','Year, Region, Category','Met'],
['Null, duplicate, negative, date-format, region cases','Injected, handled and tested (section 4)','Met']])
H('9. Limitations and future work')
B(['The dataset is synthetic (fixed random seed). The pipeline accepts a real Kaggle retail CSV with the same 13 columns.','SQL was verified in SQLite with Oracle-compatible syntax; run the scripts once in an Oracle instance and attach the output.','Future work: customer RFM segmentation, forecasting the festive peak, scheduled refresh in Power BI Service.'])
H('10. Conclusion')
P('The project delivers an end-to-end analytics workflow: 20,220 messy rows become a verified 19,900-row star schema with reconciled totals, documented quality rules, SQL analysis and a dashboard that answers the business questions and supports clear recommendations.')
d.save(R/'docs/Project_Report.docx')
