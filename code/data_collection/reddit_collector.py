import pandas as pd
from apify_client import ApifyClient
from textblob import TextBlob
import os

# 1. إعدادات الوصول
import os
APIFY_TOKEN = os.environ["APIFY_TOKEN"]  # set your own Apify token
client = ApifyClient(APIFY_TOKEN)

netflix_titles = ["Squid Game S2", "Wednesday Netflix", "Stranger Things 5"]
downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")

all_comments_data = []

print("--- [1/1] جاري سحب المنشورات والتعليقات من Reddit ---")

for title in netflix_titles:
    print(f"جاري سحب تعليقات: {title}...")
    
    run_input = {
        "searches": [title],
        "maxPosts": 10,           # قللت عدد المنشورات لزيادة عدد التعليقات لكل منشور
        "maxComments": 20,        # سحب 20 تعليق لكل منشور
        "includeComments": True,  # التفعيل الجوهري لسحب التعليقات
        "type": "link",
        "sort": "top",
        "time": "all"
    }
    
    try:
        run = client.actor("makework36/reddit-scraper").call(run_input=run_input)
        
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            # سحب التعليقات من قائمة 'comments' داخل كل منشور
            comments_list = item.get("comments", [])
            
            if comments_list:
                for comment in comments_list:
                    comment_body = str(comment.get("body") or "")
                    if comment_body:
                        # تحليل مشاعر التعليق
                        sentiment = TextBlob(comment_body).sentiment.polarity
                        
                        all_comments_data.append({
                            "Series_Title": title,
                            "Post_Title": item.get("title"),
                            "Comment_Text": comment_body,
                            "Comment_Score": comment.get("score", 0),
                            "Sentiment_Score": sentiment,
                            "Sentiment_Category": 'Positive' if sentiment > 0 else ('Negative' if sentiment < 0 else 'Neutral'),
                            "Date": comment.get("createdAt")
                        })
            else:
                # إذا لم تتوفر تعليقات، نأخذ نص المنشور نفسه كـ "تعليق" أساسي
                print(f"لا توجد تعليقات فرعية لمنشور: {item.get('title')[:30]}...")

    except Exception as e:
        print(f"⚠️ خطأ أثناء سحب تعليقات {title}: {e}")

# 2. حفظ البيانات
if all_comments_data:
    df_comments = pd.DataFrame(all_comments_data)
    
    # تنظيف النصوص من السطور الجديدة لسهولة القراءة في Excel
    df_comments['Comment_Text'] = df_comments['Comment_Text'].apply(lambda x: x.replace('\n', ' ') if isinstance(x, str) else x)
    
    output_file = os.path.join(downloads_path, "netflix_reddit_comments_only.csv")
    df_comments.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print("\n" + "="*40)
    print(f"✅ تم بنجاح! سحبنا {len(df_comments)} تعليق.")
    print(f"📂 الملف جاهز في: {output_file}")
    print("="*40)
else:
    print("\n❌ لم يتم العثور على تعليقات. تأكد من أن المنشورات المختارة تحتوي على نقاشات.")