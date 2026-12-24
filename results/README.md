# Research Outputs

> JARVIS Research — Experimental Outputs and Evaluation Protocol

## 1. Output Policy

본 저장소의 모든 실험 산출물은 자체 생성한
합성 데이터를 기반으로 한다.

실험 CSV는 Git 추적 대상에서 제외하며,
데이터 생성 코드와 실행 스크립트를 통해
동일한 실험을 재구성할 수 있도록 설계한다.

저장소에 포함된 시각 자료 역시 합성 데이터
실험 결과를 기반으로 제작하였다.

## 2. Generate Experimental Outputs

저장소의 루트 디렉터리에서 실행한다.

```bash
python -B examples/run_pipeline.py
```

실험 결과는 다음 디렉터리에 생성된다.

```text
results/synthetic_demo/
```

동일한 경로에서 파이프라인을 다시 실행하면
기존 실험 산출물이 갱신된다.

## 3. Output Inventory

| File | Default Shape | Description |
|---|---|---|
| synthetic_panel.csv | 5000 x 21 | 합성 통합 데이터 |
| panel_features.csv | 5000 x 41 | 특성 및 품질 진단 |
| price_review.csv | 0 x 6 | 비활성 및 거래 재개 검토 |
| quality_by_year.csv | Grouped summary | 종목별 연도별 품질 집계 |
| validation_predictions.csv | 975 x 12 | 검증 구간 예측 결과 |
| test_predictions.csv | 975 x 12 | 테스트 구간 예측 결과 |
| model_metrics.csv | 12 x 6 | 모델별 분류 성능 |
| backtest_metrics.csv | 20 x 7 | 전략별 거래 성과 |
| equity_curves.csv | 4000 x 7 | 일별 포트폴리오 가치 |
| risk_metrics.csv | 20 x 8 | 전략별 위험 지표 |

위 크기는 기본 합성 실험 설정을 기준으로 한다.

각 열의 자료형, 단위 및 정의는
[Data Dictionary](../docs/data_dictionary.md)를 참고한다.

## 4. Evaluation Configuration

| Parameter | Value |
|---|---|
| Synthetic equities | 5 |
| Simulated weekdays | 1,000 |
| Predictive features | 14 |
| Training observations | 2,680 |
| Validation observations | 975 |
| Test observations | 975 |
| Initial capital | KRW 100,000,000 |
| Holding period | 5 sessions |
| Probability threshold | 0.5 |
| Transaction costs | 0, 10, 30, 50 bp |
| Portfolio strategies | 5 |
| Portfolio simulations | 20 |

## 5. Classification Evaluation

Primary output: model_metrics.csv

평가 지표는 다음 세 가지로 구성된다.

- Accuracy: 분류 정확도
- ROC-AUC: 예측 점수의 순위 구분 능력
- Brier score: 확률 예측의 평균 제곱 오차

검증 구간과 테스트 구간을 각각 평가한다.

학습 모델은 Logistic Regression, Random Forest,
XGBoost 및 세 모델의 확률 평균 앙상블이다.

Always-up과 training prevalence를 기준 모델로 사용한다.

## 6. Portfolio Evaluation

Primary outputs:

- backtest_metrics.csv
- equity_curves.csv
- risk_metrics.csv

각 전략에 네 가지 거래비용 조건을 적용하여
총 20개의 포트폴리오 시뮬레이션을 수행한다.

포트폴리오 평가에서는 다음 항목을 확인한다.

- 실제 진입 포지션 수
- 최종 순자산가치
- 누적 순수익률
- 누적 거래비용
- 최대 낙폭
- 연율화 변동성
- Sharpe ratio
- 평균 주식 노출도

Training prevalence는 분류 평가에만 사용하며,
포트폴리오 전략에는 포함하지 않는다.

## 7. Reference Results

### 7.1 Test Classification

| Model | Accuracy | ROC-AUC | Brier |
|---|---:|---:|---:|
| Always-up | 0.467692 | 0.500000 | 0.532308 |
| Prevalence | 0.467692 | 0.500000 | 0.250309 |
| Logistic | 0.442051 | 0.428341 | 0.290779 |
| Random Forest | 0.499487 | 0.520404 | 0.255052 |
| XGBoost | 0.489231 | 0.523840 | 0.259357 |
| Ensemble | 0.477949 | 0.486217 | 0.263907 |

### 7.2 Portfolio Results at 30 bp

| Strategy | Net Return | MDD | Mean Exposure |
|---|---:|---:|---:|
| Always-up | -0.164158 | -0.230782 | 0.775254 |
| Logistic | -0.135474 | -0.210166 | 0.465484 |
| Random Forest | -0.057199 | -0.131172 | 0.383554 |
| XGBoost | -0.062420 | -0.128613 | 0.399194 |
| Ensemble | -0.081156 | -0.171780 | 0.420415 |

위 수치는 기본 설정의 로컬 참조 실험 결과이며,
소수점 여섯 자리로 반올림하였다.

다른 실행 환경에서의 미세한 부동소수점 차이가
발생할 수 있다.

## 8. Visualization

다음 명령어로 시각 자료를 생성한다.

```bash
python -B examples/plot_results.py
python -B examples/plot_architecture.py
```

| Visualization | Purpose |
|---|---|
| [System Architecture](../assets/architecture.svg) | 전체 연구 구조 |
| [Model Comparison](../assets/model_comparison.png) | 분류 성능 비교 |
| [Equity Curves](../assets/equity_curves.png) | 포트폴리오 가치 변화 |
| [Cost Sensitivity](../assets/cost_sensitivity.png) | 거래비용 민감도 |
| [Risk Comparison](../assets/risk_comparison.png) | 위험 지표 비교 |
| [Capital Exposure](../assets/capital_exposure.png) | 시장 노출도 비교 |

시각 자료는 실험 결과의 해석을 보조하기 위한
자료이며 원본 CSV의 수치 검증을 대체하지 않는다.

## 9. Output Verification

### Automated Tests

```bash
python -B -m unittest discover -s tests -v
```

### Reproducibility Verification

```bash
python -B examples/check_reproducibility.py
```

기준 실행 1회와 반복 실행 3회를 수행하여
10개 CSV에 대한 총 30회의 SHA-256 해시를 비교한다.

검증 기준은 동일 환경 내 출력 파일의 일치 여부이다.

## 10. Interpretation Guidelines

실험 결과는 다음 원칙에 따라 해석한다.

1. 합성 데이터 결과를 실제 시장 성과로 해석하지 않는다.
2. 분류 정확도와 투자 수익률을 구분한다.
3. 작은 성능 차이를 통계적 유의성으로 해석하지 않는다.
4. 거래비용 및 자본 노출도 차이를 함께 고려한다.
5. 테스트 통과와 투자 전략의 유효성을 구분한다.
6. 이미 확인한 테스트 구간을 새로운 독립 평가로 간주하지 않는다.

현재 실험에서는 안정적인 예측 우위가 확인되지 않았으며,
모든 전략이 기본 테스트 구간에서 손실을 기록하였다.

본 결과는 연구 파이프라인의 구현 및 평가 방법을
검증하기 위한 참조 실험이다.

## Related Documentation

- [Project Overview](../README.md)
- [Research Methodology](../docs/methodology.md)
- [Data Dictionary](../docs/data_dictionary.md)
- [Reproducibility](../docs/reproducibility.md)
- [Research Limitations](../docs/limitations.md)

