import pandas as pd
from apify_client import ApifyClient
from textblob import TextBlob
import os

# 1. إعدادات الوصول
import os
APIFY_TOKEN = os.environ["APIFY_TOKEN"]  # set your own Apify token
client = ApifyClient(APIFY_TOKEN)

# المسلسلات المستهدفة في مشروعكم
netflix_titles = ["Squid Game S2", "Wednesday Netflix", "Stranger Things 5"]
downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")

all_tweets = []

print("--- [1/2] جاري سحب بيانات تويتر باستخدام Query & Advanced Search ---")

for title in netflix_titles:
    print(f"جاري البحث عن: {title}...")
    
    # التعديل الجوهري هنا: تغيير searchTerms إلى query
    run_input = {
        "query": title,              # الحقل المطلوب لوضع Advanced Search
        "mode": "Advanced Search",
        "maxTweets": 20,
        "sort": "Latest"
    }
    
    try:
        run = client.actor("scrape.badger/twitter-tweets-scraper").call(run_input=run_input)
        
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            text = item.get("text", "")
            if text:
                # إجراء تحليل المشاعر (Text Layer)
                analysis = TextBlob(str(text))
                sentiment = analysis.sentiment.polarity
                
                all_tweets.append({
                    "Series_Title": title,
                    "Date": item.get("createdAt"),
                    "Text": text,
                    "Likes": item.get("likeCount", 0),
                    "Retweets": item.get("retweetCount", 0),
                    "Sentiment_Score": sentiment,
                    "Sentiment_Category": 'Positive' if sentiment > 0 else ('Negative' if sentiment < 0 else 'Neutral')
                })
    except Exception as e:
        print(f"⚠️ لم يتمكن الـ Actor من سحب {title}: {e}")

# 2. حفظ البيانات على جهازك ودمجها مع ملاحظاتك
if all_tweets:
    df = pd.DataFrame(all_tweets)
    
    # تنظيف النصوص (Data Cleaning)
    df['Text'] = df['Text'].str.replace(r'http\S+', '', regex=True).replace(r'\n', ' ', regex=True)
    
    # مسار الحفظ في مجلد التحميلات
    final_output = os.path.join(downloads_path, "netflix_social_analysis_results.csv")
    df.to_csv(final_output, index=False, encoding='utf-8-sig')
    
    print("\n" + "="*40)
    print(f"✅ تم بنجاح! الملف جاهز في التحميلات:")
    print(f"📂 {final_output}")
    print(f"📊 إجمالي التغريدات المحللة: {len(df)}")
    print("="*40)
else:
    print("\n❌ لم يتم جمع بيانات. قد يكون هناك قيود على الحساب المجاني أو تغيير في الـ API الخاص بـ Badger.")