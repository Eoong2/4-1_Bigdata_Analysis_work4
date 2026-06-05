"""
실험 엔진: Bloom Filter와 Count-Min Sketch의 정확도·메모리·시간 비교 실험
파라미터 비교 실험(가산점) 포함
"""
import os
import sys
import csv
import time
import json

# 같은 디렉토리의 모듈 import
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from bloom_filter import BloomFilter
from count_min_sketch import CountMinSketch

def stream_data(filepath, column, max_rows=None):
    """CSV 파일을 한 줄씩 스트리밍 방식으로 읽어 특정 컬럼 값을 yield"""
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if max_rows and i >= max_rows:
                break
            yield row[column]

def run_bloom_filter_experiment(filepath, params_list):
    """
    Bloom Filter 실험: 다양한 파라미터(비트 배열 크기, 해시 함수 수)로 실험
    Ground Truth: Python set 기반 실제 포함 여부
    """
    print("\n{'='*60}")
    print("=== Bloom Filter 실험 ===")
    print("{'='*60}")
    
    results = []
    
    for size, num_hashes in params_list:
        print(f"\n--- 파라미터: size={size:,}, num_hashes={num_hashes} ---")
        
        bf = BloomFilter(size, num_hashes)
        ground_truth = set()
        
        # Phase 1: 데이터 삽입 (스트리밍 방식)
        start_time = time.time()
        insert_count = 0
        for item in stream_data(filepath, 'product_id'):
            bf.add(item)
            ground_truth.add(item)
            insert_count += 1
        insert_time = time.time() - start_time
        
        # Phase 2: 포함 여부 테스트 (존재하는 항목 + 존재하지 않는 항목)
        # 존재하는 항목 테스트
        true_positives = 0
        false_negatives = 0
        existing_items = list(ground_truth)[:min(5000, len(ground_truth))]
        
        for item in existing_items:
            if bf.contains(item):
                true_positives += 1
            else:
                false_negatives += 1
        
        # 존재하지 않는 항목 테스트 (False Positive Rate 측정)
        false_positives = 0
        true_negatives = 0
        test_count = 10000
        
        for i in range(test_count):
            fake_item = f"FAKE_PRODUCT_{i}_XYZ_{size}_{num_hashes}"
            if bf.contains(fake_item):
                false_positives += 1
            else:
                true_negatives += 1
        
        query_time = time.time() - start_time - insert_time
        total_time = time.time() - start_time
        
        fpr = false_positives / test_count if test_count > 0 else 0
        fnr = false_negatives / len(existing_items) if existing_items else 0
        memory_bytes = bf.memory_usage()
        gt_memory = sys.getsizeof(ground_truth)
        
        result = {
            'algorithm': 'Bloom Filter',
            'param_size': size,
            'param_num_hashes': num_hashes,
            'total_items': insert_count,
            'unique_items': len(ground_truth),
            'false_positive_rate': round(fpr, 6),
            'false_negative_rate': round(fnr, 6),
            'accuracy': round(1 - fpr, 6),
            'memory_bytes': memory_bytes,
            'memory_kb': round(memory_bytes / 1024, 2),
            'ground_truth_memory_kb': round(gt_memory / 1024, 2),
            'memory_saving_ratio': round(gt_memory / memory_bytes, 2) if memory_bytes > 0 else 0,
            'insert_time_sec': round(insert_time, 4),
            'total_time_sec': round(total_time, 4),
            'throughput_per_sec': round(insert_count / insert_time, 0) if insert_time > 0 else 0
        }
        results.append(result)
        
        print(f"  삽입 항목 수: {insert_count:,}")
        print(f"  고유 항목 수: {len(ground_truth):,}")
        print(f"  False Positive Rate: {fpr:.4%}")
        print(f"  메모리 사용량: {memory_bytes / 1024:.2f} KB (Ground Truth: {gt_memory / 1024:.2f} KB)")
        print(f"  메모리 절약 비율: {result['memory_saving_ratio']}x")
        print(f"  처리 시간: {total_time:.4f}초")
        print(f"  처리량: {result['throughput_per_sec']:,.0f} items/sec")
    
    return results

def run_count_min_sketch_experiment(filepath, params_list):
    """
    Count-Min Sketch 실험: 다양한 파라미터(width, depth)로 실험
    Ground Truth: Python dictionary 기반 정확한 빈도
    """
    print(f"\n{'='*60}")
    print("=== Count-Min Sketch 실험 ===")
    print(f"{'='*60}")
    
    results = []
    
    for width, depth in params_list:
        print(f"\n--- 파라미터: width={width:,}, depth={depth} ---")
        
        cms = CountMinSketch(width, depth)
        ground_truth = {}
        
        # Phase 1: 데이터 삽입 (스트리밍 방식)
        start_time = time.time()
        insert_count = 0
        for item in stream_data(filepath, 'product_id'):
            cms.add(item)
            ground_truth[item] = ground_truth.get(item, 0) + 1
            insert_count += 1
        insert_time = time.time() - start_time
        
        # Phase 2: 빈도 추정 정확도 측정
        total_error = 0
        max_error = 0
        test_items = list(ground_truth.keys())
        
        for item in test_items:
            estimated = cms.estimate(item)
            actual = ground_truth[item]
            error = abs(estimated - actual)
            relative_error = error / actual if actual > 0 else 0
            total_error += relative_error
            if relative_error > max_error:
                max_error = relative_error
        
        query_time = time.time() - start_time - insert_time
        total_time = time.time() - start_time
        
        avg_relative_error = total_error / len(test_items) if test_items else 0
        memory_bytes = cms.memory_usage()
        gt_memory = sys.getsizeof(ground_truth) + sum(sys.getsizeof(k) + sys.getsizeof(v) for k, v in ground_truth.items())
        
        # 상위 빈도 항목 정확도 (Top-10)
        top_items = sorted(ground_truth.items(), key=lambda x: x[1], reverse=True)[:10]
        top_errors = []
        for item, actual_count in top_items:
            est = cms.estimate(item)
            err = abs(est - actual_count) / actual_count if actual_count > 0 else 0
            top_errors.append(err)
        avg_top10_error = sum(top_errors) / len(top_errors) if top_errors else 0
        
        result = {
            'algorithm': 'Count-Min Sketch',
            'param_width': width,
            'param_depth': depth,
            'total_items': insert_count,
            'unique_items': len(ground_truth),
            'avg_relative_error': round(avg_relative_error, 6),
            'max_relative_error': round(max_error, 6),
            'top10_avg_error': round(avg_top10_error, 6),
            'accuracy': round(1 - avg_relative_error, 6),
            'memory_bytes': memory_bytes,
            'memory_kb': round(memory_bytes / 1024, 2),
            'ground_truth_memory_kb': round(gt_memory / 1024, 2),
            'memory_saving_ratio': round(gt_memory / memory_bytes, 2) if memory_bytes > 0 else 0,
            'insert_time_sec': round(insert_time, 4),
            'total_time_sec': round(total_time, 4),
            'throughput_per_sec': round(insert_count / insert_time, 0) if insert_time > 0 else 0
        }
        results.append(result)
        
        print(f"  삽입 항목 수: {insert_count:,}")
        print(f"  고유 항목 수: {len(ground_truth):,}")
        print(f"  평균 상대 오차: {avg_relative_error:.4%}")
        print(f"  최대 상대 오차: {max_error:.4%}")
        print(f"  Top-10 빈도 항목 평균 오차: {avg_top10_error:.4%}")
        print(f"  메모리 사용량: {memory_bytes / 1024:.2f} KB (Ground Truth: {gt_memory / 1024:.2f} KB)")
        print(f"  메모리 절약 비율: {result['memory_saving_ratio']}x")
        print(f"  처리 시간: {total_time:.4f}초")
        print(f"  처리량: {result['throughput_per_sec']:,.0f} items/sec")
    
    return results

def save_results(bf_results, cms_results):
    """실험 결과를 JSON과 CSV로 저장"""
    all_results = {'bloom_filter': bf_results, 'count_min_sketch': cms_results}
    
    with open('data/experiment_results.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    # CSV로도 저장 (보고서용)
    with open('data/bf_results.csv', 'w', newline='', encoding='utf-8') as f:
        if bf_results:
            writer = csv.DictWriter(f, fieldnames=bf_results[0].keys())
            writer.writeheader()
            writer.writerows(bf_results)
    
    with open('data/cms_results.csv', 'w', newline='', encoding='utf-8') as f:
        if cms_results:
            writer = csv.DictWriter(f, fieldnames=cms_results[0].keys())
            writer.writeheader()
            writer.writerows(cms_results)
    
    print("\n결과가 data/ 디렉토리에 저장되었습니다.")

def generate_plots(bf_results, cms_results):
    """시각화 그래프 생성"""
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    
    os.makedirs('plots', exist_ok=True)
    
    # --- Bloom Filter: FPR vs 메모리 ---
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    sizes = [r['param_size'] for r in bf_results]
    fprs = [r['false_positive_rate'] for r in bf_results]
    mems = [r['memory_kb'] for r in bf_results]
    times_bf = [r['total_time_sec'] for r in bf_results]
    labels_bf = [f"s={r['param_size']//1000}k\nh={r['param_num_hashes']}" for r in bf_results]
    
    colors_bf = plt.cm.viridis([i / len(bf_results) for i in range(len(bf_results))])
    
    axes[0].bar(range(len(bf_results)), fprs, color=colors_bf)
    axes[0].set_xticks(range(len(bf_results)))
    axes[0].set_xticklabels(labels_bf, fontsize=8)
    axes[0].set_ylabel('False Positive Rate')
    axes[0].set_title('Bloom Filter: Accuracy (FPR)')
    
    axes[1].bar(range(len(bf_results)), mems, color=colors_bf)
    axes[1].set_xticks(range(len(bf_results)))
    axes[1].set_xticklabels(labels_bf, fontsize=8)
    axes[1].set_ylabel('Memory (KB)')
    axes[1].set_title('Bloom Filter: Memory Usage')
    
    axes[2].bar(range(len(bf_results)), times_bf, color=colors_bf)
    axes[2].set_xticks(range(len(bf_results)))
    axes[2].set_xticklabels(labels_bf, fontsize=8)
    axes[2].set_ylabel('Time (sec)')
    axes[2].set_title('Bloom Filter: Processing Time')
    
    plt.tight_layout()
    plt.savefig('plots/01_bloom_filter_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # --- Count-Min Sketch: Error vs 메모리 ---
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    errors = [r['avg_relative_error'] for r in cms_results]
    mems_cms = [r['memory_kb'] for r in cms_results]
    times_cms = [r['total_time_sec'] for r in cms_results]
    labels_cms = [f"w={r['param_width']//1000}k\nd={r['param_depth']}" for r in cms_results]
    
    colors_cms = plt.cm.plasma([i / len(cms_results) for i in range(len(cms_results))])
    
    axes[0].bar(range(len(cms_results)), errors, color=colors_cms)
    axes[0].set_xticks(range(len(cms_results)))
    axes[0].set_xticklabels(labels_cms, fontsize=8)
    axes[0].set_ylabel('Average Relative Error')
    axes[0].set_title('Count-Min Sketch: Accuracy (Avg Error)')
    
    axes[1].bar(range(len(cms_results)), mems_cms, color=colors_cms)
    axes[1].set_xticks(range(len(cms_results)))
    axes[1].set_xticklabels(labels_cms, fontsize=8)
    axes[1].set_ylabel('Memory (KB)')
    axes[1].set_title('Count-Min Sketch: Memory Usage')
    
    axes[2].bar(range(len(cms_results)), times_cms, color=colors_cms)
    axes[2].set_xticks(range(len(cms_results)))
    axes[2].set_xticklabels(labels_cms, fontsize=8)
    axes[2].set_ylabel('Time (sec)')
    axes[2].set_title('Count-Min Sketch: Processing Time')
    
    plt.tight_layout()
    plt.savefig('plots/02_count_min_sketch_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # --- 종합 비교: 정확도 vs 메모리 트레이드오프 scatter ---
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bf_acc = [r['accuracy'] for r in bf_results]
    bf_mem = [r['memory_kb'] for r in bf_results]
    cms_acc = [r['accuracy'] for r in cms_results]
    cms_mem = [r['memory_kb'] for r in cms_results]
    
    ax.scatter(bf_mem, bf_acc, s=120, c='#2196F3', marker='o', label='Bloom Filter', zorder=5)
    ax.scatter(cms_mem, cms_acc, s=120, c='#FF5722', marker='^', label='Count-Min Sketch', zorder=5)
    
    for i, r in enumerate(bf_results):
        ax.annotate(f"s={r['param_size']//1000}k,h={r['param_num_hashes']}", 
                    (bf_mem[i], bf_acc[i]), fontsize=7, ha='left')
    for i, r in enumerate(cms_results):
        ax.annotate(f"w={r['param_width']//1000}k,d={r['param_depth']}", 
                    (cms_mem[i], cms_acc[i]), fontsize=7, ha='left')
    
    ax.set_xlabel('Memory Usage (KB)')
    ax.set_ylabel('Accuracy (1 - Error Rate)')
    ax.set_title('Accuracy vs Memory Trade-off')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.savefig('plots/03_tradeoff_scatter.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("시각화 그래프가 plots/ 디렉토리에 저장되었습니다.")

def main():
    filepath = 'data/amazon_reviews.csv'
    
    if not os.path.exists(filepath):
        print("데이터 파일이 없습니다. 먼저 download_data.py를 실행해주세요.")
        return
    
    # Bloom Filter 파라미터 비교 실험 (가산점)
    bf_params = [
        (50000, 3),      # 작은 크기, 적은 해시
        (100000, 5),     # 중간 크기
        (500000, 7),     # 큰 크기
        (1000000, 3),    # 매우 큰 크기, 적은 해시
        (1000000, 7),    # 매우 큰 크기, 많은 해시
        (2000000, 10),   # 최대 크기, 최대 해시
    ]
    
    # Count-Min Sketch 파라미터 비교 실험 (가산점)
    cms_params = [
        (100, 3),        # 작은 width, 적은 depth
        (500, 5),        # 중간
        (1000, 5),       # 큰 width
        (2000, 7),       # 더 큰 width
        (5000, 7),       # 매우 큰 width
        (10000, 10),     # 최대
    ]
    
    bf_results = run_bloom_filter_experiment(filepath, bf_params)
    cms_results = run_count_min_sketch_experiment(filepath, cms_params)
    
    save_results(bf_results, cms_results)
    generate_plots(bf_results, cms_results)
    
    print("\n=== 전체 실험 완료 ===")

if __name__ == "__main__":
    main()
