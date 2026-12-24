# Research Methodology

> JARVIS Research — Quantitative Research Framework  
> Synthetic Data · Point-in-Time Alignment · Reproducible Evaluation

## 1. 연구 목적

JARVIS Research는 금융 시계열 데이터의 생성, 시점 정렬,
특성 추출, 예측 모델 학습, 포트폴리오 시뮬레이션 및
위험 평가를 하나의 연구 파이프라인으로 통합한 프레임워크이다.

본 프로젝트의 목적은 특정 모델의 수익성을 입증하는 것이 아니라,
금융 데이터 분석 과정에서 발생할 수 있는 미래 정보 참조,
평가 구간 중첩, 거래비용 누락 및 재현성 문제를 통제하는
연구 환경을 구현하는 데 있다.

공개 버전의 모든 실험은 합성 데이터를 사용한다.

## 2. Research Architecture

![Research Architecture](../assets/architecture.svg)

연구 파이프라인은 다음 단계로 구성된다.

1. Synthetic data generation
2. Point-in-time alignment
3. Feature engineering
4. Chronological dataset construction
5. Predictive modeling
6. Portfolio simulation
7. Research evaluation

자동화 테스트와 재현성 검증은 전체 연구 과정에 적용된다.

## 3. Synthetic Data Generation

### 3.1 Market Data

`src/synthetic_market.py`

기본 실험에서는 5개 가상 종목과 1,000개의 평일 관측일을
생성하여 총 5,000개의 종목별 일별 관측치를 구성한다.

각 관측치는 시가, 고가, 저가, 종가 및 거래량을 포함한다.

시장 공통 요인과 종목별 확률적 변동을 결합하여
종목 간 상관관계가 존재하는 합성 가격 경로를 생성한다.

실제 거래소의 휴장일, 기업행위 및 시장 미시구조를
재현하는 데이터 생성 모형은 아니다.

### 3.2 Financial Data

`src/synthetic_financial.py`

분기별 자산, 부채, 자본, 매출액, 영업이익 및
당기순이익을 생성한다.

회계적 정합성을 유지하기 위해 다음 관계를 적용한다.

$$
Equity_q = Assets_q - Liabilities_q
$$

부채비율은 다음과 같이 계산한다.

$$
DebtRatio_q =
100 \times \frac{Liabilities_q}{Equity_q}
$$

누적 영업이익률은 동일 회계연도 내 분기별 매출액과
영업이익을 각각 누적한 후 계산한다.

$$
OperatingMargin_{YTD,q}
=
100 \times
\frac{\sum_{j=1}^{q} OperatingProfit_j}
{\sum_{j=1}^{q} Revenue_j}
$$

분기별 영업이익률의 단순 평균은 사용하지 않는다.

각 재무제표에는 분기 종료일로부터 30~60일 후의
가상 공시일을 부여한다.

### 3.3 Macroeconomic Data

`src/synthetic_macro.py`

7개의 가상 거시경제 시계열을 생성한다.

각 시계열은 다음과 같은 평균 회귀 구조를 따른다.

$$
x_t =
\max(0.01,\mu+0.95(x_{t-1}-\mu)+\epsilon_t)
$$

여기서 오차항은 평균이 0인 정규분포에서 추출한다.

각 관측치에는 최초 공개 버전과 수정 버전을 부여한다.

- 최초 공개: 관측일 + 1 calendar day
- 수정 공개: 관측일 + 7 calendar days
- 최초 버전 종료: 수정 공개일 전날

기존 거시경제 시계열 식별자는 인터페이스 호환성을 위해
유지하지만, 실제 외부 기관의 관측값을 사용하지 않는다.

## 4. Point-in-Time Alignment

### 4.1 Financial Information Availability

`src/financial_timing.py`

거래일 t에서 사용할 수 있는 재무제표의 조건은 다음과 같다.

$$
FilingDate < t
$$

공시 당일에는 해당 재무제표를 사용하지 않는다.

조건을 충족하는 공시 중 가장 최근 회계기간의
재무제표를 선택한다.

동일 회계기간에 복수의 공시가 존재하는 경우
공시일과 접수번호에 따른 정렬 순서를 적용한다.

접수번호 중복, 비정상적인 공시일 및
전년 비교 자료의 시점 불일치를 검사한다.

### 4.2 Macroeconomic Vintage Availability

`src/fred_timing.py`

거래일 t의 정보 이용 기준일은 다음과 같이 정의한다.

$$
Cutoff_t = t - 2\text{ calendar days}
$$

거시경제 관측치의 이용 가능 조건은 다음과 같다.

$$
ObservationDate \le Cutoff_t
$$

$$
VintageStart \le Cutoff_t \le VintageEnd
$$

조건을 충족하는 유효한 관측치 중
가장 최근 관측일의 값을 선택한다.

Priority queue를 이용하여 이용 가능한 관측치를 관리하고,
유효기간이 종료된 후보를 제거한다.

유효한 관측치가 존재하지 않으면 결측값을 유지한다.

이러한 규칙은 보수적인 일 단위 정보 이용 가정이며,
실제 발표 시각이나 국가별 시차를 검증한 결과는 아니다.

## 5. Feature Engineering

`src/panel_quality.py`

### 5.1 Technical Indicators

| Feature | Definition |
|---|---|
| ret1 | 일별 종가 수익률 |
| vol20 | 최근 20개 일별 수익률의 표본 표준편차 |
| close_vs_ma5 | 종가와 5일 이동평균의 상대적 차이 |
| close_vs_ma20 | 종가와 20일 이동평균의 상대적 차이 |
| close_vs_ma60 | 종가와 60일 이동평균의 상대적 차이 |
| rsi14 | Wilder smoothing 기반 14일 RSI |
| macd_rel | MACD를 현재 종가로 나눈 값 |
| signal_rel | MACD signal line을 현재 종가로 나눈 값 |

일별 수익률:

$$
r_t = \frac{C_t}{C_{t-1}}-1
$$

이동평균 대비 상대 가격:

$$
MAFeature_{k,t} =
\frac{C_t}{SMA_k(C)_t}-1
$$

MACD:

$$
MACD_t = EMA_{12}(C)_t-EMA_{26}(C)_t
$$

$$
MACDRel_t = \frac{MACD_t}{C_t}
$$

$$
SignalRel_t =
\frac{EMA_9(MACD)_t}{C_t}
$$

RSI는 최초 14개 가격 변화량의 평균을 초기값으로 사용하고,
이후 smoothing factor 1/14를 적용한다.

$$
RSI_t = 100 \times
\frac{AvgGain_t}{AvgGain_t+AvgLoss_t}
$$

거래량이 0인 관측치를 비활성 상태로 구분하며,
거래 재개 시 기술적 지표 계산 구간을 초기화한다.

### 5.2 Financial and Macroeconomic Features

재무 특성:

- fin_debt_to_equity_pct
- fin_operating_margin_ytd_pct

거시경제 특성:

- DEXKOUS
- DCOILWTICO
- NASDAQCOM
- VIXCLS

총 14개 특성을 예측 모델에 사용한다.

나머지 3개 금리 관련 거시경제 변수는 데이터 품질
진단에는 포함되지만 현재 예측 모델에는 사용하지 않는다.

### 5.3 Missing Values and Quality Control

기술적 지표의 초기 계산 구간 및 이용 가능한 재무 정보가
존재하지 않는 구간의 결측값을 임의로 보간하지 않는다.

8개 기술적 지표와 2개 재무 지표가 모두 존재하며
거래량이 양수인 관측치를 core_ready로 정의한다.

최종 모델 입력에는 4개 거시경제 특성까지
모두 존재하는 관측치만 포함한다.

주요 데이터 품질 검사는 다음과 같다.

- 종목 및 거래일 조합의 중복 여부
- 거래일별 5개 종목 존재 여부
- 동일 거래일의 거시경제 변수 일관성
- OHLC 가격 관계 및 거래량 유효성
- 재무제표 공시일의 시점 정합성
- 무한대 값 및 비정상적인 가격 변화

## 6. Target Construction and Temporal Splitting

`src/research_dataset.py`

### 6.1 Forward Return

거래일 t의 종가까지 관측된 정보를 이용하여
다음 거래일 시가부터 다섯 번째 거래일 종가까지의
수익률 방향을 예측한다.

$$
R_t^{(5)} =
\frac{Close_{t+5}}{Open_{t+1}}-1
$$

$$
y_t = \mathbf{1}(R_t^{(5)}>0)
$$

수익률이 양수이면 1, 0 이하이면 0으로 정의한다.

분류 라벨에는 거래비용을 반영하지 않으며,
거래비용은 별도의 포트폴리오 시뮬레이션에서 반영한다.

종목별 관측일이 공통 달력과 일치하는지 검사하고,
유효하지 않은 가격과 중복 관측치를 거부한다.

### 6.2 Purged Chronological Split

전체 관측일을 기준으로 60%, 80% 지점에
학습·검증·테스트 구간의 경계를 설정한다.

학습 데이터의 청산일은 검증 시작일보다 앞서야 하며,
검증 데이터의 청산일은 테스트 시작일보다 앞서야 한다.

$$
ExitDate_{train} < ValidationStart
$$

$$
ExitDate_{validation} < TestStart
$$

이를 통해 이전 구간의 미래 수익률 라벨이
다음 평가 구간에 걸치는 문제를 방지한다.

기본 합성 데이터 실험의 최종 표본은 다음과 같다.

| Split | Observations |
|---|---:|
| Train | 2,680 |
| Validation | 975 |
| Test | 975 |
| Total | 4,630 |

구간 내부의 5일 수익률 라벨은 서로 중첩될 수 있다.
따라서 관측치 전체를 독립 표본으로 간주하지 않는다.

## 7. Predictive Modeling

`src/research_models.py`

### 7.1 Model Specification

| Model | Configuration |
|---|---|
| Logistic Regression | StandardScaler, alpha=1.0, max_iter=2000 |
| Random Forest | 200 trees, max_depth=5, min_samples_leaf=40, max_features=sqrt |
| XGBoost | 100 trees, max_depth=3, learning_rate=0.04, min_child_weight=20, hist |
| Ensemble | 세 모델의 예측 확률 산술평균 |

모든 학습 모델의 random_state는 42로 설정한다.

Random Forest는 n_jobs=1을 사용하며,
XGBoost는 n_jobs=2를 사용한다.

Logistic Regression의 표준화는 학습 파이프라인에
포함하여 학습 데이터에 대해서만 적합한다.

현재 공개 실험에서는 하이퍼파라미터 탐색이나
검증 결과에 따른 재학습을 수행하지 않는다.

### 7.2 Baselines

Always-up baseline:

$$
p_t = 1
$$

Training prevalence baseline:

$$
p_t = \frac{1}{N_{train}}
\sum_{i=1}^{N_{train}}y_i
$$

두 기준 모델을 이용하여 분류 성능과 확률 예측 성능을
비교한다.

### 7.3 Ensemble and Decision Rule

$$
p_{ensemble,t} =
\frac{p_{logit,t}+p_{rf,t}+p_{xgb,t}}{3}
$$

$$
\hat{y}_t = \mathbf{1}(p_t \ge 0.5)
$$

모델의 출력은 상승 확률이며,
예측 수익률의 크기 또는 손실 위험을 직접 추정하지 않는다.

### 7.4 Classification Metrics

Accuracy:

$$
Accuracy =
\frac{1}{N}\sum_{i=1}^{N}
\mathbf{1}(\hat{y}_i=y_i)
$$

ROC-AUC는 상승 표본과 비상승 표본에 대한
예측 점수의 순위 구분 능력을 평가한다.

Brier score:

$$
BS =
\frac{1}{N}\sum_{i=1}^{N}(p_i-y_i)^2
$$

Accuracy와 ROC-AUC는 높을수록,
Brier score는 낮을수록 우수하다.

## 8. Portfolio Simulation

`src/backtest_input.py`  
`tools/phase3_9/risk.py`

### 8.1 Capital Allocation

초기 자본은 100,000,000 KRW로 설정한다.

종목별로 5개의 독립적인 자금 슬롯을 배정한다.

$$
InitialCashPerSlot =
\frac{100,000,000}{5N_{symbols}}
$$

기본 실험에서는 5개 종목과 25개 자금 슬롯을 사용하며,
각 슬롯의 초기 자본은 4,000,000 KRW이다.

슬롯 간 자금 이동이나 일별 동일 비중 재조정은 수행하지 않는다.

### 8.2 Entry and Exit

- Entry: 신호 발생 다음 거래일 시가
- Exit: 진입일을 포함한 다섯 번째 거래일 종가
- Position: Long only
- Entry threshold: 0.5
- Leverage: None

Always-up 전략은 모든 유효 신호에서 진입한다.

다른 전략은 예측 확률이 0.5 이상인 경우에만 진입한다.

Training prevalence는 분류 기준 모델로만 사용하며,
포트폴리오 비교 대상에는 포함하지 않는다.

### 8.3 Transaction Costs

왕복 거래비용 시나리오는 0, 10, 30, 50 bp이다.

편도 비용률은 다음과 같이 설정한다.

$$
f = \frac{Cost_{bp}}{20,000}
$$

매수 수량:

$$
Q =
\left\lfloor
\frac{Cash}{OpenPrice(1+f)}
\right\rfloor
$$

매수 지출:

$$
BuyCost = Q \times OpenPrice \times (1+f)
$$

매도 유입액:

$$
SellProceeds =
Q \times ClosePrice \times (1-f)
$$

정수 단위 수량과 비용 차감을 적용하며,
슬롯별 현금 초과 사용 및 중복 포지션 배정을 검사한다.

### 8.4 Portfolio Valuation

$$
NAV_t =
\sum_k Cash_{k,t}
+
\sum_k Quantity_{k,t} \times ClosePrice_{k,t}
$$

최종 순수익률:

$$
NetReturn =
\frac{NAV_T}{NAV_0}-1
$$

평가 종료 시 모든 포지션이 청산되어야 한다.

## 9. Risk and Exposure Evaluation

### 9.1 Annualized Volatility

초기 자본을 NAV 경로에 포함하여
첫 번째 평가일의 수익률도 계산한다.

$$
r_t = \frac{NAV_t}{NAV_{t-1}}-1
$$

$$
\sigma_{annual} = SD(r_t)\sqrt{252}
$$

표본 표준편차를 사용하며,
연간 거래일 수는 관례적으로 252일을 가정한다.

### 9.2 Sharpe Ratio

무위험 수익률을 0으로 가정한다.

$$
Sharpe =
\frac{252\overline{r}}{\sigma_{annual}}
$$

변동성이 0인 경우 구현상 0을 반환한다.

### 9.3 Maximum Drawdown

초기 자본을 포함한 누적 최고 NAV를 사용한다.

$$
Peak_t = \max_{0\le s\le t}NAV_s
$$

$$
MDD =
\min_t\left(\frac{NAV_t}{Peak_t}-1\right)
$$

코드에서는 MDD를 0 이하의 값으로 저장한다.
위험 비교 그래프에서는 낙폭의 크기를 양수로 표현한다.

### 9.4 Capital Exposure

$$
Exposure =
\frac{1}{T}\sum_{t=1}^{T}
\frac{StockValue_t}{NAV_t}
$$

현금 보유 비중이 높은 전략은 시장 노출도가 낮으므로
수익률과 위험 지표를 비교할 때 이를 함께 고려한다.

### 9.5 Stress Return

별도의 스트레스 구간이 지정되지 않으면
각 전략의 최대 낙폭 발생 구간을 사용한다.

따라서 기본 실험에서 stress_return은 MDD와 일치한다.

전략별 최대 낙폭 구간은 서로 다를 수 있으므로
공통 시장 충격에 대한 비교 지표로 해석하지 않는다.

## 10. Reproducibility Protocol

`examples/check_reproducibility.py`

동일한 실행 환경에서 기준 실행 1회와
추가 실행 3회를 수행한다.

10개 CSV 산출물의 SHA-256 해시를 계산하여
총 30회의 파일 단위 비교를 수행한다.

하나라도 해시가 일치하지 않으면 검증을 실패 처리한다.

Random Forest의 병렬 부동소수점 연산 순서에 따른
미세한 확률 차이를 줄이기 위해 단일 스레드를 적용한다.

동일 환경에서의 바이트 단위 재현성 검증은
운영체제, CPU 및 라이브러리 버전이 다른 환경에서도
동일한 해시를 보장한다는 의미는 아니다.

## 11. Research Interpretation

합성 데이터 실험의 목적은 연구 파이프라인의
정상 동작과 평가 절차를 확인하는 것이다.

현재 실험은 실제 금융시장에서의 예측 우위,
통계적 유의성 또는 거래비용 차감 후 수익성을
입증하지 않는다.

모델 간 성과 차이는 예측 능력뿐 아니라
거래 횟수 및 시장 노출도의 차이에서도 발생할 수 있다.

현재 테스트 구간은 이미 평가에 사용되었으므로,
향후 모델 선택이나 성능 개선에 활용할 경우
독립적인 최종 평가 구간으로 다시 간주하지 않는다.

추가적인 연구 제약은
[Research Limitations](limitations.md)에 기술한다.

