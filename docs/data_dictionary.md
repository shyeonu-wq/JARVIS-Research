# Data Dictionary

> JARVIS Research — Data Schema and Feature Specification

## 1. Data Scope

본 공개 저장소의 모든 실험 데이터는 자체 생성한 합성 데이터이다.

외부 금융 데이터 다운로드, API 인증 및 실제 시장 데이터베이스
연결 없이 전체 연구 파이프라인을 실행할 수 있다.

| Property | Default Configuration |
|---|---|
| Universe | SYN01, SYN02, SYN03, SYN04, SYN05 |
| Calendar | Simulated business weekdays |
| Start date | 2020-01-01 |
| Observations per symbol | 1,000 |
| Total market observations | 5,000 |
| Market seed | 42 |
| Financial seed | 43 |
| Macro seed | 44 |
| Model seed | 42 |

날짜는 합성 관측치의 시간적 순서를 정의하기 위한 것이며,
해당 날짜의 실제 금융시장 상황을 나타내지 않는다.

## 2. Data Lineage

```text
Synthetic Market Data
Synthetic Financial Statements
Synthetic Macro Vintages
          |
          v
Point-in-Time Alignment
          |
          v
synthetic_panel.csv
          |
          v
Feature Engineering
          |
          v
panel_features.csv
          |
          v
Forward Labels and Temporal Splits
          |
          v
Model Predictions and Evaluation
          |
          v
Portfolio Simulation
          |
          v
Portfolio and Risk Metrics
```

## 3. Synthetic Market Data

Source: `src/synthetic_market.py`

Primary key: `(symbol, trade_date)`

| Field | Type | Unit | Description |
|---|---|---|---|
| symbol | String | - | 합성 종목 식별자 |
| trade_date | Date | YYYY-MM-DD | 합성 거래일 |
| open | Float | KRW | 시가 |
| high | Float | KRW | 고가 |
| low | Float | KRW | 저가 |
| close | Float | KRW | 종가 |
| volume | Integer | Shares | 일별 거래량 |

### Validation Rules

- 종목과 거래일의 조합은 중복되지 않아야 한다.
- 모든 가격은 양수여야 한다.
- 고가는 시가와 종가 이상이어야 한다.
- 저가는 시가와 종가 이하이어야 한다.
- 기본 합성 데이터의 거래량은 양수이다.
- 모든 종목은 동일한 관측일 집합을 사용한다.

KRW는 시뮬레이션의 명목 화폐 단위이며,
실제 종목의 가격을 의미하지 않는다.

## 4. Synthetic Financial Statements

Source: `src/synthetic_financial.py`

Primary key: `receipt`

| Field | Type | Unit | Description |
|---|---|---|---|
| symbol | String | - | 합성 종목 식별자 |
| period | String | YYYYMM | 회계기간 종료 연월 |
| receipt | String | - | 가상 공시 식별자 |
| filed_on | String | YYYYMMDD | 가상 공시일 |
| prior_receipt | String | - | 전년 비교 공시 식별자 |
| assets | Integer | KRW | 총자산 |
| liabilities | Integer | KRW | 총부채 |
| equity | Integer | KRW | 자본 |
| revenue | Integer | KRW | 분기 매출액 |
| operating_profit | Integer | KRW | 분기 영업이익 |
| net_profit | Integer | KRW | 분기 당기순이익 |
| debt_to_equity_pct | Float | Percent | 부채비율 |
| operating_margin_pct | Float | Percent | 분기 영업이익률 |
| revenue_ytd | Integer | KRW | 연초 이후 누적 매출액 |
| operating_profit_ytd | Integer | KRW | 연초 이후 누적 영업이익 |
| operating_margin_ytd_pct | Float | Percent | 누적 영업이익률 |

### Accounting Constraints

```text
assets = liabilities + equity

debt_to_equity_pct =
    100 * liabilities / equity

operating_margin_pct =
    100 * operating_profit / revenue

operating_margin_ytd_pct =
    100 * operating_profit_ytd / revenue_ytd
```

누적 손익은 종목 및 회계연도별로 계산하며,
새로운 회계연도가 시작되면 누적 기준을 초기화한다.

기본 합성 실험에서는 prior_receipt를 빈 문자열로 유지한다.

재무비율은 백분율 단위이다.
예를 들어 부채비율 50.0은 50%를 의미한다.

## 5. Synthetic Macroeconomic Vintages

Source: `src/synthetic_macro.py`

각 시계열은 다음 네 가지 필드로 구성된
빈티지 레코드의 집합으로 생성된다.

| Field | Type | Description |
|---|---|---|
| observation_date | ISO date string | 경제 변수의 가상 관측일 |
| vintage_start | ISO date string | 해당 값의 이용 가능 시작일 |
| vintage_end | ISO date string | 해당 값의 이용 가능 종료일 |
| value | Decimal-compatible string | 합성 관측값 |

최초 공개와 수정 공개를 별도의 레코드로 저장한다.

빈티지 유효기간은 양쪽 경계를 포함한다.

### Series Definitions

| Identifier | Synthetic Meaning | Nominal Unit | Model Input |
|---|---|---|---|
| DCOILWTICO | 원유 가격 변수 | USD/barrel | Yes |
| DEXKOUS | 환율 변수 | KRW/USD | Yes |
| DFEDTARU | 정책금리 상단 변수 | Percent | No |
| DGS10 | 장기금리 변수 | Percent | No |
| DGS2 | 단기금리 변수 | Percent | No |
| NASDAQCOM | 주가지수 변수 | Index points | Yes |
| VIXCLS | 변동성 지수 변수 | Index points | Yes |

식별자와 명목 단위는 금융 데이터 인터페이스의
의미를 설명하기 위해 유지한다.

모든 값은 자체 생성한 합성 수치이며,
실제 기관의 발표값이나 과거 시장 관측값이 아니다.

## 6. Point-in-Time Alignment

### 6.1 Financial Alignment

Source: `src/financial_timing.py`

| Field | Description |
|---|---|
| symbol | 종목 식별자 |
| trade_date | 정보 이용 기준 거래일 |
| period | 선택된 재무제표의 회계기간 |
| receipt | 선택된 공시 식별자 |
| filed_on | 선택된 공시의 공개일 |

선택된 공시는 다음 조건을 충족해야 한다.

```text
filed_on < trade_date
```

이용 가능한 공시가 없으면 period, receipt 및
filed_on은 빈 문자열로 유지된다.

### 6.2 Macro Alignment

Source: `src/fred_timing.py`

정렬 결과는 다음 순서의 7개 원소로 구성된다.

| Position | Field | Description |
|---:|---|---|
| 0 | trade_date | 기준 거래일 |
| 1 | cutoff | 거래일 기준 2일 전의 달력일 |
| 2 | observation_date | 선택된 관측일 |
| 3 | vintage_start | 선택된 빈티지 시작일 |
| 4 | vintage_end | 선택된 빈티지 종료일 |
| 5 | value | 선택된 관측값 |
| 6 | age | 거래일과 관측일의 달력일 차이 |

이용 가능한 관측치가 없으면 위치 2~6에 None을 반환한다.

통합 패널에는 선택된 관측값이 저장된다.
빈티지의 상세 메타데이터는 정렬 함수의 반환값에 존재하며,
현재 기본 패널 CSV에는 별도 열로 저장하지 않는다.

## 7. Integrated Research Panel

File: `results/synthetic_demo/synthetic_panel.csv`

Default shape: 5,000 rows x 21 columns

Primary key: `(symbol, trade_date)`

### Market Columns — 7

```text
symbol
trade_date
open
high
low
close
volume
```

### Financial Columns — 7

| Field | Type | Description |
|---|---|---|
| fin_period | String | 연결된 재무제표의 회계기간 |
| fin_receipt | String | 연결된 공시 식별자 |
| fin_filed_on | String | 연결된 공시일 |
| fin_debt_to_equity_pct | Float | 부채비율 |
| fin_operating_margin_ytd_pct | Float | 누적 영업이익률 |
| fin_basic_eps | Float | 기본 주당순이익 |
| fin_annual_roe_pct | Float | 연간 자기자본이익률 |

fin_basic_eps와 fin_annual_roe_pct는 기존 데이터 구조와의
호환성을 위해 유지하는 선택적 필드이다.

현재 합성 데이터에서는 두 값을 생성하지 않으므로
결측값으로 유지하며, 예측 모델에도 사용하지 않는다.

### Macroeconomic Columns — 7

```text
DCOILWTICO
DEXKOUS
DFEDTARU
DGS10
DGS2
NASDAQCOM
VIXCLS
```

동일 거래일의 거시경제 변수는 모든 종목에 대해 동일하다.

## 8. Feature Panel

File: `results/synthetic_demo/panel_features.csv`

Default shape: 5,000 rows x 41 columns

통합 패널의 21개 열에 20개의 기술적 지표 및
품질 진단 필드를 추가한다.

### 8.1 Technical Features — 8

| Feature | Unit | Definition |
|---|---|---|
| ret1 | Ratio | 직전 종가 대비 현재 종가 수익률 |
| vol20 | Ratio | 최근 20개 일별 수익률의 표본 표준편차 |
| close_vs_ma5 | Ratio | 5일 이동평균 대비 종가의 상대적 차이 |
| close_vs_ma20 | Ratio | 20일 이동평균 대비 종가의 상대적 차이 |
| close_vs_ma60 | Ratio | 60일 이동평균 대비 종가의 상대적 차이 |
| rsi14 | Index | Wilder smoothing 기반 RSI |
| macd_rel | Ratio | MACD / Close |
| signal_rel | Ratio | MACD signal / Close |

Ratio 단위의 0.01은 1%에 해당한다.
vol20은 연율화하지 않은 일별 수익률 변동성이다.

### 8.2 Trading State — 3

| Field | Type | Description |
|---|---|---|
| active | Boolean | 거래량이 양수인 관측치 |
| resume | Boolean | 비활성 관측 이후 최초 활성 관측치 |
| segment | Integer | 비활성 관측에 따라 구분되는 계산 구간 |

거래 재개 시 기술적 지표 계산에 이전 구간의
가격 이력을 연결하지 않는다.

### 8.3 Quality Flags — 9

| Field | Type | Description |
|---|---|---|
| core_ready | Boolean | 8개 기술 지표와 2개 재무 지표 이용 가능 |
| fred_complete | Boolean | 7개 거시경제 변수 모두 이용 가능 |
| DCOILWTICO_missing | Boolean | 합성 원유 가격 결측 여부 |
| DEXKOUS_missing | Boolean | 합성 환율 결측 여부 |
| DFEDTARU_missing | Boolean | 합성 정책금리 결측 여부 |
| DGS10_missing | Boolean | 합성 장기금리 결측 여부 |
| DGS2_missing | Boolean | 합성 단기금리 결측 여부 |
| NASDAQCOM_missing | Boolean | 합성 주가지수 결측 여부 |
| VIXCLS_missing | Boolean | 합성 변동성 지수 결측 여부 |

core_ready는 active가 True인 조건도 포함한다.

fred_complete 및 관련 식별자는 기존 인터페이스의
명명 규칙이며 외부 데이터 사용을 의미하지 않는다.

## 9. Model Input Specification

Source: `src/research_dataset.py`

모델 입력 변수의 순서는 다음과 같다.

| Index | Feature | Category |
|---:|---|---|
| 1 | ret1 | Technical |
| 2 | vol20 | Technical |
| 3 | close_vs_ma5 | Technical |
| 4 | close_vs_ma20 | Technical |
| 5 | close_vs_ma60 | Technical |
| 6 | rsi14 | Technical |
| 7 | macd_rel | Technical |
| 8 | signal_rel | Technical |
| 9 | fin_debt_to_equity_pct | Financial |
| 10 | fin_operating_margin_ytd_pct | Financial |
| 11 | DEXKOUS | Macro |
| 12 | DCOILWTICO | Macro |
| 13 | NASDAQCOM | Macro |
| 14 | VIXCLS | Macro |

다음 항목은 모델 입력에 포함하지 않는다.

- 종목 식별자 및 거래일
- 미래 진입 및 청산 가격
- 미래 수익률과 분류 라벨
- 공시 식별자 및 품질 진단 플래그
- EPS 및 ROE
- 3개 금리 관련 변수

## 10. Forward Labels

| Field | Type | Unit | Description |
|---|---|---|---|
| entry_date | Date | YYYY-MM-DD | 신호 발생 다음 관측일 |
| exit_date | Date | YYYY-MM-DD | 신호 발생 후 다섯 번째 관측일 |
| entry_price | Float | KRW | 진입일 시가 |
| exit_price | Float | KRW | 청산일 종가 |
| forward_return | Float | Ratio | 거래비용 차감 전 미래 수익률 |
| target | Integer | 0 or 1 | 미래 수익률 상승 여부 |

```text
forward_return = exit_price / entry_price - 1

target = 1 if forward_return > 0 else 0
```

미래 진입 및 청산 정보는 라벨 생성과 평가를 위한
정보이며 예측 모델의 입력으로 사용하지 않는다.

## 11. Prediction Outputs

Files:

- `validation_predictions.csv`
- `test_predictions.csv`

Primary key: `(symbol, trade_date)`

Default shape per file: 975 rows x 12 columns

| Field | Type | Description |
|---|---|---|
| symbol | String | 종목 식별자 |
| trade_date | Date | 신호 발생일 |
| entry_date | Date | 진입 예정일 |
| exit_date | Date | 청산 예정일 |
| target | Integer | 실제 합성 라벨 |
| forward_return | Float | 실현된 합성 미래 수익률 |
| always | Float | 항상 1인 기준 확률 |
| prevalence | Float | 학습 데이터 상승 비율 |
| logit | Float | Logistic Regression 예측 확률 |
| rf | Float | Random Forest 예측 확률 |
| xgb | Float | XGBoost 예측 확률 |
| avg | Float | 세 학습 모델의 평균 확률 |

모든 확률은 0 이상 1 이하의 유한한 값이어야 한다.

예측 확률이 0.5 이상이면 상승으로 분류한다.

## 12. Model Evaluation Outputs

File: `model_metrics.csv`

Primary key: `(split, model)`

| Field | Type | Description |
|---|---|---|
| split | String | validation 또는 test |
| model | String | 평가 대상 모델 |
| observations | Integer | 평가 관측치 수 |
| accuracy | Float | 분류 정확도 |
| roc_auc | Float | ROC-AUC |
| brier | Float | Brier score |

Accuracy, ROC-AUC 및 Brier score는 0~1 범위의 값이다.

평가 데이터에 하나의 클래스만 존재하는 경우
ROC-AUC는 결측값으로 반환한다.

## 13. Portfolio Simulation Outputs

### 13.1 Backtest Metrics

File: `backtest_metrics.csv`

Primary key: `(model, cost_bp)`

| Field | Unit | Description |
|---|---|---|
| model | - | 전략 식별자 |
| cost_bp | Basis points | 왕복 거래비용 가정 |
| trades | Count | 실제 진입한 포지션 수 |
| final_nav | KRW | 최종 순자산가치 |
| net_return | Ratio | 거래비용 차감 후 누적 수익률 |
| max_drawdown | Ratio | 최대 낙폭 |
| total_cost | KRW | 누적 매수 및 매도 비용 |

trades는 매수와 매도를 각각 합산한 주문 수가 아니라,
성공적으로 진입한 포지션의 수이다.

### 13.2 Equity Curves

File: `equity_curves.csv`

Primary key: `(model, cost_bp, trade_date)`

| Field | Unit | Description |
|---|---|---|
| model | - | 전략 식별자 |
| cost_bp | Basis points | 왕복 거래비용 |
| trade_date | Date | 포트폴리오 평가일 |
| nav | KRW | 일별 순자산가치 |
| drawdown | Ratio | 누적 최고 NAV 대비 하락률 |
| positions | Count | 평가일 종료 시 보유 포지션 수 |
| stock_value | KRW | 평가일 종료 시 주식 평가액 |

### 13.3 Risk Metrics

File: `risk_metrics.csv`

Primary key: `(model, cost_bp)`

| Field | Unit | Description |
|---|---|---|
| model | - | 전략 식별자 |
| cost_bp | Basis points | 왕복 거래비용 |
| mean_exposure | Ratio | 평균 주식 노출도 |
| net_return | Ratio | 최종 순수익률 |
| annual_volatility | Ratio | 연율화 변동성 |
| sharpe | Dimensionless | Sharpe ratio |
| max_drawdown | Ratio | 최대 낙폭 |
| stress_return | Ratio | 지정된 스트레스 구간의 수익률 |

기본 실험의 stress_return은 각 전략의 최대 낙폭
발생 구간을 사용하므로 max_drawdown과 동일하다.

## 14. Data Quality Reports

### 14.1 Price Review

File: `price_review.csv`

| Field | Description |
|---|---|
| symbol | 종목 식별자 |
| trade_date | 검토 대상 관측일 |
| close | 종가 |
| volume | 거래량 |
| resume | 거래 재개 여부 |
| raw_change_check | 직전 관측 대비 종가 변화율 |

비활성 또는 거래 재개 관측치를 기록한다.

기본 합성 데이터에서는 모든 거래량이 양수이므로
검토 대상이 없는 헤더 전용 CSV가 생성될 수 있다.

### 14.2 Annual Quality Summary

File: `quality_by_year.csv`

Primary key: `(symbol, year)`

| Field | Description |
|---|---|
| symbol | 종목 식별자 |
| year | 관측 연도 |
| rows | 전체 관측치 수 |
| active | 활성 관측치 수 |
| no_filing | 이용 가능한 공시가 없는 관측치 수 |
| missing_eps | EPS 결측 관측치 수 |
| missing_roe | ROE 결측 관측치 수 |
| core_ready | 핵심 변수 이용 가능 관측치 수 |
| all7_and_core | 핵심 변수 및 전체 거시 변수 이용 가능 관측치 수 |
| *_missing | 개별 거시경제 변수의 결측 관측치 수 |

Boolean 상태를 종목 및 연도별로 합산하여
관측치 수를 산출한다.

## 15. Missing Value Policy

| Situation | Handling |
|---|---|
| 기술적 지표 초기 계산 구간 | 결측 유지 |
| 거래 비활성 및 재개 시점 | 기술적 지표 결측 유지 |
| 이용 가능한 재무제표 없음 | 결측 유지 |
| 이용 가능한 macro vintage 없음 | 결측 유지 |
| EPS 및 ROE 미생성 | 결측 유지 |
| 모델 입력 변수 결측 | 학습 및 평가 표본에서 제외 |
| 미래 청산일 미존재 | 라벨 생성 대상에서 제외 |
| 비정상 가격 또는 무한대 | 검증 실패 처리 |

미래 관측값을 사용한 역방향 채움이나
전체 표본 평균을 사용한 결측값 대체는 수행하지 않는다.

## 16. Unit Conventions

| Unit | Example | Interpretation |
|---|---|---|
| Ratio | 0.05 | 5% |
| Percent | 5.0 | 5% |
| Basis points | 30 | 0.30% |
| Probability | 0.60 | 60% |
| KRW | 100000000 | 1억 원 |

재무비율의 Percent 단위와 수익률의 Ratio 단위를
혼용하지 않도록 주의한다.

30bp 거래비용 시나리오에서는 매수 및 매도 각각에
15bp의 비례 비용률을 적용한다.

실제 총비용은 매수 및 매도 거래금액에 따라 달라진다.

## 17. Storage and Reproducibility

생성된 CSV는 다음 경로에 저장한다.

```text
results/synthetic_demo/
```

해당 디렉터리는 Git 추적 대상에서 제외한다.

CSV 자체를 배포하는 대신 합성 데이터 생성 코드,
연구 파이프라인 및 실행 환경 명세를 제공한다.

CSV는 텍스트 형식이므로 파일을 읽는 과정에서
날짜, 문자열 식별자, Boolean 및 수치 자료형을
명시적으로 확인해야 한다.

동일 환경에서 동일한 기본 설정을 사용한 실행의
산출물 일관성은 SHA-256 해시 비교로 검증한다.

관측 기간이나 종목 구성을 변경하면 난수 소비 순서가
달라질 수 있으므로 기존 합성 경로의 일부가 그대로
유지된다고 가정하지 않는다.

관련 문서:

- [Research Methodology](methodology.md)
- [Reproducibility](reproducibility.md)
- [Research Limitations](limitations.md)

