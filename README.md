# 🔄 스트리밍 알고리즘 비교 실험

## 과제 개요
대용량 데이터 스트림 환경에서 전체 데이터를 저장하지 않고 근사 계산을 수행하는
스트리밍 알고리즘을 구현하고, 정확도·메모리·처리시간 측면에서 비교 분석한 프로젝트입니다.

## 선택 알고리즘
- **Bloom Filter**: 원소 포함 여부 근사 판정
- **Count-Min Sketch**: 항목별 빈도 근사 추정

## 데이터셋
- Amazon Product Reviews (합성 데이터, Zipf 분포 기반)
- 레코드 수: 200,000건 / 고유 제품 수: 4,715개
- 처리 방식: CSV 스트리밍 (한 줄씩 처리)

## 프로젝트 구조
```
├── src/
│   ├── download_data.py      # 데이터 다운로드 및 합성 데이터 생성
│   ├── bloom_filter.py       # Bloom Filter 구현
│   ├── count_min_sketch.py   # Count-Min Sketch 구현
│   ├── experiment.py         # 실험 엔진 (파라미터 비교 포함)
│   └── generate_report.py    # Word 보고서 자동 생성
├── data/                     # 실험 결과 데이터 (CSV, JSON)
└── plots/                    # 시각화 그래프 이미지
```

## 실행 방법
```bash
# 1. 필수 라이브러리 설치
pip install matplotlib python-docx

# 2. 순서대로 실행
python src/download_data.py     # 데이터 준비
python src/experiment.py        # 실험 실행 (파라미터 비교 포함)
python src/generate_report.py   # Word 보고서 생성
```

## 주요 실험 결과

### Bloom Filter
| 실험 | size | num_hashes | FPR | 메모리 |
|------|------|-----------|-----|--------|
| BF-1 | 50,000 | 3 | 1.54% | 6.1 KB |
| BF-2 | 100,000 | 5 | 0.07% | 12.2 KB |
| BF-3 | 500,000 | 7 | 0.00% | 61 KB |
| BF-6 | 2,000,000 | 10 | 0.00% | 244 KB |

### Count-Min Sketch
| 실험 | width | depth | 평균 오차 | 메모리 |
|------|-------|-------|---------|--------|
| CMS-1 | 100 | 3 | 17,527% | 1.2 KB |
| CMS-4 | 2,000 | 7 | 59.5% | 54.7 KB |
| CMS-5 | 5,000 | 7 | 1.9% | 136.7 KB |
| CMS-6 | 10,000 | 10 | 0.00% | 390.6 KB |

## 결론
- 메모리와 정확도 사이에는 명확한 트레이드오프가 존재
- Bloom Filter: 메모리 극한 환경에서 압도적 효율 (FNR = 0 보장)
- Count-Min Sketch: 빈도 추정 가능 — 실제 서비스 로그 분석에 적합
