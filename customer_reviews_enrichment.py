
# pip install pandas nltk pyodbc sqlalchemy

import pandas as pd
import pyodbc
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer


# Download the VADER lexicon for sentiment analysis if not already present.
nltk.download('vader_lexicon')


# Define a function to fetch data from the SQL database
def fetch_data_from_sql():

    conn_str = (
        "Driver={SQL Server};"
        "Server=DESKTOP-SF9RF1F\\SQLEXPRESS;"
        "Database=PortfolioProject_MarketingAnalytics;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    conn = pyodbc.connect(conn_str)

    # Fetch customer reviews data from the database
    query = """
    SELECT
        ReviewID,
        CustomerID,
        ProductID,
        ReviewDate,
        Rating,
        ReviewText
    FROM customer_reviews
    """

    df = pd.read_sql(query, conn)

    conn.close()

    return df


# Fetch the customer reviews data
customer_reviews_df = fetch_data_from_sql()


# Initialize the VADER sentiment analyzer
sia = SentimentIntensityAnalyzer()


# Define a function to calculate sentiment scores
def calculate_sentiment(review):

    # Handle missing review text
    if pd.isna(review):
        return 0

    sentiment = sia.polarity_scores(str(review))

    return sentiment['compound']


# Define a function to categorize sentiment using sentiment score and rating
def categorize_sentiment(score, rating):

    if score > 0.05:

        if rating >= 4:
            return 'Positive'

        elif rating == 3:
            return 'Mixed Positive'

        else:
            return 'Mixed Negative'

    elif score < -0.05:

        if rating <= 2:
            return 'Negative'

        elif rating == 3:
            return 'Mixed Negative'

        else:
            return 'Mixed Positive'

    else:

        if rating >= 4:
            return 'Positive'

        elif rating <= 2:
            return 'Negative'

        else:
            return 'Neutral'


# Define a function to bucket sentiment scores
def sentiment_bucket(score):

    if score >= 0.5:
        return '0.5 to 1.0'

    elif 0.0 <= score < 0.5:
        return '0.0 to 0.49'

    elif -0.5 <= score < 0.0:
        return '-0.49 to 0.0'

    else:
        return '-1.0 to -0.5'


# Calculate sentiment score for each review
customer_reviews_df['SentimentScore'] = (
    customer_reviews_df['ReviewText'].apply(calculate_sentiment)
)


# Categorize each review based on sentiment and rating
customer_reviews_df['SentimentCategory'] = customer_reviews_df.apply(
    lambda row: categorize_sentiment(
        row['SentimentScore'],
        row['Rating']
    ),
    axis=1
)


# Create sentiment score buckets
customer_reviews_df['SentimentBucket'] = (
    customer_reviews_df['SentimentScore'].apply(sentiment_bucket)
)


# Display the results
print(customer_reviews_df.head())


# Save the processed customer reviews
customer_reviews_df.to_csv(
    'customer_reviews_with_sentiment.csv',
    index=False
)

