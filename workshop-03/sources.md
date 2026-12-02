# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: the American Community Survey 5-year estimates
- the fields: county name, total population, and median household income
- the places: counties in California
- who is asking: me, identified by my API key

Section 3, the USAFacts connector. You expect the request to name:

- the source: the government agency
- the places: California counties
- the years: most recent year

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two
   values?

## Source notes

### Census API: California county population and income

1. Which method did the pull use?

   The Census Data API, called from the Python script

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Census Bureau, American Community Survey 5-year
     estimates
   - Fields: county name, total population, and median household income
   - URL: https://api.census.gov/data/2024/acs/acs5
   - Date pulled: 2026-12-01
   - Exact request, with the key replaced by KEY:
     
     https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY
     

     To repeat it from the repo root, run
     `.venv/Scripts/python workshop-03/pulls/census_counties.py`.
     The script picks the newest ACS 5-year release, so once a newer
     one is published it will pull that instead. To get these exact
     numbers again, use the request above with 2024 in it.
   - Key check (2026-12-01): `workshop-03/pulls/check_key.py` searched every file Git would commit (tracked and untracked) and all 11 commits in the history for the exact `CENSUS_API_KEY` value; it was not found anywhere, and `.env` is ignored by `.gitignore` and has never been committed.

3. Why did this method fit this data?

   The Census Bureau publishes these numbers itself, and its API returns the fields and places for every county in California. 
   The request can be written down and repeated, and the script saves the rows straight to a CSV, and the key
   stays in .env instead of the code or the chat

4. Did the rows pass through your agent on the way to the file?

   No, the script got the rows and wrote them to the CSV itself. The agent only ran the script, andfter the file was written, the agent
   printed the header and the first three rows to check it. So those rows passed through the agent, but after they reached the file.

5. What did you compare to check the data, and what were the two
   values?

   The number of rows in the file against the number of counties in California. 58 rows in the CSV and California has 58 counties.

### USAFacts connector: monthly unemployment rate, California and United States

1. Which method did the pull use?

   The USAFacts connector, `bls` source (U.S. Bureau of Labor
   Statistics), one `getSeriesData` call for two series.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Bureau of Labor Statistics. California:
     `LASST060000000000003`, "Unemployment Rate: California (S)", Local
     Area Unemployment Statistics. United States: `LNS14000000`,
     "(Seas) Unemployment Rate", Current Population Survey. Both
     seasonally adjusted. The file keeps the last 24 months, November
     2024 to October 2026.
   - URL (the citation's public URL):
     https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026
   - Date pulled: 2026-12-01 (the citation's `date_accessed`).
   - Exact request (the tool arguments):

     ```
     call_source_tool {
       "source_id": "bls",
       "tool_name": "getSeriesData",
       "arguments": {
         "seriesid": ["LASST060000000000003", "LNS14000000"],
         "startyear": "2024",
         "endyear": "2026",
         "catalog": true
       }
     }
     ```

     This returns January 2024 to October 2026. The file keeps November
     2024 to October 2026. The California series ID came from
     `searchSeries` with `{"query": "unemployment rate California",
     "survey": "la", "limit": 10}`. The national ID is listed in the
     connector's BLS guide.

3. Why did this method fit this data?

   BLS produces these numbers and the connector reaches BLS directly. It returns a citation naming the publisher and a public URL so it can be traced. 
   Each series also has an exact ID, so the request can be repeated. No script or API key was needed.

4. Did the rows pass through your agent on the way to the file?

   Yes, the connector returned the rows to the agent, and the agent typed them into the CSV so no script wrote the file.

5. What did you compare to check the data, and what were the two
   values?

   The file was checked for completeness with 24 months for each place. November 2024 to October 2026, with October 2025 empty for both. 
   BLS returned "-" for that month with the footnote "Data unavailable due to the 2025 lapse in appropriations."

### Firecrawl: largest U.S. public companies by revenue

1. Which method did the pull use?

   Firecrawl's scrape tool (`firecrawl_scrape`), one call. The result
   was too large to show, so Firecrawl saved it to a file. That file was
   copied unchanged to `workshop-03/data/largest_companies_scrape.json`,
   and `workshop-03/pulls/largest_companies.py` turned it into the CSV.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: Wikipedia, "List of largest companies in the United States
     by revenue", first table, "List of the largest public / publicly
     traded companies" (100 companies; the page says the figures are from
     the 2025 _Fortune_ 500, mostly fiscal year 2024).
   - URL: https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue
   - Page revision: 1354288064, saved 2026-05-15 13:37 UTC. This was the
     live revision when Firecrawl cached the page, and its first table
     matches the original scrape row for row (checked 2026-12-01).
     Permanent link:
     https://en.wikipedia.org/w/index.php?title=List_of_largest_companies_in_the_United_States_by_revenue&oldid=1354288064
   - Date pulled: 2026-12-01. Firecrawl served a cached copy of the page
     fetched 2026-12-01 03:31 UTC (scrape ID
     `01a233e3-175b-732d-b2f0-4bddc801590e`, 1 credit).
   - Exact request:

     ```
     firecrawl_scrape {
       "url": "https://en.wikipedia.org/w/index.php?title=List_of_largest_companies_in_the_United_States_by_revenue&oldid=1354288064",
       "formats": ["markdown"],
       "onlyMainContent": true,
       "maxAge": 0
     }
     ```

     Then save the result as
     `workshop-03/data/largest_companies_scrape.json` and run, from the
     repo root, `.venv/Scripts/python workshop-03/pulls/largest_companies.py`.
     The `oldid` in the URL fixes the page revision, so later edits to the
     article don't change the result. `"maxAge": 0` makes Firecrawl fetch
     the page fresh instead of serving a cached copy.

3. Why did this method fit this data?

   The table exists as a web page. There is no API or connector for it, so a scraper is the way to get it. Firecrawl returns the page
   as markdown, which keeps the table's rows and columns, and a short script can turn that into a CSV.

4. Did the rows pass through your agent on the way to the file?

   No, the scrape result was too large so Firecrawl saved it to a file. The agent copied that file and ran a script that wrote the CSV. 
   The agent printed only the table heading, and the first rows and the last rows to check the result after the file was written.

5. What did you compare to check the data, and what were the two
   values?

   Walmart's total revenues ended January 31, 2025 and the CSV says 680,985, and the 10-K says 680,985 so they match. The 10-K figure is from the Consolidated
   Statements of Income in Walmart's newest 10-K.

### Firecrawl: RX 9070 XT monthly price history (BestValueGPU)

1. Which method did the pull use?

   Firecrawl's scrape tool (`firecrawl_scrape`), one call. The result
   came back to the agent, and the agent typed the monthly table into
   `workshop-03/data/rx9070xt_price_history.csv`.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: BestValueGPU, "RX 9070 XT Price History & Tracker (US)",
     table "RX 9070 XT Price History Table": the typical (median) lowest
     daily price in each month, new on Newegg and used on eBay, with the
     change from the previous month in dollars. 22 months, March 2025 to
     December 2026. New prices start in March 2026. December 2026 was one
     day old when pulled.
   - URL: https://bestvaluegpu.com/history/new-and-used-rx-9070-xt-price-history-and-specs/
   - Date pulled: 2026-12-01 (scrape ID
     `01a2341d-826f-7598-919a-b32279b55d7f`, 1 credit).
   - Exact request:

     ```
     firecrawl_scrape {
       "url": "https://bestvaluegpu.com/history/new-and-used-rx-9070-xt-price-history-and-specs/",
       "formats": ["markdown"],
       "onlyMainContent": true,
       "maxAge": 0
     }
     ```

     The page is updated daily and keeps no dated versions, so a later
     pull returns the table as it stands that day, and the December 2026
     row will change as the month fills in.

3. Why did this method fit this data?

4. Did the rows pass through your agent on the way to the file?

5. What did you compare to check the data, and what were the two
   values?

## A source I checked

**Company and question.** AMD: how do retail prices for AMD Radeon
graphics cards compare with similar Nvidia GeForce cards?

**Data I wanted.** Retail prices for graphics cards, by model, over
time.

**Places I looked at** (checked 2026-12-01, no data collected):

- **Kaggle, "NVIDIA & AMD GPUs Full Specs"**,
  https://www.kaggle.com/datasets/alanjo/graphics-card-full-specs.
  Form: CSV download (`gpu_specs_v6.csv`, `gpu_specs_v7.csv`), CC0
  license. Source: "Web scraped from TechPowerUp, sourced from NVIDIA,
  AMD and Intel official websites." It holds specs (maker, model,
  release year, memory, clock speeds, shader counts), not prices. The
  release years it shows end in 2023, and it was last updated two years
  ago.
- **PCPartPicker, Video Card Price Trends**,
  https://pcpartpicker.com/trends/price/video-card/. Form: charts on a
  web page, one per card series (Radeon, GeForce, Arc), average and
  min/max price in USD over the last 18 months. No download or API.
  Source: "Data is aggregated from retailers listed on PCPartPicker that
  allow price tracking. Prices includes promos, coupons, rebates, and
  shipping costs (when available)."
- **BestValueGPU**, https://bestvaluegpu.com/. Form: a comparison table
  on a web page, with a price-history page per card. No download or API.
  Source: "prices from Amazon, Newegg, B&H Photo, Best Buy and eBay",
  "updated twice a day".

**Which I'd use and why.** I'd use BestValueGPU. It was the only one a scrape could collect each card's price-history. It has a monthly table as text, with new prices and used prices in separate columns. For the RX 9070 XT that gave 22 months of used prices and 10 months of new prices. It missess one
card per page, so comparing AMD with Nvidia means a scrape for each card. The page also keeps no dated versions, so a later pull can't return the same table. I first picked PCPartPicker, but its scrape returned no prices. I'd still use its charts to check a few months. The Kaggle dataset has no prices so I'd use it only to match similar AMD and Nvidia cards by specs.

## Which method first
The source I'd use first is BestValueGPU Price Trends. It shows average and min/max prices in USD for the last 18 months, but only as charts on a web page, with no download or API. Because there's no API, I'd try a Firecrawl scrape first. The risk is that the numbers might be off since the values are in charts. To check them, I'd compare one card's price in one month against BestValueGPU's price history. These prices are public so nothing has to stay away from my agent, but the scraped rows would still go straight to a file.