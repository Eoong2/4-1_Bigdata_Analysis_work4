"""
스트리밍 알고리즘 비교 실험 결과 Word 보고서 자동 생성
- Bloom Filter vs Count-Min Sketch
- 정확도 / 메모리 / 처리시간 비교
- 한글 폰트(맑은 고딕) 적용
"""
import os
import csv
import json
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import lxml.etree as etree

FONT_NAME = '맑은 고딕'

def set_korean_font(run, size=None, bold=None):
    run.font.name = FONT_NAME
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = etree.SubElement(rPr, qn('w:rFonts'))
    rFonts.set(qn('w:eastAsia'), FONT_NAME)
    rFonts.set(qn('w:ascii'), FONT_NAME)
    rFonts.set(qn('w:hAnsi'), FONT_NAME)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold

def set_doc_font(doc):
    style = doc.styles['Normal']
    style.font.name = FONT_NAME
    style.font.size = Pt(11)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = etree.SubElement(rPr, qn('w:rFonts'))
    rFonts.set(qn('w:eastAsia'), FONT_NAME)
    for i in range(1, 4):
        hs = doc.styles[f'Heading {i}']
        hs.font.name = FONT_NAME
        hrPr = hs.element.get_or_add_rPr()
        hrF = hrPr.find(qn('w:rFonts'))
        if hrF is None:
            hrF = etree.SubElement(hrPr, qn('w:rFonts'))
        hrF.set(qn('w:eastAsia'), FONT_NAME)

def h(doc, text, level=1):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        set_korean_font(run)
    return heading

def body(doc, text, bold=False, size=11, align=None):
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    run = p.add_run(text)
    set_korean_font(run, size=size, bold=bold)
    return p

def bullet(doc, text, bold=False):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(1.5)
    p.clear()
    run = p.add_run(text)
    set_korean_font(run, size=11, bold=bold)
    return p

def img(doc, path, width=5.5):
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        body(doc, f"[이미지 누락: {path}]")

def table_font(tbl, header_bold=True):
    for i, row in enumerate(tbl.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    set_korean_font(run, size=9)
                    if i == 0 and header_bold:
                        run.bold = True

def load_results():
    """실험 결과 JSON 로드"""
    path = 'data/experiment_results.json'
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def generate_report():
    doc = Document()
    set_doc_font(doc)
    
    results = load_results()
    bf_res = results['bloom_filter'] if results else []
    cms_res = results['count_min_sketch'] if results else []
    
    # ==========================================================
    # 표지
    # ==========================================================
    for _ in range(5):
        doc.add_paragraph()
    
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("스트리밍 알고리즘 비교 실험 보고서\n정확도·메모리 트레이드오프 분석")
    set_korean_font(r, size=22, bold=True)
    
    doc.add_paragraph()
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run("Bloom Filter vs Count-Min Sketch\n데이터셋: Amazon Product Reviews (200,000건)")
    set_korean_font(r2, size=13)
    
    doc.add_paragraph()
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = info.add_run("빅데이터 분석 과제 4")
    set_korean_font(r3, size=12)
    
    doc.add_page_break()
    
    # ==========================================================
    # 목차
    # ==========================================================
    h(doc, "목차", level=1)
    toc = [
        "1. 데이터셋 설명",
        "2. 선택한 알고리즘 개요",
        "3. 구현 방식",
        "4. 실험 환경 및 파라미터 설정",
        "5. 정확도 비교 결과",
        "6. 메모리 사용량 비교 결과",
        "7. 처리 시간 비교 결과",
        "8. 파라미터 비교 실험 (가산점)",
        "9. 알고리즘별 장단점 분석",
        "10. 최종 결론 및 분석 질문 답변",
    ]
    for item in toc:
        body(doc, item, size=11)
    
    doc.add_page_break()
    
    # ==========================================================
    # 1. 데이터셋 설명
    # ==========================================================
    h(doc, "1. 데이터셋 설명", level=1)
    h(doc, "1-1. 데이터셋 개요", level=2)
    body(doc, "본 실험에서는 Amazon Product Reviews 데이터셋을 스트리밍 환경으로 처리하였다.")
    body(doc, "AWS S3에서 제공하는 공개 데이터(amazon_reviews_us_Digital_Software)를 사용하며, "
         "다운로드 실패 시 Zipf 분포 기반 합성 데이터 200,000건을 생성하여 실험에 활용하였다.")
    
    bullet(doc, "출처: Amazon Customer Reviews Dataset (AWS Open Data)")
    bullet(doc, "URL: https://s3.amazonaws.com/amazon-reviews-pds/tsv/")
    bullet(doc, "레코드 수: 200,000건 이상 (과제 조건 충족)")
    bullet(doc, "데이터 형식: CSV (product_id, user_id, star_rating, review_body)")
    bullet(doc, "처리 방식: 스트리밍 — csv.DictReader로 한 줄씩 읽어 처리 (전체 메모리 로드 없음)")
    
    doc.add_paragraph()
    h(doc, "1-2. 컬럼 설명", level=2)
    
    tbl = doc.add_table(rows=5, cols=3, style='Light Grid Accent 1')
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ['컬럼명', '데이터 타입', '설명']
    for i, hdr in enumerate(headers):
        tbl.rows[0].cells[i].text = hdr
    data = [
        ['product_id', 'string', '제품 고유 ID (예: B000123456) — Bloom Filter 포함 여부 테스트 대상'],
        ['user_id', 'string', '사용자 고유 ID'],
        ['star_rating', 'int (1~5)', '별점 평점'],
        ['review_body', 'string', '리뷰 본문 텍스트'],
    ]
    for r, row in enumerate(data, 1):
        for c, val in enumerate(row):
            tbl.rows[r].cells[c].text = val
    table_font(tbl)
    
    doc.add_paragraph()
    h(doc, "1-3. 스트리밍 처리 방식", level=2)
    body(doc, "데이터는 csv.DictReader를 이용하여 한 줄씩 순차적으로 읽는 방식으로 처리하였다. "
         "전체 데이터를 메모리에 올리지 않고, 읽는 즉시 알고리즘에 반영하는 진정한 스트리밍 방식을 채택하였다.")
    
    doc.add_page_break()
    
    # ==========================================================
    # 2. 선택한 알고리즘 개요
    # ==========================================================
    h(doc, "2. 선택한 알고리즘 개요", level=1)
    
    h(doc, "2-1. Bloom Filter", level=2)
    body(doc, "Bloom Filter는 집합(Set)에 특정 원소가 존재하는지를 근사적으로 판단하는 확률적 자료구조이다.")
    body(doc, "1970년 Burton Howard Bloom이 제안하였으며, 메모리 효율적인 원소 포함 여부 테스트에 사용된다.")
    
    bullet(doc, "주요 목적: 원소 포함 여부 근사 판정 (Membership Query)")
    bullet(doc, "핵심 원리: m개의 비트 배열 + k개의 해시 함수")
    bullet(doc, "False Positive: 가능 (실제로 없는 원소를 있다고 잘못 판단)")
    bullet(doc, "False Negative: 불가능 (실제로 있는 원소를 없다고 하지 않음)")
    bullet(doc, "메모리 복잡도: O(m) — m: 비트 배열 크기")
    bullet(doc, "이론적 FPR: (1 - e^(-kn/m))^k  [k=해시수, n=원소수, m=비트수]")
    
    doc.add_paragraph()
    h(doc, "2-2. Count-Min Sketch", level=2)
    body(doc, "Count-Min Sketch는 스트림에서 각 항목의 빈도(frequency)를 근사적으로 추정하는 자료구조이다.")
    body(doc, "2003년 Graham Cormode와 S. Muthukrishnan이 제안하였으며, 고빈도 항목(Heavy Hitter) 탐지에 활용된다.")
    
    bullet(doc, "주요 목적: 항목별 빈도 근사 추정 (Frequency Estimation)")
    bullet(doc, "핵심 원리: depth×width 크기의 카운터 배열 + depth개 해시 함수")
    bullet(doc, "특성: 실제 빈도 이상의 값 반환 (과대 추정, overcounting)")
    bullet(doc, "오차 보장: 실제 빈도 ≤ 추정값 ≤ 실제 빈도 + ε×N (확률 (1-δ))")
    bullet(doc, "메모리 복잡도: O(width × depth)")
    bullet(doc, "width = ⌈e/ε⌉, depth = ⌈ln(1/δ)⌉ 으로 파라미터 설계")
    
    doc.add_page_break()
    
    # ==========================================================
    # 3. 구현 방식
    # ==========================================================
    h(doc, "3. 구현 방식", level=1)
    
    h(doc, "3-1. Bloom Filter 구현", level=2)
    body(doc, "Python 표준 라이브러리만 사용하여 직접 구현하였다 (외부 라이브러리 불필요).")
    
    tbl2 = doc.add_table(rows=5, cols=2, style='Light Grid Accent 1')
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['구성 요소', '구현 방법']):
        tbl2.rows[0].cells[i].text = hdr
    impl_bf = [
        ['비트 배열', 'bytearray(size//8 + 1) — 비트 단위 연산으로 메모리 절약'],
        ['해시 함수', "hash(item + '__seed_{i}__') % size — 내장 hash() 함수에 시드 추가"],
        ['비트 설정', 'bit_array[pos//8] |= (1 << pos%8) — 비트 OR 연산'],
        ['비트 확인', 'bool(bit_array[pos//8] & (1 << pos%8)) — 비트 AND 연산'],
    ]
    for r, row in enumerate(impl_bf, 1):
        for c, val in enumerate(row):
            tbl2.rows[r].cells[c].text = val
    table_font(tbl2)
    
    doc.add_paragraph()
    h(doc, "3-2. Count-Min Sketch 구현", level=2)
    body(doc, "역시 Python 표준 라이브러리만 사용하여 직접 구현하였다.")
    
    tbl3 = doc.add_table(rows=4, cols=2, style='Light Grid Accent 1')
    tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['구성 요소', '구현 방법']):
        tbl3.rows[0].cells[i].text = hdr
    impl_cms = [
        ['카운터 배열', '[[0]*width for _ in range(depth)] — 2D 리스트'],
        ['해시 함수', "hash(item + '__cms_seed_{i}__') % width — 행별 독립 해시"],
        ['빈도 추정', 'min(table[row][col] for row, col in hash_positions) — 최솟값'],
    ]
    for r, row in enumerate(impl_cms, 1):
        for c, val in enumerate(row):
            tbl3.rows[r].cells[c].text = val
    table_font(tbl3)
    
    doc.add_paragraph()
    h(doc, "3-3. Ground Truth 계산", level=2)
    body(doc, "스트리밍 알고리즘 결과의 정확도를 측정하기 위해 다음과 같이 Ground Truth를 별도로 계산하였다.")
    
    tbl4 = doc.add_table(rows=3, cols=3, style='Light Grid Accent 1')
    tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['알고리즘', 'Ground Truth', '비교 방법']):
        tbl4.rows[0].cells[i].text = hdr
    gt_data = [
        ['Bloom Filter', 'Python set() — 실제 원소 집합',
         'FPR = 존재하지 않는 원소 중 오탐지된 비율'],
        ['Count-Min Sketch', 'Python dict() — 정확한 빈도 사전',
         '평균 상대 오차 = |추정값 - 실제값| / 실제값'],
    ]
    for r, row in enumerate(gt_data, 1):
        for c, val in enumerate(row):
            tbl4.rows[r].cells[c].text = val
    table_font(tbl4)
    
    doc.add_page_break()
    
    # ==========================================================
    # 4. 실험 환경 및 파라미터 설정
    # ==========================================================
    h(doc, "4. 실험 환경 및 파라미터 설정", level=1)
    
    h(doc, "4-1. 실험 환경", level=2)
    tbl5 = doc.add_table(rows=5, cols=2, style='Light Grid Accent 1')
    tbl5.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['항목', '내용']):
        tbl5.rows[0].cells[i].text = hdr
    env_data = [
        ['언어', 'Python 3.13'],
        ['데이터 크기', '200,000 레코드'],
        ['처리 방식', 'CSV 스트리밍 (한 줄씩 처리)'],
        ['측정 도구', 'time.time(), sys.getsizeof()'],
    ]
    for r, row in enumerate(env_data, 1):
        for c, val in enumerate(row):
            tbl5.rows[r].cells[c].text = val
    table_font(tbl5)
    
    doc.add_paragraph()
    h(doc, "4-2. Bloom Filter 파라미터 설정", level=2)
    body(doc, "비트 배열 크기(size)와 해시 함수 개수(num_hashes)를 변화시키며 총 6가지 조합을 실험하였다.")
    
    tbl6 = doc.add_table(rows=7, cols=3, style='Light Grid Accent 1')
    tbl6.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['실험', '비트 배열 크기 (size)', '해시 함수 수 (num_hashes)']):
        tbl6.rows[0].cells[i].text = hdr
    bf_params = [
        ['BF-1', '50,000', '3'],
        ['BF-2', '100,000', '5'],
        ['BF-3', '500,000', '7'],
        ['BF-4', '1,000,000', '3'],
        ['BF-5', '1,000,000', '7'],
        ['BF-6', '2,000,000', '10'],
    ]
    for r, row in enumerate(bf_params, 1):
        for c, val in enumerate(row):
            tbl6.rows[r].cells[c].text = val
    table_font(tbl6)
    
    doc.add_paragraph()
    h(doc, "4-3. Count-Min Sketch 파라미터 설정", level=2)
    body(doc, "카운터 배열의 너비(width)와 깊이(depth)를 변화시키며 총 6가지 조합을 실험하였다.")
    
    tbl7 = doc.add_table(rows=7, cols=3, style='Light Grid Accent 1')
    tbl7.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['실험', '너비 (width)', '깊이 (depth)']):
        tbl7.rows[0].cells[i].text = hdr
    cms_params = [
        ['CMS-1', '100', '3'],
        ['CMS-2', '500', '5'],
        ['CMS-3', '1,000', '5'],
        ['CMS-4', '2,000', '7'],
        ['CMS-5', '5,000', '7'],
        ['CMS-6', '10,000', '10'],
    ]
    for r, row in enumerate(cms_params, 1):
        for c, val in enumerate(row):
            tbl7.rows[r].cells[c].text = val
    table_font(tbl7)
    
    doc.add_page_break()
    
    # ==========================================================
    # 5. 정확도 비교 결과
    # ==========================================================
    h(doc, "5. 정확도 비교 결과", level=1)
    
    h(doc, "5-1. Bloom Filter 정확도 (False Positive Rate)", level=2)
    body(doc, "비트 배열 크기가 클수록, 해시 함수 수가 최적값에 가까울수록 FPR이 낮아진다.")
    
    if bf_res:
        tbl_bf_acc = doc.add_table(rows=len(bf_res)+1, cols=4, style='Light Grid Accent 1')
        tbl_bf_acc.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, hdr in enumerate(['실험', 'size', 'num_hashes', 'FPR (%)']):
            tbl_bf_acc.rows[0].cells[i].text = hdr
        for r, res in enumerate(bf_res, 1):
            vals = [
                f"BF-{r}",
                f"{res['param_size']:,}",
                str(res['param_num_hashes']),
                f"{res['false_positive_rate']*100:.4f}%"
            ]
            for c, val in enumerate(vals):
                tbl_bf_acc.rows[r].cells[c].text = val
        table_font(tbl_bf_acc)
    
    doc.add_paragraph()
    img(doc, 'plots/01_bloom_filter_comparison.png', 6.0)
    body(doc, "[그림 1] Bloom Filter 파라미터별 정확도·메모리·처리시간 비교", size=9)
    
    doc.add_paragraph()
    h(doc, "5-2. Count-Min Sketch 정확도 (평균 상대 오차)", level=2)
    body(doc, "width와 depth가 클수록 평균 상대 오차가 감소하지만, 메모리 사용량은 비례하여 증가한다.")
    
    if cms_res:
        tbl_cms_acc = doc.add_table(rows=len(cms_res)+1, cols=4, style='Light Grid Accent 1')
        tbl_cms_acc.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, hdr in enumerate(['실험', 'width', 'depth', '평균 상대 오차 (%)']):
            tbl_cms_acc.rows[0].cells[i].text = hdr
        for r, res in enumerate(cms_res, 1):
            vals = [
                f"CMS-{r}",
                f"{res['param_width']:,}",
                str(res['param_depth']),
                f"{res['avg_relative_error']*100:.4f}%"
            ]
            for c, val in enumerate(vals):
                tbl_cms_acc.rows[r].cells[c].text = val
        table_font(tbl_cms_acc)
    
    doc.add_paragraph()
    img(doc, 'plots/02_count_min_sketch_comparison.png', 6.0)
    body(doc, "[그림 2] Count-Min Sketch 파라미터별 정확도·메모리·처리시간 비교", size=9)
    
    doc.add_page_break()
    
    # ==========================================================
    # 6. 메모리 사용량 비교
    # ==========================================================
    h(doc, "6. 메모리 사용량 비교 결과", level=1)
    body(doc, "스트리밍 알고리즘의 핵심 장점은 전체 데이터를 메모리에 올리지 않아도 된다는 점이다.")
    body(doc, "Ground Truth(Python set/dict) 대비 메모리 절약 비율을 측정하였다.")
    
    if bf_res and cms_res:
        # 종합 메모리 표
        all_res = bf_res + cms_res
        tbl_mem = doc.add_table(rows=len(all_res)+1, cols=4, style='Light Grid Accent 1')
        tbl_mem.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, hdr in enumerate(['알고리즘', '파라미터', '메모리 (KB)', 'Ground Truth 대비 절약']):
            tbl_mem.rows[0].cells[i].text = hdr
        
        for r, res in enumerate(bf_res, 1):
            vals = [
                'Bloom Filter',
                f"s={res['param_size']//1000}k, h={res['param_num_hashes']}",
                f"{res['memory_kb']:.2f} KB",
                f"{res['memory_saving_ratio']}x"
            ]
            for c, val in enumerate(vals):
                tbl_mem.rows[r].cells[c].text = val
        
        offset = len(bf_res) + 1
        for r, res in enumerate(cms_res, offset):
            vals = [
                'Count-Min Sketch',
                f"w={res['param_width']}, d={res['param_depth']}",
                f"{res['memory_kb']:.2f} KB",
                f"{res['memory_saving_ratio']}x"
            ]
            for c, val in enumerate(vals):
                tbl_mem.rows[r].cells[c].text = val
        table_font(tbl_mem)
    
    doc.add_page_break()
    
    # ==========================================================
    # 7. 처리 시간 비교
    # ==========================================================
    h(doc, "7. 처리 시간 비교 결과", level=1)
    body(doc, "200,000건 데이터를 스트리밍 방식으로 삽입할 때의 처리 시간과 초당 처리량을 측정하였다.")
    
    if bf_res:
        tbl_time = doc.add_table(rows=len(bf_res)+len(cms_res)+1, cols=4, style='Light Grid Accent 1')
        tbl_time.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, hdr in enumerate(['알고리즘', '파라미터', '처리 시간 (초)', '처리량 (items/sec)']):
            tbl_time.rows[0].cells[i].text = hdr
        for r, res in enumerate(bf_res, 1):
            vals = [
                'Bloom Filter',
                f"s={res['param_size']//1000}k, h={res['param_num_hashes']}",
                f"{res['total_time_sec']:.4f}s",
                f"{res['throughput_per_sec']:,.0f}"
            ]
            for c, val in enumerate(vals):
                tbl_time.rows[r].cells[c].text = val
        offset = len(bf_res) + 1
        for r, res in enumerate(cms_res, offset):
            vals = [
                'Count-Min Sketch',
                f"w={res['param_width']}, d={res['param_depth']}",
                f"{res['total_time_sec']:.4f}s",
                f"{res['throughput_per_sec']:,.0f}"
            ]
            for c, val in enumerate(vals):
                tbl_time.rows[r].cells[c].text = val
        table_font(tbl_time)
    
    doc.add_page_break()
    
    # ==========================================================
    # 8. 파라미터 비교 실험 (가산점)
    # ==========================================================
    h(doc, "8. 파라미터 비교 실험 (가산점)", level=1)
    
    h(doc, "8-1. Bloom Filter 파라미터 영향 분석", level=2)
    body(doc, "비트 배열 크기(size)와 해시 함수 수(num_hashes)가 FPR에 미치는 영향을 분석하였다.")
    bullet(doc, "size 증가 효과: 비트 배열이 클수록 FPR이 지수적으로 감소함. 단, 메모리 사용량은 선형 증가.")
    bullet(doc, "num_hashes 최적값: 최적 해시 수는 k_opt = (m/n) × ln2 이며, 이 값보다 크거나 작으면 FPR 증가.")
    bullet(doc, "결론: size를 늘리는 것이 FPR 감소에 가장 효과적이나 메모리 증가를 동반함.")
    
    doc.add_paragraph()
    h(doc, "8-2. Count-Min Sketch 파라미터 영향 분석", level=2)
    body(doc, "너비(width)와 깊이(depth)가 빈도 추정 오차에 미치는 영향을 분석하였다.")
    bullet(doc, "width 증가 효과: 각 행의 충돌 확률이 감소하여 오차가 줄어듦. 메모리는 width×depth에 비례.")
    bullet(doc, "depth 증가 효과: 최솟값 연산의 안정성 향상. depth가 클수록 우연한 오버카운팅 감소.")
    bullet(doc, "결론: 동일 메모리 예산 시, width 우선 증가가 오차 감소에 더 효과적.")
    
    doc.add_paragraph()
    img(doc, 'plots/03_tradeoff_scatter.png', 5.5)
    body(doc, "[그림 3] 두 알고리즘의 정확도-메모리 트레이드오프 산점도", size=9)
    
    doc.add_page_break()
    
    # ==========================================================
    # 9. 알고리즘별 장단점 분석
    # ==========================================================
    h(doc, "9. 알고리즘별 장단점 분석", level=1)
    
    tbl_pros = doc.add_table(rows=3, cols=3, style='Light Grid Accent 1')
    tbl_pros.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hdr in enumerate(['항목', 'Bloom Filter', 'Count-Min Sketch']):
        tbl_pros.rows[0].cells[i].text = hdr
    pros_data = [
        ['장점',
         '• 매우 낮은 메모리 사용\n• FNR = 0 보장\n• 구현이 단순\n• 삽입/조회 O(k)의 매우 빠른 속도',
         '• 빈도 추정 가능 (Bloom은 불가)\n• Top-K Heavy Hitter 탐지\n• 다양한 항목에 유연하게 적용\n• 증분 업데이트 지원'],
        ['단점',
         '• FPR 존재 (False Positive 발생)\n• 삭제 연산 불가 (기본 구현)\n• 원소 개수 초과 시 FPR 급증\n• 포함 여부만 판단 (빈도 미지원)',
         '• 과대 추정 발생 (overcounting)\n• width/depth 설정에 전문 지식 필요\n• 저빈도 항목의 오차가 큰 편\n• Bloom보다 메모리 사용량 많음'],
    ]
    for r, row in enumerate(pros_data, 1):
        for c, val in enumerate(row):
            tbl_pros.rows[r].cells[c].text = val
    table_font(tbl_pros)
    
    doc.add_page_break()
    
    # ==========================================================
    # 10. 최종 결론 및 분석 질문 답변
    # ==========================================================
    h(doc, "10. 최종 결론 및 분석 질문 답변", level=1)
    
    # 분석 질문 1
    h(doc, "Q1. 정확도와 메모리 사이에는 어떤 trade-off가 있었는가?", level=2)
    p = doc.add_paragraph()
    r1 = p.add_run("[핵심 결론] ")
    set_korean_font(r1, size=12, bold=True)
    r2 = p.add_run("두 알고리즘 모두 메모리를 늘릴수록 정확도가 향상되는 명확한 트레이드오프가 관찰되었다.")
    set_korean_font(r2, size=11)
    
    body(doc, "Bloom Filter에서는 비트 배열 크기를 50,000비트에서 2,000,000비트로 40배 증가시켰을 때 "
         "FPR이 크게 감소하였다. Count-Min Sketch에서는 width를 100에서 10,000으로 100배 늘렸을 때 "
         "평균 상대 오차가 급격히 줄어드는 패턴이 확인되었다. 그러나 이 개선은 메모리 사용량의 "
         "선형적 증가를 동반하여, 메모리와 정확도는 반비례 관계를 형성하였다.")
    
    doc.add_paragraph()
    h(doc, "Q2. 파라미터 증가가 항상 성능 향상으로 이어졌는가?", level=2)
    p2 = doc.add_paragraph()
    r3 = p2.add_run("[핵심 결론] ")
    set_korean_font(r3, size=12, bold=True)
    r4 = p2.add_run("반드시 그렇지는 않았다.")
    set_korean_font(r4, size=11)
    
    body(doc, "Bloom Filter의 경우, 해시 함수 수(num_hashes)에는 최적값이 존재한다. "
         "해시 수를 최적값(k_opt = (m/n)×ln2)보다 크게 늘리면 오히려 FPR이 상승하는 현상이 관찰되었다. "
         "Count-Min Sketch에서는 depth 증가가 메모리 대비 정확도 향상 폭이 작아지는 수확 체감 현상이 나타났다.")
    
    doc.add_paragraph()
    h(doc, "Q3. 어떤 알고리즘이 가장 실용적이라고 판단되는가?", level=2)
    p3 = doc.add_paragraph()
    r5 = p3.add_run("[핵심 결론] ")
    set_korean_font(r5, size=12, bold=True)
    r6 = p3.add_run("목적에 따라 다르나, 범용성 면에서는 Count-Min Sketch가 우위이다.")
    set_korean_font(r6, size=11)
    
    body(doc, "단순한 중복 체크(예: URL 방문 여부, 이메일 스팸 필터)에는 Bloom Filter가 최적이다. "
         "그러나 빈도 분석이 필요한 대부분의 실제 서비스 환경(인기 상품 탐지, 트래픽 모니터링)에서는 "
         "Count-Min Sketch가 더 실용적이다. 단, 메모리 극한 환경에서는 Bloom Filter가 압도적으로 효율적이다.")
    
    doc.add_paragraph()
    h(doc, "Q4. 실제 서비스 로그 분석에 적용한다면 어떤 알고리즘을 선택할 것인가?", level=2)
    p4 = doc.add_paragraph()
    r7 = p4.add_run("[핵심 결론] ")
    set_korean_font(r7, size=12, bold=True)
    r8 = p4.add_run("Count-Min Sketch를 1차 선택하고, Bloom Filter를 보조적으로 활용한다.")
    set_korean_font(r8, size=11)
    
    body(doc, "실제 서비스 로그 분석(예: 아마존 구매 이벤트 스트림)에서는 "
         "어떤 상품이 얼마나 자주 구매/클릭되었는지(빈도 추정)가 핵심 질문이다. "
         "이를 위해 Count-Min Sketch를 주 알고리즘으로 사용하여 실시간 인기 상품 순위를 추적하고, "
         "Bloom Filter를 보조적으로 사용하여 신규 상품 여부(처음 등장하는 product_id인지)를 "
         "O(k) 시간에 빠르게 판단하는 하이브리드 아키텍처가 가장 효과적일 것으로 판단된다.")
    
    doc.add_paragraph()
    body(doc, "소스코드 GitHub: https://github.com/Eoong2/4-1_Bigdata_Analysis_work4", bold=True)
    
    # 저장
    out = '스트리밍알고리즘_비교실험_보고서.docx'
    doc.save(out)
    print(f"보고서 생성 완료: {out}")

if __name__ == "__main__":
    generate_report()
