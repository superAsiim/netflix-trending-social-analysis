# What Makes a Netflix Series Go Trending?

Course project for Social Web Analytics (CCDS-431). It runs a multi-layer social media analysis of what drives Netflix series to trending status, comparing **Squid Game S2**, **Wednesday**, and **Stranger Things**.

**Author:** Asim Alharshni

## Data layers

| Layer | Platform | Collection | Records |
|---|---|---|---|
| Text | Twitter / X | Apify tweet scraper + TextBlob sentiment | 438 tweets |
| Actions | Reddit | Apify Reddit scraper (comments + upvotes) | 3,000 comments |
| Multimedia | YouTube | YouTube Data API v3 (trailer stats + top comments) | 14 trailers, 1,400 comments |
| Search | Google Trends | pytrends | 158 weeks (2022–2024) |

## Key findings

- **Controversy can drive reach.** Squid Game S2 had mostly negative Twitter sentiment (61.3%) and still broke viewership records.
- **Reddit sentiment was steady.** It sat around 47% positive for all three shows, far less reactive than Twitter.
- **Views and engagement don't move together.** Squid Game S2 led in trailer views (61.4M), but Stranger Things S4 had the highest engagement rate (5.39%) with far fewer views.
- **Search interest spiked on release, then faded.** Squid Game hit the maximum Google Trends score (100) but averaged only 2.46 per week.

## Repository structure

```
code/
  netflix_analysis.py             # full analysis: cleaning, per-layer analysis, cross-layer correlation, figures
  data_collection/
    twitter_collector.py          # Apify → tweets + sentiment
    reddit_collector.py           # Apify → Reddit comments + sentiment
    youtube_collector.ipynb       # YouTube Data API → trailer stats and comments
data/                             # collected datasets used by the analysis
report/Netflix_Final_Report.docx  # final written report
```

## Running

1. Install the dependencies:

   ```bash
   pip install pandas numpy matplotlib seaborn scipy openpyxl textblob apify-client google-api-python-client
   ```

2. Set your own API credentials before re-collecting data. None are included in this repository.

   ```bash
   export APIFY_TOKEN=...        # Twitter and Reddit collectors
   export YOUTUBE_API_KEY=...    # YouTube collector
   ```

3. Run the analysis. Put the files from `data/` next to `netflix_analysis.py`, or run it in Google Colab after uploading them. The script was exported from Colab, so remove the `!pip` line and the `google.colab` import to run it locally.

## Privacy note

YouTube commenter usernames were removed from the dataset. Only the comment text, likes and dates are kept.
