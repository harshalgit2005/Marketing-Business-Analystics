# PureCart Marketing Analytics — Diagnosing a Conversion & Engagement Decline

> **Isolated an 18.5% → 4.3% conversion swing to a seasonal demand gap, and traced a 31% negative/mixed-negative review share to pricing perception and unclear product instructions — turning a "why are sales down" question into four owner-assigned actions.**

**Harshal Saudagar**
Data Analyst | Python | SQL | Power BI | Machine Learning

[LinkedIn](https://www.linkedin.com/in/harshalsaudagar/) • [GitHub](https://github.com/harshalgit2005) • [Portfolio](https://harshalgit2005.github.io/portfolio/) • [Email](mailto:harshalsaudagar864@gmail.com)

---

## 1. Business Context

**PureCart** is an online sporting-goods retailer that increased its digital marketing spend but saw customer engagement and conversion rates trend downward across the year. Leadership needed to know *where* in the funnel — awareness, engagement, or post-purchase experience — the drop-off was concentrated before committing more budget.

Working as the Data Analyst on this engagement, I was asked to pull together customer, product, marketing-engagement, campaign, and review data into a single view, quantify where performance was actually being lost, and hand marketing, content, and customer-experience teams a specific, numbers-backed action list rather than a general health check.

---

## 2. Business Questions

1. Which marketing campaigns and content types generate the strongest engagement?
2. Which factors are associated with higher or lower conversion rates?
3. Which products and customer segments contribute most to sales performance?
4. What are customers saying about PureCart's products, and how does sentiment relate to star ratings?

---

## 3. Data

| Attribute | Detail |
|---|---|
| **Source** | SQL Server relational database (`PortfolioProject_MarketingAnalytics`) seeded from PureCart's customer, product, campaign, engagement, and review exports |
| **Time span** | Jan 2023 – Dec 2025 (3 full years), sliced by year/month in the dashboard |
| **Volume** | 1,363 customer reviews · 2.98M social views / 458K clicks / 73.6K likes in 2024 alone · 25 products across 3 price tiers · full customer journey log (View → Click → Drop-off → Purchase) |
| **Grain** | Mixed — see schema table below |

### Schema

| Table | Grain | Key Fields |
|---|---|---|
| `dim_customers` | One row per customer | CustomerID, Name, Email, Gender, Age, GeographyID |
| `dim_geography` | One row per location | GeographyID, Country, City |
| `dim_products` | One row per product | ProductID, ProductName, Price, PriceCategory (Low/Medium/High) |
| `fact_customer_journey` | One row per journey event | JourneyID, CustomerID, ProductID, VisitDate, Stage, Action, Duration |
| `fact_customer_reviews` | One row per review | ReviewID, CustomerID, ProductID, ReviewDate, Rating, ReviewText |
| `fact_engagement_data` | One row per content interaction | EngagementID, ContentID, CampaignID, ProductID, ContentType, Views, Clicks, Likes, EngagementDate |

Tables join on `CustomerID`, `ProductID`, and `GeographyID` — see the [data model note](#data-model) below.

<a name="data-model"></a>
**Data model:** `dim_geography → dim_customers → fact_customer_reviews → dim_products`, with `fact_engagement_data` (rolled up from marketing campaigns) joining to `dim_products` independently to connect content performance back to product-level conversion.

---

## 4. Methodology

| Step | What I did | Why this approach over the alternatives |
|---|---|---|
| **Data cleaning (SQL)** | De-duplicated `fact_customer_journey` using `ROW_NUMBER() OVER (PARTITION BY ...)`, imputed missing `Duration` values with the same-day average via a windowed `AVG() OVER`, split a combined `ViewsClicksCombined` field into separate Views/Clicks columns with `LEFT`/`CHARINDEX`, and standardized free-text fields (`Socialmedia` → `Social Media`, whitespace collapsing in review text) | Cleaning at the SQL layer keeps every transformation reproducible and auditable against the source tables, rather than buried in a notebook — anyone can re-run the `.sql` files against the DB and get the same result |
| **Business-question SQL** | Wrote segment, product, geography, and campaign aggregation queries directly against the cleaned tables | Joins, grouping, and aggregation are cheaper and more transparent to validate at the database level than pulling raw rows into Python first |
| **Sentiment analysis (Python + NLTK/VADER)** | Scored all 1,363 reviews with VADER's compound sentiment score, then combined that score with the numeric star rating into five categories: Positive, Mixed Positive, Neutral, Mixed Negative, Negative | VADER is lexicon-based and tuned for short, informal text — it doesn't need a labeled training set, which matters for a one-off portfolio dataset with no ground-truth sentiment labels. Combining it with the star rating catches cases a rating alone would hide (e.g., a 3-star review with genuinely negative language) |
| **Exploratory analysis (Pandas/NumPy)** | Validated the SQL output, checked distributions and outliers, and confirmed the engagement-to-conversion relationship wasn't purely additive (high views didn't guarantee high conversion) | Needed a fast way to sanity-check the SQL aggregates before they went into the dashboard, and to catch products where views and conversion diverged |
| **Reporting (Power BI)** | Built four dashboard pages — Overview, Conversion Details, Social Media Details, Customer Review Details — with year/month and product slicers | Lets marketing, content, and CX teams self-serve at the KPI level and drill into the exact month/product driving a number, instead of waiting on a static report |

---

## 5. Key Findings

### Finding 1 — Conversion swung 18.5% → 4.3% within the same year, and it's seasonal, not systemic

2024 conversion rate averaged **8.5%**, but ranged from **18.5% in January** (driven by a 150% conversion spike on Ski Boots) down to a low of **4.3% in May**, before recovering to **10.2% in December** despite an **October dip to 5.0%**.

![Overview dashboard — conversion, social media, and review KPIs](Images/Overview.jpeg)

**Business implication:** The decline isn't a steady erosion — it's concentrated in specific low-demand months. Blanket budget cuts would hurt the months that are already working; the fix is timing, not total spend.

### Finding 2 — The funnel leaks hardest between Click and Drop-off, not at the top

The 2025 customer-journey funnel shows **690 views → 331 clicks → 194 drop-offs → 59 purchases** (8.6% funnel conversion). Nearly 60% of clicked-through visitors drop off before purchasing — the largest single-stage loss in the funnel. At the product level, **Climbing Rope (19.4%)**, **Hockey Stick (19.2%)**, and **Surfboard (18.9%)** converted best in 2025; **Volleyball (2.8%)** and **Kayak (3.0%)** converted worst.

![Conversion funnel and by-product conversion detail](Images/Conversion Details.jpeg)

**Business implication:** Traffic and clicks are healthy — the loss is happening at checkout/consideration, which points to pricing, product-page clarity, or checkout friction rather than a traffic-generation problem.

### Finding 3 — Engagement is real but shallow: a 15.4% CTR on a declining view base

2024 social content generated **2.98M views**, a **15.37% click-through rate (458,345 clicks)**, but only a **2.47% like rate (73,618 likes)**. By 2025, total views had fallen to **1.09M** with CTR down to **6.17%**. Blog content consistently drove more views than social media or video, especially in April and July.

![Social media views, clicks, and likes by month and content type](Images/Social%20Media%20Details.jpeg)

**Business implication:** The users who do click are engaging effectively (CTR is strong), but the top of the funnel is shrinking year over year and the content mix is skewed toward a format (blog) that doesn't consistently convert into likes/shares.

### Finding 4 — Reviews average 3.69/5, and 31% are negative or mixed-negative

Across all **1,363 reviews**, the average rating is **3.69/5** — below the 4.0 target. Sentiment breaks down as **840 Positive (61.6%)**, **226 Negative (16.6%)**, **196 Mixed Negative (14.4%)**, **86 Mixed Positive (6.3%)**, and **15 Neutral (1.1%)**. The most common negative themes were **perceived value/pricing** ("not worth the money" — 109 mentions), **generic dissatisfaction** ("average experience, nothing special" — 88 mentions), and **unclear product instructions** (51 mentions). On the positive side, product quality (94 mentions) and delivery speed (79 mentions) were the strongest drivers.

![Customer review ratings and sentiment breakdown](Images/Customers%20Review%20Details.jpeg)

**Business implication:** The rating gap isn't about defective products — it's concentrated in perceived value and documentation. Both are fixable without a product redesign.

### Finding 5 — Revenue-driving products aren't the same products customers rate best

High-conversion products in 2025 (Climbing Rope, Hockey Stick, Surfboard) don't overlap with the highest-rated products in the 2025 Overview page (Football Helmet 4.1, Ice Skates 3.9, Volleyball 3.9), and low-converting Volleyball and Kayak sit in the mid-to-high end of the rating scale.

**Business implication:** Conversion and satisfaction are being driven by different levers per product — a single cross-catalog campaign strategy will under-serve at least one side of that split.

---

## 6. Recommendations

| # | Recommendation | Target | Owner |
|---|---|---|---|
| 1 | Shift campaign spend toward the historically strong months (Jan, Sep) and away from the May trough; run a targeted May promotion instead of maintaining flat spend | Close the 18.5%→4.3% seasonal gap by at least 3–4 pts in the next off-peak month | **Marketing Team** |
| 2 | Investigate the Click → Drop-off stage specifically (pricing display, checkout steps, page load) rather than top-of-funnel traffic | Reduce the ~59% click-to-drop-off rate; target funnel conversion above the current 8.6% | **Marketing + Product/UX Team** |
| 3 | Rebalance content mix — increase interactive/video and user-generated content to lift the 2.47% like rate, and prioritize output during the Sep–Dec engagement dip | Recover 2024-level view volume (2.98M) in the Sep–Dec window; grow like rate toward 4%+ | **Content Team** |
| 4 | Stand up a review triage loop targeting the top 3 negative themes (pricing perception, unclear instructions, generic dissatisfaction) with follow-up outreach to Mixed Negative reviewers | Cut the combined Negative + Mixed Negative share from 31% toward 20%; move average rating from 3.69 toward the 4.0 target | **Customer Experience Team** |
| 5 | Re-tier the catalog by conversion-vs-rating quadrant (e.g., Climbing Rope/Hockey Stick = high-convert, needs rating attention; Football Helmet = high-rated, needs demand-gen) and brief campaigns per quadrant instead of catalog-wide | Apply differentiated campaign briefs to the top 5 products in each quadrant next quarter | **Product + Marketing Teams** |

---

## 7. Limitations & Assumptions

**Data limitations**
- Findings reflect the provided dataset only; external factors (competitor pricing, macro seasonality, ad-platform changes) aren't captured.
- VADER sentiment scoring is lexicon-based — it reads short, informal text well but can misjudge sarcasm or domain-specific phrasing, so sentiment categories are a strong signal, not ground truth.
- The Click → Drop-off → Purchase funnel is inferred from `fact_customer_journey` action logs; it does not include reasons for drop-off (no cart-abandonment survey data), so Finding 2's diagnosis of *where* the leak is precise, but *why* it happens is a hypothesis for the Product/UX team to validate.
- Correlation between engagement and conversion does not establish causation — a product converting well in a given month may reflect seasonal demand rather than the campaign itself.

**Assumptions**
- `CustomerID`, `ProductID`, and `GeographyID` are consistent identifiers across all source tables.
- Star ratings use a standardized 1–5 scale across the full 2023–2025 period.
- Engagement metrics (views/clicks/likes) are recorded on comparable measurement windows across content types.
- Campaign and content-type labels are recorded with consistent definitions across the dataset's three-year span.

---

## 8. Repository Guide

### Structure

```text
Marketing-Business-Analytics/
│
├── Images/
│   ├── Overview.jpeg
│   ├── Conversion Details.jpeg
│   ├── Social Media Details.jpeg
│   └── Customers Review Details.jpeg
│
├── dim_customers.sql              # customer + geography enrichment join
├── dim_products.sql                # product price-tier categorization
├── fact_customer_journey.sql       # de-dup + null-handling for journey events
├── fact_customer_reviews.sql       # review text cleaning
├── fact_engagement_data.sql        # engagement data cleaning + normalization
│
├── customer_reviews_enrichment.py  # VADER sentiment scoring script
├── customer_reviews_with_sentiment.csv   # scored output (1,363 reviews)
│
├── Calendar DAX Script.txt         # Power BI calendar table DAX
├── Marketing_Analytics_Dashboard.pbix    # Power BI report
├── Marketing Analytics Presentation.pptx # stakeholder-facing summary deck
├── Marketing Analytics Business Problem.pdf  # original business brief
│
└── README.md
```

### Reproduce it

**1. Clone the repository**
```bash
git clone https://github.com/harshalgit2005/Marketing-Business-Analystics.git
cd Marketing-Business-Analystics
```

**2. Install Python dependencies**
```bash
pip install pandas nltk pyodbc sqlalchemy
```

**3. Set up SQL Server**
Restore `MarketingAnalytics.bak` into a local SQL Server (Express is fine) as `PortfolioProject_MarketingAnalytics`, and update the connection details in `customer_reviews_enrichment.py` if your instance name differs.

**4. Run sentiment enrichment**
```bash
python customer_reviews_enrichment.py
```
Outputs `customer_reviews_with_sentiment.csv`.

**5. Run the SQL analysis**
Execute `dim_customers.sql`, `dim_products.sql`, `fact_customer_journey.sql`, `fact_customer_reviews.sql`, and `fact_engagement_data.sql` against the restored database.

**6. Open the dashboard**
Open `Marketing_Analytics_Dashboard.pbix` in Power BI Desktop and refresh the data connection.

**Requirements:** Python 3.9+, SQL Server (Express or higher), Power BI Desktop.

---

## 9. Presentation

A condensed, stakeholder-facing version of this analysis — covering the same conversion, engagement, and review findings above — is available as a slide deck:

📊 **[Marketing Analytics Presentation.pptx](Marketing%20Analytics%20Presentation.pptx)**

---

## Author

**Harshal Saudagar**
Data Analyst | Python | SQL | Power BI | Machine Learning

[LinkedIn](https://www.linkedin.com/in/harshalsaudagar/) • [GitHub](https://github.com/harshalgit2005) • [Portfolio](https://harshalgit2005.github.io/portfolio/) • Email: [harshalsaudagar864@gmail.com](mailto:harshalsaudagar864@gmail.com)
