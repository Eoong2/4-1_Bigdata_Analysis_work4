"""
아마존 리뷰 데이터셋 다운로드 및 준비 스크립트
- S3에서 amazon_reviews_us_Digital_Software 데이터 다운로드 시도
- 실패 시 Zipf 분포 기반 합성 데이터 200,000건 생성
"""
import os
import csv
import gzip
import random
import urllib.request

DATA_DIR = 'data'
OUTPUT_PATH = os.path.join(DATA_DIR, 'amazon_reviews.csv')
S3_URL = 'https://s3.amazonaws.com/amazon-reviews-pds/tsv/amazon_reviews_us_Digital_Software_v1_00.tsv.gz'
GZ_PATH = os.path.join(DATA_DIR, 'amazon_reviews.tsv.gz')

def download_from_s3():
    """S3에서 아마존 리뷰 데이터를 다운로드하여 CSV로 변환"""
    print(f"S3에서 데이터 다운로드 시도 중...")
    print(f"URL: {S3_URL}")
    
    try:
        urllib.request.urlretrieve(S3_URL, GZ_PATH)
        print("다운로드 완료! TSV → CSV 변환 중...")
        
        count = 0
        with gzip.open(GZ_PATH, 'rt', encoding='utf-8') as gz_f, \
             open(OUTPUT_PATH, 'w', newline='', encoding='utf-8') as csv_f:
            
            reader = csv.DictReader(gz_f, delimiter='\t')
            writer = csv.DictWriter(csv_f, fieldnames=['product_id', 'user_id', 'star_rating', 'review_body'])
            writer.writeheader()
            
            for row in reader:
                try:
                    writer.writerow({
                        'product_id': row.get('product_id', ''),
                        'user_id': row.get('customer_id', ''),
                        'star_rating': row.get('star_rating', ''),
                        'review_body': row.get('review_body', '')[:200]
                    })
                    count += 1
                except Exception:
                    continue
        
        print(f"변환 완료: {count:,}건 저장")
        os.remove(GZ_PATH)
        return True
    except Exception as e:
        print(f"다운로드 실패: {e}")
        if os.path.exists(GZ_PATH):
            os.remove(GZ_PATH)
        return False

def generate_synthetic_data(num_records=200000):
    """
    Zipf 분포 기반 합성 아마존 리뷰 데이터 생성
    - product_id: Zipf 분포 (일부 인기 제품에 리뷰 집중)
    - user_id: 균등 분포
    - star_rating: 실제 아마존과 유사한 J-형 분포
    - review_body: 리뷰 템플릿 기반 랜덤 생성
    """
    print(f"합성 데이터 {num_records:,}건 생성 중...")
    
    NUM_PRODUCTS = 5000
    NUM_USERS = 50000
    
    # Zipf 분포로 제품 빈도 가중치 생성 (인기 제품에 리뷰 집중)
    product_weights = [1.0 / (i ** 1.2) for i in range(1, NUM_PRODUCTS + 1)]
    total_weight = sum(product_weights)
    product_weights = [w / total_weight for w in product_weights]
    
    # 누적 분포 함수 (CDF) 생성
    product_cdf = []
    cumulative = 0.0
    for w in product_weights:
        cumulative += w
        product_cdf.append(cumulative)
    
    product_ids = [f"B{str(i).zfill(9)}" for i in range(1, NUM_PRODUCTS + 1)]
    user_ids = [f"U{str(i).zfill(8)}" for i in range(1, NUM_USERS + 1)]
    
    # 별점 분포: 5점(45%), 4점(25%), 3점(15%), 2점(8%), 1점(7%)
    ratings = [5]*45 + [4]*25 + [3]*15 + [2]*8 + [1]*7
    
    review_templates = [
        "Great product! Highly recommended.",
        "Works perfectly for my needs.",
        "Not what I expected. Disappointed.",
        "Excellent quality, will buy again.",
        "Good value for the price.",
        "Installation was easy and quick.",
        "Product stopped working after a week.",
        "Amazing features, very satisfied.",
        "Decent product but overpriced.",
        "Fantastic! Exceeded my expectations.",
        "Had some issues but support helped.",
        "Exactly as described in the listing.",
        "Would not recommend to others.",
        "Best purchase I've made this year.",
        "Average product, nothing special.",
        "Fast shipping and well packaged.",
        "Software crashes frequently on my PC.",
        "Very intuitive and easy to use.",
        "Missing some features from description.",
        "Perfect for what I needed it for."
    ]
    
    def zipf_sample():
        """CDF 이진탐색으로 Zipf 분포 샘플링"""
        r = random.random()
        lo, hi = 0, len(product_cdf) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if product_cdf[mid] < r:
                lo = mid + 1
            else:
                hi = mid
        return product_ids[lo]
    
    with open(OUTPUT_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['product_id', 'user_id', 'star_rating', 'review_body'])
        
        for i in range(num_records):
            writer.writerow([
                zipf_sample(),
                random.choice(user_ids),
                random.choice(ratings),
                random.choice(review_templates)
            ])
            
            if (i + 1) % 50000 == 0:
                print(f"  {i+1:,} / {num_records:,}건 생성 완료...")
    
    print(f"합성 데이터 생성 완료: {OUTPUT_PATH}")

def print_data_info():
    """데이터셋 기본 정보 출력"""
    print("\n--- 데이터셋 기본 정보 ---")
    
    total = 0
    products = set()
    users = set()
    rating_dist = {}
    product_freq = {}
    
    with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            products.add(row['product_id'])
            users.add(row['user_id'])
            r = row['star_rating']
            rating_dist[r] = rating_dist.get(r, 0) + 1
            product_freq[row['product_id']] = product_freq.get(row['product_id'], 0) + 1
    
    size_mb = os.path.getsize(OUTPUT_PATH) / 1024 / 1024
    
    print(f"전체 레코드 수: {total:,}")
    print(f"고유 제품 수: {len(products):,}")
    print(f"고유 사용자 수: {len(users):,}")
    print(f"파일 크기: {size_mb:.2f} MB")
    print(f"\n별점 분포:")
    for r in sorted(rating_dist.keys()):
        print(f"  {r}점: {rating_dist[r]:,}건 ({rating_dist[r]/total*100:.1f}%)")
    
    print(f"\n상위 10개 제품 빈도 (Zipf 분포 확인):")
    top10 = sorted(product_freq.items(), key=lambda x: x[1], reverse=True)[:10]
    for rank, (pid, cnt) in enumerate(top10, 1):
        print(f"  #{rank} {pid}: {cnt:,}건 ({cnt/total*100:.2f}%)")

if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    
    if os.path.exists(OUTPUT_PATH):
        print(f"기존 데이터 파일 발견: {OUTPUT_PATH}")
        print_data_info()
    else:
        success = download_from_s3()
        if not success:
            print("\nS3 다운로드 실패 → 합성 데이터를 생성합니다.")
            generate_synthetic_data(200000)
        
        print_data_info()
    
    print("\n데이터 준비 완료!")
