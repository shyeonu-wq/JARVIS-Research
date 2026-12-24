# Reproducibility

> JARVIS Research — Experimental Reproducibility and Verification

## 1. Objective

JARVIS Research는 동일한 연구 설정과 실행 환경에서
일관된 실험 결과를 생성할 수 있도록 설계되었다.

재현성 검증은 다음 네 가지 영역으로 구분한다.

| Category | Verification |
|---|---|
| Environment | Python 및 주요 라이브러리 버전 관리 |
| Data | 고정된 난수 시드와 합성 데이터 생성 |
| Computation | 모델 학습 및 예측 연산의 일관성 |
| Outputs | 반복 실행 결과의 SHA-256 해시 비교 |

현재 검증 범위는 동일한 로컬 실행 환경이다.

서로 다른 운영체제, CPU 및 라이브러리 빌드 사이의
비트 단위 동일성은 보장하지 않는다.

## 2. Reference Environment

### 2.1 Development Environment

| Component | Version |
|---|---|
| Operating System | macOS |
| Architecture | Apple Silicon |
| Python | 3.12.16 |
| NumPy | 2.5.5 |
| Pandas | 3.1.2 |
| Scikit-learn | 1.10.0 |
| XGBoost | 3.4.1 |
| Matplotlib | 3.11.2 |

위 환경은 기본 합성 데이터 실험 및 로컬 테스트를
수행한 개발 환경이다.

### 2.2 Dependency Management

직접 사용하는 주요 라이브러리의 버전은
[requirements.txt](../requirements.txt)에 명시한다.

Conda 환경 구성은
[environment.yml](../environment.yml)에 정의한다.

현재 환경 명세는 직접 의존성의 버전을 고정하지만,
모든 전이 의존성과 시스템 라이브러리의 빌드까지
고정하는 완전한 lockfile은 아니다.

따라서 환경 명세만으로 모든 플랫폼에서 동일한
수치 결과를 보장할 수는 없다.

## 3. Environment Setup

저장소의 루트 디렉터리에서 다음 명령어를 실행한다.

```bash
conda env create -f environment.yml
conda activate jarvis-research
python -m pip check
```

Python 버전을 확인한다.

```bash
python --version
```

주요 라이브러리의 버전을 확인한다.

```bash
python -c "import numpy, pandas, sklearn, xgboost, matplotlib; print(numpy.__version__, pandas.__version__, sklearn.__version__, xgboost.__version__, matplotlib.__version__)"
```

별도의 금융 데이터베이스, 외부 API 인증정보 및
실시간 시장 데이터 연결은 필요하지 않다.

독립 환경에서의 설치 가능성은 로컬 개발 환경의
실행 성공 여부와 별도로 검증해야 한다.

## 4. Randomness Control

### 4.1 Seed Configuration

| Component | Seed |
|---|---:|
| Synthetic market data | 42 |
| Synthetic financial data | 43 |
| Synthetic macro data | 44 |
| Logistic regression | 42 |
| Random forest | 42 |
| XGBoost | 42 |

합성 데이터 생성에는 NumPy의 default_rng를 사용한다.

모델 학습에는 명시적인 random_state를 설정한다.

### 4.2 Scope of Seed Control

난수 시드의 고정은 동일한 설정에서 난수 생성 순서를
재현하기 위한 것이다.

관측 기간, 종목 수, 데이터 생성 순서 또는
라이브러리 구현이 변경되면 동일한 시드에서도
기존 결과와 다른 데이터가 생성될 수 있다.

또한 난수 시드를 고정하더라도 병렬 연산의 실행 순서에
따른 부동소수점 차이까지 자동으로 제거되는 것은 아니다.

## 5. Research Execution Protocol

### 5.1 Full Pipeline

```bash
python -B examples/run_pipeline.py
```

실행 순서는 다음과 같다.

| Stage | Script | Responsibility |
|---|---|---|
| 1 | run_features.py | 합성 데이터 및 특성 생성 |
| 2 | run_models.py | 라벨 생성, 데이터 분할, 모델 학습 및 평가 |
| 3 | run_backtest.py | 포트폴리오 시뮬레이션 및 위험 분석 |

각 단계는 독립적인 실행 스크립트로 구성된다.

전체 실행 스크립트는 subprocess를 이용하여
각 단계를 순서대로 실행한다.

중간 단계에서 오류가 발생하면 이후 단계로 진행하지 않는다.

정상적으로 완료되면 다음 메시지가 출력된다.

```text
FULL RESEARCH PIPELINE PASS
```

이 메시지는 정의된 연구 파이프라인이 정상적으로
실행되었음을 의미한다.

모델의 예측력이나 투자 수익성이 입증되었다는
의미는 아니다.

### 5.2 Generated Outputs

모든 실험 CSV는 다음 디렉터리에 생성된다.

```text
results/synthetic_demo/
```

생성된 CSV는 Git 추적 대상에서 제외한다.

연구 결과의 재현에는 저장된 외부 데이터가 아니라
합성 데이터 생성 코드와 실행 환경을 사용한다.

## 6. Reference Experiment

### 6.1 Data and Dataset

| Metric | Expected Value |
|---|---:|
| Synthetic equities | 5 |
| Simulated trading weekdays | 1,000 |
| Raw panel observations | 5,000 |
| Core-ready observations | 4,705 |
| Core readiness | 94.10% |
| Eligible labeled observations | 4,680 |
| Training observations | 2,680 |
| Validation observations | 975 |
| Test observations | 975 |
| Purged observations | 50 |
| Model features | 14 |

### 6.2 Portfolio Simulation

| Metric | Expected Value |
|---|---:|
| Initial capital | KRW 100,000,000 |
| Simulation days | 200 |
| Test signals | 975 |
| Portfolio strategies | 5 |
| Transaction cost scenarios | 4 |
| Total simulations | 20 |
| Equity curve observations | 4,000 |

위 수치는 기본 설정에 대한 구조적 검증 기준이다.

실험 설정을 변경하는 경우 해당 수치도 달라질 수 있다.

## 7. Automated Testing

### 7.1 Execution

```bash
python -B -m unittest discover -s tests -v
```

간략한 출력이 필요한 경우 다음 명령어를 사용한다.

```bash
python -B -m unittest discover -s tests -q
```

### 7.2 Test Coverage Areas

| Test File | Main Verification Area |
|---|---|
| test_financial.py | 재무 수치 처리 및 재무비율 |
| test_temporal.py | 재무 공시 및 거시경제 시점 정렬 |
| test_features.py | 기술적 지표 및 데이터 품질 |
| test_synthetic_market.py | 합성 시장 데이터 |
| test_synthetic_financial.py | 분기 및 누적 재무정보 |
| test_research_dataset.py | 미래 라벨 및 시계열 분할 |
| test_dataset_validation.py | 데이터셋 입력 유효성 |
| test_research_models.py | 모델 확률 및 평가 지표 |
| test_backtest_input.py | 백테스트 입력 검증 |
| test_backtest.py | 거래 및 자본 관리 규칙 |
| test_risk_regression.py | 위험 지표 회귀 테스트 |
| test_integration.py | 전체 파이프라인 통합 검증 |
| test_syntax.py | Python 소스 문법 검사 |

### 7.3 Local Verification Result

```text
Ran 128 tests

OK
```

총 128개의 테스트가 개발 환경에서 통과하였다.

테스트 개수는 검증 범위를 설명하기 위한 수치이며,
코드 라인 커버리지 100% 또는 모든 오류 가능성의
제거를 의미하지 않는다.

## 8. Engineering Case Study

### Floating-Point Reproducibility in Random Forest

### 8.1 Problem Identification

초기 반복 실행 검증에서 모델 평가 지표와
백테스트 결과는 동일하게 나타났으나,
두 예측 결과 CSV의 SHA-256 해시가 일치하지 않았다.

영향을 받은 파일:

- validation_predictions.csv
- test_predictions.csv

이는 표시된 평가 지표의 일치만으로는
출력 파일의 완전한 동일성을 확인할 수 없다는
사실을 보여준다.

### 8.2 Diagnostic Method

원인을 분리하기 위해 다음 항목을 비교하였다.

1. 종목 식별자 및 날짜 정보
2. 미래 수익률과 분류 라벨
3. 모델별 예측 확률
4. 예측 확률의 최대 절대 차이
5. 값이 변경된 관측치 수
6. 0.5 기준 분류 방향의 변경 여부

메타데이터와 라벨은 동일하였다.

Always-up, prevalence, logistic regression 및
XGBoost의 예측 확률에서는 차이가 관측되지 않았다.

Random Forest와 이를 포함하는 앙상블에서만
미세한 수치 차이가 관측되었다.

### 8.3 Diagnostic Results

| Split | Model | Maximum Absolute Difference | Changed Rows | Direction Changes |
|---|---|---:|---:|---:|
| Validation | Random Forest | 2.22e-16 | 145 | 0 |
| Validation | Ensemble | 1.11e-16 | 62 | 0 |
| Test | Random Forest | 2.22e-16 | 41 | 0 |
| Test | Ensemble | 1.11e-16 | 14 | 0 |

위 수치는 개발 과정의 특정 진단 실행에서 관측된
결과이며 최종 모델 성능 지표가 아니다.

차이의 크기는 일반적인 배정밀도 부동소수점 연산의
반올림 오차 수준이었다.

### 8.4 Root Cause Analysis

Random Forest의 예측 확률은 여러 결정 트리의
예측 결과를 집계하여 계산한다.

부동소수점 덧셈은 유한 정밀도에서
결합법칙이 항상 성립하지 않는다.

```text
(a + b) + c may differ from a + (b + c)
```

병렬 처리 과정에서 트리별 결과의 집계 순서가
달라지면 최종 예측 확률에 미세한 차이가
발생할 수 있다.

관측된 모델별 차이와 병렬 설정 변경 후의
검증 결과는 이러한 설명과 일치하였다.

### 8.5 Resolution

Random Forest의 병렬 실행 설정을 다음과 같이 변경하였다.

```python
n_jobs = 1
```

예측 확률을 임의로 반올림하거나
해시 검증 기준을 완화하는 방식은 사용하지 않았다.

대신 Random Forest의 연산 순서를 안정화하여
동일 환경에서의 출력 일관성을 개선하였다.

### 8.6 Engineering Trade-off

단일 스레드 연산은 병렬 처리에 비해
실행 시간이 증가할 수 있다.

현재 연구 규모에서는 연산 속도보다
반복 실험의 일관성을 우선하였다.

다만 이 변경이 모든 하드웨어와 라이브러리 환경에서
완전한 결정성을 보장하는 것은 아니다.

## 9. SHA-256 Reproducibility Verification

### 9.1 Execution

```bash
python -B examples/check_reproducibility.py
```

### 9.2 Verification Targets

다음 10개의 CSV 파일을 검증 대상으로 사용한다.

| File | Content |
|---|---|
| synthetic_panel.csv | 합성 통합 데이터 |
| panel_features.csv | 특성 및 품질 진단 |
| price_review.csv | 가격 검토 기록 |
| quality_by_year.csv | 연도별 데이터 품질 |
| validation_predictions.csv | 검증 구간 예측 |
| test_predictions.csv | 테스트 구간 예측 |
| model_metrics.csv | 분류 성능 |
| backtest_metrics.csv | 거래 시뮬레이션 성과 |
| equity_curves.csv | 일별 포트폴리오 가치 |
| risk_metrics.csv | 위험 및 자본 노출 지표 |

### 9.3 Verification Procedure

1. 전체 연구 파이프라인을 실행한다.
2. 10개 기준 산출물의 SHA-256 해시를 계산한다.
3. 동일한 파이프라인을 추가로 3회 실행한다.
4. 각 실행 결과의 해시를 기준 해시와 비교한다.
5. 하나라도 일치하지 않으면 실패 처리한다.

총 파일 비교 횟수:

```text
10 output files x 3 repeated runs = 30 comparisons
```

### 9.4 Interpretation

SHA-256 해시 비교는 CSV의 바이트 단위 일치 여부를
검증하기 위한 것이다.

수치 차이가 경제적으로 의미 있는지 여부와는
별개의 검증 기준이다.

반대로 해시가 일치하더라도 데이터 생성 모형,
연구 가정 또는 투자 전략 자체의 타당성이
자동으로 입증되는 것은 아니다.

PNG 그래프는 해당 CSV 해시 검증 범위에 포함되지 않는다.

## 10. Visualization Reproduction

실험 CSV 생성 이후 다음 명령어를 실행한다.

```bash
python -B examples/plot_results.py
python -B examples/plot_architecture.py
```

생성되는 시각 자료:

- architecture.svg
- model_comparison.png
- cost_sensitivity.png
- equity_curves.png
- risk_comparison.png
- capital_exposure.png

모든 시각 자료는 assets 디렉터리에 저장된다.

운영체제별 폰트와 렌더링 라이브러리의 차이로 인해
이미지 파일의 바이트 단위 결과는 달라질 수 있다.

## 11. Verification Checklist

| Verification Item | Status |
|---|---|
| Local dependency consistency | Passed |
| Local automated tests | 128 passed |
| Full research pipeline | Passed |
| Repeated CSV hash comparison | 30 comparisons passed |
| Visualization format and resolution | Passed |
| Fresh independent environment | Passed (macOS arm64) |
| Cross-platform CI | Passed (GitHub Actions, Ubuntu) |

검증 상태는 실제 실행 결과에 따라 갱신한다.

독립 실행 환경 및 CI 검증은 기존 개발 환경의
성공 여부와 별도로 수행한다.

## 11.1 Fresh Environment Verification

새로운 Conda 환경과 기존 실험 산출물이 없는
별도의 프로젝트 복사본을 사용하여 검증하였다.

| Component | Verified Configuration |
|---|---|
| Environment | jarvis-research |
| Python | 3.12.16 |
| Architecture | arm64 |
| OpenMP runtime | llvm-openmp |
| Dependency consistency | Passed |
| Automated tests | 128 / 128 |
| Full research pipeline | Passed |
| Cross-environment CSV hashes | 10 / 10 exact matches |
| Numerical tolerance fallback | 0 files |
| Repeated SHA-256 comparisons | 30 / 30 |
| Visualization regeneration | 6 / 6 |

기존 개발 환경과 신규 환경에서 생성된 10개 CSV의
SHA-256 해시가 모두 일치하였다.

신규 환경에서도 반복 실행 검증과 시각 자료
재생성 검증을 통과하였다.

본 검증은 동일한 물리적 컴퓨터에서 수행하였다.
다른 운영체제 및 독립적인 제3자에 의한 재현성은
별도의 검증 대상으로 남겨둔다.

## 11.2 GitHub Actions Verification

GitHub Actions의 Ubuntu 실행 환경에서 다음 검증을 완료하였다.

- Python 3.12 및 명시된 라이브러리 설치
- 의존성 일관성 및 패키지 import 검사
- 128개 자동화 테스트
- 전체 연구 파이프라인 반복 실행
- 30건의 SHA-256 해시 비교
- 시각 자료 6개 재생성
- CSV 구조 및 이미지 무결성 검사

macOS와 Linux 환경에서 각각 연구 파이프라인의
실행 가능성과 환경 내 재현성을 확인하였다.

운영체제 간 산출물의 바이트 단위 동일성 및
독립적인 제3자에 의한 재현성은 검증 범위에 포함하지 않는다.

## 12. Reproducibility Limitations

현재 재현성 검증에는 다음과 같은 제약이 존재한다.

- 동일한 로컬 실행 환경을 기준으로 검증하였다.
- 모든 전이 의존성과 시스템 라이브러리를 고정하지 않는다.
- 운영체제 및 CPU 간 비트 단위 동일성을 보장하지 않는다.
- 고정된 합성 데이터 설정에 대한 반복 검증이다.
- 이미지 렌더링 결과는 CSV 해시 검증에 포함하지 않는다.
- 독립적인 제3자의 연구 재현은 아직 확인되지 않았다.
- 실제 금융 데이터의 품질 및 시장 성과는 검증 범위에 포함하지 않는다.

재현성은 신뢰할 수 있는 연구를 위한 필요조건이지만,
모델의 통계적 유효성이나 경제적 수익성을 보장하는
충분조건은 아니다.

## Related Documentation

- [Research Methodology](methodology.md)
- [Data Dictionary](data_dictionary.md)
- [Research Limitations](limitations.md)
- [Results Documentation](../results/README.md)

