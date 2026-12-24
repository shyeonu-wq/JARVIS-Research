# JARVIS Research

[![JARVIS Research CI](https://github.com/shyeonu-wq/JARVIS-Research/actions/workflows/ci.yml/badge.svg)](https://github.com/shyeonu-wq/JARVIS-Research/actions/workflows/ci.yml)

### A Reproducible Quantitative Research Framework for Equity Markets

![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Tests](https://img.shields.io/badge/Unit_Tests-128_passed-15803D)
![Data](https://img.shields.io/badge/Data-Synthetic_Only-64748B)
![Status](https://img.shields.io/badge/Status-Research_Prototype-2563EB)

JARVIS Research는 주식시장의 가격, 기업 재무정보 및 거시경제
변수를 활용한 예측 모델을 설계하고, 예측 결과의 통계적 성능과
포트폴리오 수준의 경제적 유효성을 검증하기 위한 정량적 연구
프레임워크입니다.

데이터 생성부터 시점 정렬, 특성 공학, 머신러닝, 시계열 검증,
거래비용을 반영한 백테스트 및 위험 분석까지의 전 과정을
재현 가능한 연구 파이프라인으로 구현했습니다.

본 공개 저장소는 외부 금융 데이터나 API 인증정보에 의존하지
않으며, 자체 생성한 합성 데이터만을 사용합니다.

> **Research scope:** 본 프로젝트는 연구 및 교육 목적의
> 프로토타입입니다. 합성 데이터 실험은 시스템의 동작과
> 연구 방법론을 검증하기 위한 것으로, 실제 시장에서의
> 예측력이나 투자 수익성을 입증하지 않습니다.

---

## 01. Project Overview

### Motivation

금융 시계열 예측에서는 모델의 정확도뿐 아니라 데이터의
실제 이용 가능 시점, 학습 및 평가 구간의 시간적 독립성,
거래비용, 자본 배분과 위험 노출을 함께 고려해야 합니다.

특히 높은 분류 정확도가 반드시 높은 투자 수익률로
이어지는 것은 아니며, 미래 정보 누출이나 비현실적인
거래 가정은 연구 결과를 왜곡할 수 있습니다.

JARVIS Research는 이러한 문제를 개별 모델의 성능 개선이
아닌 전체 연구 시스템의 설계 문제로 접근합니다.

### Research Questions

1. 서로 다른 시점에 공개되는 가격, 재무 및 거시경제
   정보를 어떻게 시간적으로 일관되게 결합할 수 있는가?
2. 미래 수익률을 예측하는 모델을 평가할 때 학습 구간과
   평가 구간 사이의 정보 중첩을 어떻게 방지할 수 있는가?
3. 분류 성능의 차이는 거래비용을 반영한 포트폴리오
   성과에서도 유지되는가?
4. 전략별 위험 및 수익률 차이는 예측력과 자본 노출
   차이 중 무엇으로 설명될 수 있는가?
5. 동일한 실행 환경에서 연구 결과를 재현할 수 있는가?

---

## 02. Research Highlights

| Component | Implementation |
|---|---|
| Data generation | Synthetic OHLCV, financial statements and macro vintages |
| Research universe | 5 synthetic equities |
| Market calendar | 1,000 simulated trading weekdays |
| Raw panel | 5,000 symbol-date observations |
| Feature engineering | 14 predictive features |
| Prediction horizon | Next-session open to fifth-session close |
| Temporal validation | Chronological 60/20/20 calendar split with purging |
| Predictive models | Logistic regression, random forest, XGBoost |
| Ensemble | Equal-weight probability averaging |
| Classification baselines | Always-up and training prevalence |
| Portfolio strategies | 5 strategies |
| Transaction costs | 0, 10, 30 and 50 bp |
| Backtest simulations | 20 |
| Risk evaluation | Drawdown, volatility, Sharpe ratio and exposure |
| Automated testing | 128 locally passed tests |

### Key Design Principles

- **Point-in-Time Consistency:** 재무 공시일과 거시경제
  데이터의 이용 가능 시점을 고려한 데이터 정렬
- **Temporal Separation:** 미래 수익률 산출 구간이
  다음 평가 구간과 중첩되는 표본 제거
- **Modular Architecture:** 데이터 생성, 변수 설계,
  학습, 거래 시뮬레이션 및 위험 분석의 분리
- **Economic Evaluation:** 분류 정확도와 거래비용을
  반영한 투자 성과의 분리 평가
- **Reproducibility:** 고정된 난수 시드, 라이브러리 버전,
  자동화 테스트 및 반복 실행 검증

---

## 03. System Architecture

![JARVIS Research Architecture](assets/architecture.svg)

전체 연구 과정은 다음의 일곱 단계로 구성됩니다.

| Stage | Responsibility |
|---|---|
| Synthetic Data Generation | 가격, 재무제표, 거시경제 데이터 생성 |
| Point-in-Time Alignment | 관측일 기준 이용 가능한 정보 연결 |
| Feature Engineering | 기술적 지표 및 재무·거시경제 변수 계산 |
| Chronological Dataset | 미래 수익률 라벨 및 시간 순서 기반 분할 |
| Predictive Modeling | 모델 학습 및 상승 확률 추정 |
| Portfolio Simulation | 거래 규칙, 자본 배분 및 거래비용 적용 |
| Research Evaluation | 예측 성능, 수익률 및 위험 지표 분석 |

자동화 테스트와 재현성 검증은 특정 단계에 한정되지 않고
전체 연구 파이프라인에 적용됩니다.

---

## 04. Research Methodology

### 4.1. Synthetic Data Generation

공개용 실험은 실제 금융 데이터에 의존하지 않고
독립적으로 실행할 수 있도록 설계했습니다.

- Market data: 시가, 고가, 저가, 종가 및 거래량
- Financial data: 자산, 부채, 자본, 매출액,
  영업이익, 당기순이익 및 재무비율
- Macro data: 관측일과 공개일, 수정 이력을 갖는
  합성 거시경제 시계열

시장 데이터에는 공통 시장 요인과 종목별 확률적 변동을
반영합니다. 재무 데이터는 회계 항등식을 만족하도록
생성하며, 분기 손익과 연초 이후 누적 손익을 구분합니다.

합성 데이터는 실제 시장의 분포나 가격 형성 구조를
정밀하게 모사하기 위한 것이 아닙니다.

### 4.2. Point-in-Time Alignment

금융 데이터는 관측 시점과 실제 이용 가능 시점이
서로 다를 수 있습니다.

재무정보는 해당 거래일 이전에 공개된 공시만 연결하고,
거시경제 정보는 관측일 및 빈티지 유효기간을 확인하여
설정된 정보 이용 기준일에 사용 가능한 값을 선택합니다.

거시경제 데이터에는 거래일 기준 2일의 달력일
시차를 적용합니다.

이러한 설계는 미래에 공개되거나 수정된 정보를
과거의 예측 변수로 사용하는 오류를 방지하기 위한
것입니다.

### 4.3. Feature Engineering

모델 입력 변수는 총 14개입니다.

| Category | Feature | Description |
|---|---|---|
| Technical | ret1 | 일간 종가 수익률 |
| Technical | vol20 | 20일 수익률 변동성 |
| Technical | close_vs_ma5 | 5일 이동평균 대비 종가 |
| Technical | close_vs_ma20 | 20일 이동평균 대비 종가 |
| Technical | close_vs_ma60 | 60일 이동평균 대비 종가 |
| Technical | rsi14 | 14기간 상대강도지수 |
| Technical | macd_rel | 종가로 정규화한 MACD |
| Technical | signal_rel | 종가로 정규화한 MACD Signal |
| Financial | fin_debt_to_equity_pct | 부채비율 |
| Financial | fin_operating_margin_ytd_pct | 누적 영업이익률 |
| Macro | DEXKOUS | 합성 환율 변수 |
| Macro | DCOILWTICO | 합성 원유 가격 변수 |
| Macro | NASDAQCOM | 합성 주가지수 변수 |
| Macro | VIXCLS | 합성 변동성 지수 변수 |

거시경제 변수명은 기존 데이터 인터페이스와의 호환성을
위한 식별자이며, 실제 해당 금융 시계열을 사용하지 않습니다.

이동평균과 기술적 지표 계산에 필요한 초기 관측 구간은
모델 학습 대상에서 제외합니다.

### 4.4. Forward Return and Target Definition

거래일 t의 정보를 바탕으로 신호를 생성하고,
다음 거래일 시가에 진입하여 다섯 번째 거래일
종가에 청산하는 구조를 사용합니다.

$$
r_{i,t}^{(5)}
=
\frac{C_{i,t+5}}{O_{i,t+1}}-1
$$

$$
y_{i,t}
=
\mathbf{1}\left(r_{i,t}^{(5)}>0\right)
$$

- Signal: close of session t
- Entry: open of session t+1
- Exit: close of session t+5
- Target: positive gross forward return

분류 라벨은 거래비용 차감 전 수익률을 기준으로 하며,
거래비용은 별도의 포트폴리오 시뮬레이션에서 반영합니다.

### 4.5. Chronological Validation

전체 거래일을 시간 순서에 따라 학습, 검증, 테스트
구간으로 분할합니다.

| Dataset | Observations |
|---|---:|
| Raw panel | 5,000 |
| Feature-ready observations | 4,705 |
| Eligible labeled observations | 4,680 |
| Training | 2,680 |
| Validation | 975 |
| Test | 975 |
| Purged boundary observations | 50 |

학습 및 검증 구간의 미래 수익률 산출 종료일이
다음 평가 구간의 시작일 이전에 위치하도록
경계 표본을 제거합니다.

이 과정은 서로 다른 평가 구간 사이의 미래 라벨
중첩을 방지하기 위한 것입니다. 동일 구간 내부의
중첩된 보유 기간으로 인한 관측치 의존성은 남아 있습니다.

### 4.6. Predictive Models

| Model | Configuration |
|---|---|
| Always-up | Constant probability of 1 |
| Prevalence | Positive class proportion in training data |
| Logistic Regression | StandardScaler and regularized logistic regression |
| Random Forest | 200 trees, maximum depth 5 |
| XGBoost | 100 trees, maximum depth 3 |
| Ensemble | Mean of three model probabilities |

모든 학습 가능한 모델은 학습 구간의 데이터만을
사용하여 적합합니다.

앙상블은 로지스틱 회귀, 랜덤 포레스트 및 XGBoost의
예측 확률을 동일한 비중으로 평균하여 구성합니다.

---

## 05. Experimental Results

### 5.1. Predictive Model Evaluation

![Predictive Model Evaluation](assets/model_comparison.png)

#### Test Results

| Model | Accuracy | ROC-AUC | Brier Score |
|---|---:|---:|---:|
| Always-up | 46.77% | 0.5000 | 0.5323 |
| Prevalence | 46.77% | 0.5000 | 0.2503 |
| Logistic Regression | 44.21% | 0.4283 | 0.2908 |
| Random Forest | 49.95% | 0.5204 | 0.2551 |
| XGBoost | 48.92% | 0.5238 | 0.2594 |
| Ensemble | 47.79% | 0.4862 | 0.2639 |

### 5.2. Interpretation

랜덤 포레스트와 XGBoost는 테스트 구간에서
Always-up 기준 모델보다 높은 분류 정확도와
ROC-AUC를 기록했습니다.

그러나 그 차이는 제한적이며, 검증 구간에서도
일관된 우위가 나타나지 않았습니다.

또한 학습 구간의 상승 비율만을 사용하는
Prevalence 모델이 모든 학습 모델보다 낮은
Brier Score를 기록했습니다.

따라서 본 실험만으로 학습 모델의 안정적인
예측 우위나 확률 예측의 개선을 주장할 수 없습니다.

합성 데이터의 특성상 이 결과는 실제 시장의
예측 가능성에 대한 근거로 해석하지 않습니다.

---

## 06. Portfolio Simulation

### 6.1. Simulation Design

| Parameter | Setting |
|---|---|
| Initial capital | KRW 100,000,000 |
| Portfolio universe | 5 synthetic equities |
| Capital allocation | 5 staggered sleeves per equity |
| Position direction | Long only |
| Entry threshold | Predicted probability >= 0.5 |
| Holding period | 5 trading sessions |
| Transaction costs | 0 / 10 / 30 / 50 bp round-trip |
| Test simulation period | 200 simulated trading sessions |

초기 자본을 종목별, 진입 시점별 독립적인 자본
슬롯으로 배분하여 보유 기간이 중첩되는 전략을
시뮬레이션합니다.

진입 시점에는 이용 가능한 현금과 거래비용을 고려하여
정수 단위의 매수 수량을 계산합니다.

포트폴리오의 일별 순자산가치는 현금과 보유 주식의
종가 평가액을 합산하여 산출합니다.

### 6.2. Portfolio Equity Curves

![Portfolio Equity Curves](assets/equity_curves.png)

왕복 거래비용 30bp 조건에서 모든 전략은 초기 자본
대비 손실을 기록했습니다.

모델 기반 전략의 손실이 일부 더 작았지만, 이는
예측 능력뿐 아니라 시장에 투자된 자본의 비중이
낮았다는 사실을 함께 고려해야 합니다.

### 6.3. Transaction Cost Sensitivity

![Transaction Cost Sensitivity](assets/cost_sensitivity.png)

| Strategy | 0 bp | 10 bp | 30 bp | 50 bp |
|---|---:|---:|---:|---:|
| Always-up | -6.11% | -9.68% | -16.42% | -22.63% |
| Logistic | -7.26% | -9.43% | -13.55% | -17.49% |
| Random Forest | -0.14% | -2.00% | -5.72% | -9.26% |
| XGBoost | -0.51% | -2.42% | -6.24% | -9.88% |
| Ensemble | -2.15% | -4.18% | -8.12% | -11.93% |

거래비용이 증가함에 따라 모든 전략의 누적 순수익률이
감소했습니다.

이는 예측 성능만으로 거래 전략을 평가하는 것보다
거래 빈도와 비용 구조를 함께 고려해야 한다는 점을
보여주는 시뮬레이션 결과입니다.

### 6.4. Portfolio Risk Evaluation

![Portfolio Risk Comparison](assets/risk_comparison.png)

#### Risk Metrics at 30 bp

| Strategy | Net Return | MDD | Annualized Volatility | Sharpe |
|---|---:|---:|---:|---:|
| Always-up | -16.42% | -23.08% | 17.05% | -1.240 |
| Logistic | -13.55% | -21.02% | 12.33% | -1.425 |
| Random Forest | -5.72% | -13.12% | 10.46% | -0.657 |
| XGBoost | -6.24% | -12.86% | 10.27% | -0.740 |
| Ensemble | -8.12% | -17.18% | 11.46% | -0.873 |

최대 낙폭은 초기 자본을 포함한 포트폴리오 가치의
고점 대비 최대 하락률로 계산합니다.

변동성은 일별 수익률을 기준으로 연간 252거래일을
가정하여 연율화합니다. Sharpe Ratio는 무위험수익률을
0으로 가정한 단순화된 지표입니다.

### 6.5. Capital Exposure

![Capital Exposure](assets/capital_exposure.png)

| Strategy | Mean Stock Exposure |
|---|---:|
| Always-up | 77.53% |
| Logistic | 46.55% |
| Random Forest | 38.36% |
| XGBoost | 39.92% |
| Ensemble | 42.04% |

모델 기반 전략은 Always-up 전략보다 낮은 평균
주식 노출을 기록했습니다.

따라서 낮은 변동성이나 최대 낙폭을 모델의 우수한
종목 선택 능력으로 직접 해석할 수 없습니다.

전략의 예측 능력을 보다 엄밀하게 비교하려면 동일한
자본 노출 조건에서의 비교와 추가적인 검증이 필요합니다.

---

## 07. Testing & Reproducibility

### 7.1. Automated Tests

총 128개의 자동화 테스트를 로컬 환경에서 통과했습니다.

주요 검증 대상은 다음과 같습니다.

- 재무제표 수치 처리 및 회계 항등식
- 분기 및 누적 재무지표 계산
- 공시일 및 거시경제 빈티지 정렬
- 합성 가격 데이터의 유효성
- 기술적 지표 및 데이터 패널 검증
- 미래 수익률 라벨과 시간적 분할
- 모델 확률 및 평가 지표
- 거래 시점, 거래비용 및 자본 배분
- 최대 낙폭과 위험 지표 계산
- 전체 연구 파이프라인 통합 실행

테스트 통과는 정의된 소프트웨어 동작을 검증한
결과이며, 실제 투자 성과를 보증하지 않습니다.

### 7.2. Reproducibility

재현 가능한 연구를 위해 다음의 원칙을 적용합니다.

- Fixed random seeds
- Explicit dependency versions
- Deterministic random forest prediction accumulation
- Chronological dataset construction
- Automated output hash comparison

개발 과정에서 랜덤 포레스트의 병렬 예측 연산으로
인해 약 2.22e-16 수준의 부동소수점 차이가 발생하는
현상을 확인했습니다.

해당 차이는 분류 결과를 변경하지 않았지만,
예측 결과 파일의 해시값에는 영향을 주었습니다.

이를 해결하기 위해 랜덤 포레스트의 연산 설정을
조정하고 반복 실행을 통한 출력 일관성을 검증했습니다.

재현성 검증의 범위는 동일한 실행 환경이며,
서로 다른 운영체제나 하드웨어에서의 비트 단위
동일성까지 보장하지 않습니다.

---

## 08. Quick Start

### Requirements

- Python 3.12
- NumPy 2.5.5
- Pandas 3.1.2
- Scikit-learn 1.10.0
- XGBoost 3.4.1
- Matplotlib 3.11.2

### 8.1. Environment Setup

저장소의 루트 디렉터리에서 실행합니다.

```bash
conda env create -f environment.yml
conda activate jarvis-research
python -m pip check
```

### 8.2. Run the Research Pipeline

```bash
python -B examples/run_pipeline.py
```

실행 순서:

1. Synthetic data and feature generation
2. Dataset construction and model evaluation
3. Portfolio simulation and risk evaluation

실험 결과는 `results/synthetic_demo/`에 생성됩니다.

### 8.3. Generate Visualizations

```bash
python -B examples/plot_results.py
python -B examples/plot_architecture.py
```

시각 자료는 `assets/`에 생성됩니다.

### 8.4. Run Automated Tests

```bash
python -B -m unittest discover -s tests -v
```

### 8.5. Verify Reproducibility

```bash
python -B examples/check_reproducibility.py
```

별도의 금융 데이터 다운로드나 API 인증키는
필요하지 않습니다.

---

## 09. Repository Structure

```text
JARVIS-Research/
├── src/
│   ├── synthetic_market.py
│   ├── synthetic_financial.py
│   ├── synthetic_macro.py
│   ├── synthetic_panel.py
│   ├── financial_timing.py
│   ├── financial_v2.py
│   ├── fred_timing.py
│   ├── panel_quality.py
│   ├── research_dataset.py
│   ├── research_models.py
│   └── backtest_input.py
├── tools/
│   ├── phase3_8/
│   │   └── backtest.py
│   └── phase3_9/
│       └── risk.py
├── examples/
│   ├── run_features.py
│   ├── run_models.py
│   ├── run_backtest.py
│   ├── run_pipeline.py
│   ├── check_reproducibility.py
│   ├── plot_results.py
│   └── plot_architecture.py
├── tests/
├── docs/
├── results/
├── assets/
├── requirements.txt
├── environment.yml
└── README.md
```

### Module Responsibilities

| Module | Responsibility |
|---|---|
| synthetic_* | 합성 데이터 생성 및 통합 |
| financial_timing | 재무 공시 시점 정렬 |
| financial_v2 | 재무 수치 처리 및 비율 계산 |
| fred_timing | 거시경제 빈티지 시점 정렬 |
| panel_quality | 데이터 검증 및 기술적 지표 계산 |
| research_dataset | 미래 라벨 및 시간 순서 기반 분할 |
| research_models | 모델 학습, 확률 예측 및 성능 평가 |
| backtest_input | 거래 시뮬레이션 입력 검증 |
| backtest | 백테스트 실행 인터페이스 |
| risk | 포트폴리오 시뮬레이션 및 위험 지표 |

---

## 10. Limitations & Future Work

### Current Limitations

1. **Synthetic data**

   합성 데이터는 실제 금융시장의 복잡한 구조,
   비정상성 및 시장 미시구조를 충분히 반영하지 않습니다.

2. **Restricted research universe**

   고정된 5개 합성 종목과 평일 기반 달력을 사용합니다.
   실제 거래소 휴장일, 종목 편입 및 상장폐지 등은
   반영하지 않습니다.

3. **Limited validation design**

   고정된 시간 순서 기반 분할을 사용하며, 공개용
   실험에는 반복적인 walk-forward 검증이 포함되지
   않습니다.

4. **Overlapping holding periods**

   인접한 예측 표본의 미래 수익률 산출 기간이
   중첩되므로 관측치가 통계적으로 독립적이지 않습니다.

5. **Simplified execution assumptions**

   고정된 비례 거래비용을 사용하며, 실제 주문 체결,
   유동성 제약, 시장 충격, 세금, 배당 및 결제 제약을
   충분히 모델링하지 않습니다.

6. **Unequal capital exposure**

   전략별 자본 노출 차이가 존재하므로 수익률과
   위험 지표만으로 예측 능력의 우위를 확정할 수 없습니다.

7. **No demonstrated investment edge**

   현재 실험은 실제 시장에서의 지속적인 예측 우위나
   거래비용 차감 후 수익성을 입증하지 않습니다.

### Future Research Directions

- 이용 권한이 확보된 금융 데이터 기반의 실증 연구
- 시점별 투자 가능 종목 집합 구성
- 확장형 walk-forward validation
- 동일 자본 노출 조건의 전략 비교
- 수익률 및 하방 위험의 직접 예측
- 확률 예측의 calibration 평가
- 시계열 의존성을 고려한 통계적 불확실성 추정
- 현실적인 체결 및 거래비용 모델링
- 독립적인 미래 평가 구간을 활용한 검증

---

## Technical Documentation

| Document | Description |
|---|---|
| [Research Methodology](docs/methodology.md) | 연구 설계, 수학적 정의 및 알고리즘 |
| [Data Dictionary](docs/data_dictionary.md) | 데이터 스키마 및 변수 명세 |
| [Reproducibility](docs/reproducibility.md) | 실행 환경 및 재현성 검증 |
| [Research Limitations](docs/limitations.md) | 연구의 통계적·기술적 한계 |
| [Research Outputs](results/README.md) | 실험 산출물 및 평가 기준 |

---

## Author

**Seohyeon You**

Department of Data Science, Korea University

Research interests: Quantitative Research, Machine Learning,
Financial Data Science and Reproducible Research Systems.

---

*JARVIS Research is a research and educational prototype.
All experimental results in this public repository are based
on independently generated synthetic data.*
