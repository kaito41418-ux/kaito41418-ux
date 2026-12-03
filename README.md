# Reading a monthly property register

HM Land Registry published its October 2026 Price Paid Data for England and Wales on 27 November. The update CSV contained **95,542 rows**. Its final field identifies what happened to each record.

| Record status | Rows |
| --- | ---: |
| A · added | 90,316 |
| C · changed | 3,818 |
| D · deleted | 1,408 |

Of the 90,316 additions, 21,445 had an October transfer date (23.74%). Another 24,959 had a September transfer date, 29,185 came from January through August, and 14,727 predated 2026. The October release is one snapshot. Later files can add October sales or correct an earlier record.

![Horizontal bar chart of additions by transfer month. Before 2026, 14,727. January–August, 29,185. September, 24,959. October, 21,445.](transfer-months.png)

## Reproduce

Download the monthly change CSV linked by the [official release](https://www.gov.uk/government/statistical-data-sets/price-paid-data-october-2026). The link points to a rolling file. Compare its SHA-256 to the value in [the October aggregate](october-2026.json) before comparing the counts. The aggregate contains no addresses or individual records.

Run `python count_release.py PATH_TO_CSV 2026-10` with Python 3.11+. To recreate the figure from the saved aggregate, run `python chart.py` with Matplotlib installed. The row counts were also independently checked against a SQLite table with the transaction identifier as its primary key.

The transfer date is the date a sale was completed. The publication month identifies the update in which the record appears. Keep both dates when saving successive releases. The count of October-dated additions can rise in subsequent updates. A transaction status change can remove or revise a previously counted record. [HM Land Registry field and record-status guide](https://www.gov.uk/guidance/about-the-price-paid-data)

Contains HM Land Registry data © Crown copyright and database right 2026. This data is licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [HM Land Registry conditions](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads#using-or-publishing-our-price-paid-data)
