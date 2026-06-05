"""
Bloom Filter 구현
- 목적: 스트림 원소의 포함 여부 근사 판정
- 특징: False Positive 발생 가능, False Negative 없음
- 메모리: O(m) - m: 비트 배열 크기
"""
import sys

class BloomFilter:
    """
    Bloom Filter 구현 클래스
    
    비트 배열(bytearray)과 다중 해시 함수를 사용하여
    원소 포함 여부를 확률적으로 판정하는 자료구조
    """
    
    def __init__(self, size: int, num_hashes: int):
        """
        초기화
        :param size: 비트 배열의 크기 (비트 수)
        :param num_hashes: 해시 함수의 개수
        """
        self.size = size
        self.num_hashes = num_hashes
        # bytearray로 비트 배열 구현 (1비트 = 1bit, 8비트 = 1byte)
        self.bit_array = bytearray(size // 8 + 1)
        self.item_count = 0  # 삽입된 원소 수
    
    def _hashes(self, item) -> list:
        """
        num_hashes개의 서로 다른 해시값 생성
        외부 라이브러리 없이 Python 내장 hash()만 사용
        """
        item_str = str(item)
        hash_values = []
        for i in range(self.num_hashes):
            h = hash(item_str + f"__seed_{i}__") % self.size
            if h < 0:
                h += self.size
            hash_values.append(h)
        return hash_values
    
    def _set_bit(self, pos: int):
        """비트 배열의 pos 위치 비트를 1로 설정"""
        byte_idx = pos // 8
        bit_idx = pos % 8
        self.bit_array[byte_idx] |= (1 << bit_idx)
    
    def _get_bit(self, pos: int) -> bool:
        """비트 배열의 pos 위치 비트값 반환"""
        byte_idx = pos // 8
        bit_idx = pos % 8
        return bool(self.bit_array[byte_idx] & (1 << bit_idx))
    
    def add(self, item):
        """원소를 Bloom Filter에 삽입"""
        for h in self._hashes(item):
            self._set_bit(h)
        self.item_count += 1
    
    def contains(self, item) -> bool:
        """
        원소가 Bloom Filter에 존재하는지 확인
        - True: 존재할 가능성 있음 (False Positive 가능)
        - False: 확실히 존재하지 않음 (False Negative 없음)
        """
        return all(self._get_bit(h) for h in self._hashes(item))
    
    def memory_usage(self) -> int:
        """비트 배열의 메모리 사용량 반환 (bytes)"""
        return len(self.bit_array)
    
    def expected_fpr(self) -> float:
        """이론적인 False Positive Rate 계산: (1 - e^(-k*n/m))^k"""
        import math
        k = self.num_hashes
        n = self.item_count
        m = self.size
        if m == 0:
            return 1.0
        return (1 - math.exp(-k * n / m)) ** k
    
    def __repr__(self):
        return (f"BloomFilter(size={self.size:,}, "
                f"num_hashes={self.num_hashes}, "
                f"items={self.item_count:,}, "
                f"memory={self.memory_usage()/1024:.2f}KB)")


if __name__ == "__main__":
    print("=== Bloom Filter 기본 테스트 ===")
    bf = BloomFilter(size=100000, num_hashes=5)
    
    test_items = [f"product_{i}" for i in range(1000)]
    for item in test_items:
        bf.add(item)
    
    print(f"삽입된 원소 수: {bf.item_count:,}")
    print(f"메모리 사용량: {bf.memory_usage() / 1024:.2f} KB")
    print(f"이론적 FPR: {bf.expected_fpr():.6f}")
    
    fn = sum(1 for item in test_items if not bf.contains(item))
    print(f"False Negative 수: {fn} (반드시 0이어야 함)")
    
    fake_items = [f"fake_{i}" for i in range(1000)]
    fp = sum(1 for item in fake_items if bf.contains(item))
    print(f"False Positive 수: {fp} / 1000 (FPR: {fp/1000:.4f})")
    print(f"\n{bf}")
