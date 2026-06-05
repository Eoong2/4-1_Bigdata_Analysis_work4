"""
Count-Min Sketch 구현
- 목적: 스트림에서 항목별 빈도(frequency)를 근사 추정
- 특징: 실제 빈도보다 크거나 같은 값 반환 (과대 추정)
- 메모리: O(width x depth) - 정확한 dictionary보다 훨씬 적은 메모리
"""

class CountMinSketch:
    """
    Count-Min Sketch 구현 클래스
    
    depth개의 해시 함수와 width 크기의 카운터 배열을 사용하여
    항목별 빈도를 근사 추정하는 확률적 자료구조
    """
    
    def __init__(self, width: int, depth: int):
        """
        초기화
        :param width: 각 행의 카운터 개수 (넓을수록 충돌 감소)
        :param depth: 해시 함수(행)의 개수 (깊을수록 오차 감소)
        """
        self.width = width
        self.depth = depth
        # depth x width 크기의 2D 카운터 배열 (0으로 초기화)
        self.table = [[0] * width for _ in range(depth)]
        self.total_count = 0
    
    def _hashes(self, item) -> list:
        """
        depth개의 서로 다른 해시값 생성
        각 행(row)마다 다른 시드를 사용하여 독립성 확보
        """
        item_str = str(item)
        hash_values = []
        for i in range(self.depth):
            h = hash(item_str + f"__cms_seed_{i}__") % self.width
            if h < 0:
                h += self.width
            hash_values.append(h)
        return hash_values
    
    def add(self, item, count: int = 1):
        """
        항목의 빈도 카운터를 증가
        :param item: 삽입할 항목
        :param count: 증가시킬 빈도 수 (기본값: 1)
        """
        for row, col in enumerate(self._hashes(item)):
            self.table[row][col] += count
        self.total_count += count
    
    def estimate(self, item) -> int:
        """
        항목의 빈도를 근사 추정
        모든 행의 카운터 중 최솟값을 반환 (Count-Min의 핵심)
        실제 빈도 이상의 값이 반환됨 (과대 추정)
        """
        return min(self.table[row][col] for row, col in enumerate(self._hashes(item)))
    
    def memory_usage(self) -> int:
        """
        카운터 배열의 메모리 사용량 반환 (bytes)
        int32 기준 4bytes per counter
        """
        return self.width * self.depth * 4
    
    def __repr__(self):
        return (f"CountMinSketch(width={self.width:,}, "
                f"depth={self.depth}, "
                f"total_items={self.total_count:,}, "
                f"memory={self.memory_usage()/1024:.2f}KB)")


if __name__ == "__main__":
    print("=== Count-Min Sketch 기본 테스트 ===")
    
    import random
    cms = CountMinSketch(width=1000, depth=5)
    ground_truth = {}
    
    items = [f"item_{random.randint(1, 100)}" for _ in range(10000)]
    for item in items:
        cms.add(item)
        ground_truth[item] = ground_truth.get(item, 0) + 1
    
    print(f"삽입된 총 항목 수: {cms.total_count:,}")
    print(f"메모리 사용량: {cms.memory_usage() / 1024:.2f} KB")
    
    errors = []
    for item, actual in ground_truth.items():
        estimated = cms.estimate(item)
        err = abs(estimated - actual) / actual
        errors.append(err)
    
    print(f"평균 상대 오차: {sum(errors)/len(errors):.4%}")
    print(f"최대 상대 오차: {max(errors):.4%}")
    
    print("\n상위 5개 고빈도 항목 비교:")
    top5 = sorted(ground_truth.items(), key=lambda x: x[1], reverse=True)[:5]
    for item, actual in top5:
        estimated = cms.estimate(item)
        print(f"  {item}: 실제={actual}, 추정={estimated}, 오차={abs(estimated-actual)/actual:.4%}")
    
    print(f"\n{cms}")
