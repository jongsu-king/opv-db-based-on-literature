# OPV-DB Scientific Data 릴리스 묶음

[English](README.md) · **한국어**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23682463.svg)](https://doi.org/10.5281/zenodo.23682463)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/jongsu-king/opv-db-based-on-literature)](https://github.com/jongsu-king/opv-db-based-on-literature/releases/latest)

문헌에서 모은 유기 태양전지(OPV) 소자 데이터베이스입니다. 도너와 억셉터, 개방 전압, 단락 전류, 충전율, 광전 변환 효율(PCE)을 담았고, 논문에 나와 있으면 층 구조와 공정 조건도 넣었습니다. 논문 DOI 7,873개에서 얻은 단일 접합 소자 기록 38,849건이 CSV 표 하나에 들어 있으며, 모델링에 쓰도록 더 엄격하게 고른 부분집합 두 개를 표시해 두었습니다.

이 묶음은 Scientific Data 심사와 Zenodo 등록을 위한 공개용 OPV-DB 릴리스입니다. 내부 작업용 폴더보다 일부러 작게 만들었습니다.

![개방 전압에 대한 단락 전류 밀도의 밀도 그림. 점선은 효율이 같은 곳을 잇는다. 0.85 V, 26 mA/cm² 부근에 기록이 가장 많다.](docs/images/voc_jsc.png)

*엄격 성능 벤치마크의 개방 전압과 단락 전류. 색이 진할수록 기록이 많습니다(로그 눈금). 점선은 충전율이 70%일 때의 PCE입니다. 31,360건 중 85건은 축 범위를 벗어납니다.*

**목차:** [원본 OPV-DB와의 관계](#원본-opv-db와의-관계) · [내려받기](#내려받기) · [데이터 살펴보기](#데이터-살펴보기) · [데이터 파일](#들어-있는-데이터-파일) · [열 설명](#열-설명) · [질의 예제](#질의-예제) · [검증 파일](#들어-있는-검증-파일) · [한계](#한계) · [인용](#인용과-라이선스)

## 원본 OPV-DB와의 관계

이 릴리스는 원본 OPV-DB의 **2차 저작물** (derivative work)입니다. Qiu, Jiangjie의 OPV-DB(Zenodo, https://doi.org/10.5281/zenodo.20841543, CC BY 4.0)를 바탕으로, 문헌에서 따로 모은 소자 기록을 합쳐 넓혔습니다. 그래서 기록 수와 범위가 원본과 다릅니다. CC BY 4.0이 요구하는 대로 원본을 위에 밝히고 바꾼 점을 여기에 적습니다.

원본 OPV-DB에서 바꾼 점:

- 문헌에서 독립적으로 모은 OPV 소자 기록을 소자 표에 합쳤습니다.
- 셋으로 나뉘어 있던 소자 등급을 `data/opv_devices.csv` 하나로 모으고, `in_strict_performance_benchmark`와 `in_strict_molecular_benchmark` 열로 등급을 표시했습니다(아래 참고).

이 데이터를 쓸 때는 이 릴리스와 원본 OPV-DB를 함께 인용해 주세요. 이 릴리스의 인용 정보는 `CITATION.cff`에, 만드는 과정에서 쓴 다른 외부 자료는 `THIRD_PARTY_ATTRIBUTION.md`에 있습니다.

## 내려받기

[최신 릴리스](https://github.com/jongsu-king/opv-db-based-on-literature/releases/latest)에 파일 두 개와 `SHA256SUMS.txt`가 있습니다.

| 파일 | 크기 | 내용 |
|---|---:|---|
| `opv-db-<version>-csv.zip` | 3.6 MB | 이 묶음 그대로: `data/`, `validation/`, `metadata/`(고정한 체크섬 포함), README, 데이터 사전, 라이선스와 인용 파일 |
| `opv-db-<version>-sqlite.zip` | 4.9 MB | 같은 표를 SQLite 데이터베이스 하나에 담은 것(`opv_devices`, `materials_reference`, 검증 표, `release_info`)과 문서 |

두 압축 파일 안의 표는 릴리스 태그의 파일과 바이트까지 같고 `metadata/SHA256SUMS.txt`와 일치합니다.

**최신으로 유지하기.** [`scripts/update_opv_db.py`](scripts/update_opv_db.py)는 파이썬 표준 라이브러리만 쓰므로 자기 프로젝트에 복사해 쓸 수 있습니다. 새 릴리스를 내려받아 `SHA256SUMS.txt`와 대조한 뒤 로컬 사본을 바꾸고, 버전을 `VERSION`에 적습니다.

```bash
python update_opv_db.py                    # CSV 묶음을 ./opv-db에 받기
python update_opv_db.py --format sqlite    # SQLite 데이터베이스로 받기
python update_opv_db.py --check            # 새 릴리스가 있으면 종료 코드 10
```

```python
from update_opv_db import ensure_latest
folder = ensure_latest("opv-db")           # 새 릴리스가 있을 때만 내려받음
```

## 데이터 살펴보기

![논문에 보고된 PCE의 누적 히스토그램. 0에서 22%까지를 엄격 분자 벤치마크, 엄격 성능 벤치마크의 나머지, 전체 기록의 나머지로 나누었다. 11%까지 고르게 퍼져 있고 14% 부근에서 줄었다가 15~19%에서 다시 많아진다.](docs/images/pce_hist.png)

*전체 기록의 PCE를 등급별로 나눈 그림. PCE가 없는 156건은 그리지 않았습니다. 중앙값은 전체 8.65%, 엄격 성능 벤치마크 9.47%, 엄격 분자 벤치마크 9.26%입니다.*

![항목별로 값이 있는 기록의 비율을 나타낸 막대그래프 세 개. Voc, Jsc, FF, PCE는 96~100%, 수송층은 약 75~82%, 용매는 약 54%, 열처리 온도는 약 24%다.](docs/images/field_coverage.png)

*항목마다 값이 들어 있는 기록의 비율. 엄격 등급 두 개는 정의에 따라 소자 값 네 개가 모두 있고, 분자 등급은 SMILES 두 개도 모두 있습니다. 공정 조건은 빈 기록이 많으니 모델 입력으로 쓰기 전에 비율을 확인하세요.*

맨 위 그림까지 세 장 모두 [`docs/make_figures.py`](docs/make_figures.py)로 그립니다. 그림마다 쓴 기록 수도 출력합니다.

```bash
pip install pandas numpy matplotlib
python docs/make_figures.py
```

## 들어 있는 데이터 파일

- `data/opv_devices.csv`: 소자 표 하나로 모은 단일 접합 OPV 소자 기록입니다. 단일 셀이 아닌 기록과 모듈, 탠덤·서브셀, 실리콘 하이브리드, 페로브스카이트·할로겐화 납 하이브리드, 이론·계산·소자 시뮬레이션, 광다이오드, 쇼트키 소자, Voc가 2.0 V를 넘는 행, PCE 재계산 오차가 50%를 넘는 행은 뺐습니다. 모델링에 권하는 벤치마크 두 개는 따로 파일로 나누지 않고 `in_strict_performance_benchmark`, `in_strict_molecular_benchmark` 열로 표시했습니다.
- `data/materials_reference.csv`: 물질 이름 4,548개와 SMILES, 다른 이름, 분류, 알려진 HOMO·LUMO 값을 담은 보조 표입니다.

### 등급 고르기

공개한 세 등급은 같은 기록의 포함 관계(분자 ⊂ 성능 ⊂ 전체)이고 값도 같으므로, 표를 걸러 내면 각 등급이 나옵니다.

| 등급 | 조건 | 기록 수 | 필요한 것 |
|---|---|---:|---|
| 전체 | 조건 없음 | 38,849 | 위에 적은 제외 기준 |
| 엄격 성능 벤치마크 | `in_strict_performance_benchmark == true` | 31,360 | DOI, 도너와 억셉터 이름, 소자 값 네 개, 물리 범위 검사 통과, 완전 중복 제거, PCE가 `voc * jsc * ff / 100`과 2% 이내로 일치 |
| 엄격 분자 벤치마크 | `in_strict_molecular_benchmark == true` | 21,720 | 위 조건에 더해 도너와 억셉터의 SMILES |

```python
import pandas as pd

devices = pd.read_csv("data/opv_devices.csv", low_memory=False)
performance = devices[devices["in_strict_performance_benchmark"]]
molecular = devices[devices["in_strict_molecular_benchmark"]]
```

전체 규칙은 [`validation/opv_quality_tier_rules.json`](validation/opv_quality_tier_rules.json)에 있습니다.

## 열 설명

`data/opv_devices.csv`의 주요 열입니다. `materials_reference.csv`까지 포함한 전체 목록은 [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md)에 있습니다.

| 열 | 뜻 |
|---|---|
| `id` | 소자 기록 번호 |
| `doi`, `doi_norm` | 출처 논문의 DOI와 표기를 통일한 DOI |
| `donor`, `acceptor` | 논문에서 뽑은 그대로의 도너, 억셉터 이름 |
| `donor_canonical`, `acceptor_canonical` | 표기를 통일한 물질 이름 |
| `donor_smiles`, `acceptor_smiles` | 분자 구조 문자열(연결된 경우) |
| `voc` | 개방 전압 (V) |
| `jsc` | 단락 전류 밀도 (mA cm⁻²) |
| `ff` | 충전율 (%) |
| `pce` | 논문에 보고된 광전 변환 효율 (%) |
| `pce_recomputed` | `voc * jsc * ff / 100`. 값이 빠져 있으면 빈칸 |
| `pce_relative_error_percent` | 보고된 PCE와 다시 계산한 PCE의 차이 |
| `device_structure`, `device_type` | 층 구조와 소자 구조 종류 |
| `etl`, `htl` (`_canonical` 포함) | 전자 수송층과 정공 수송층 |
| `solvent`, `annealing_temp`, `active_layer_thickness` | 공정 조건(보고된 경우) |
| `homo_d`, `lumo_d`, `homo_a`, `lumo_a` | 물질 참고 표의 에너지 준위. 그 소자에서 잰 값이 아님 |
| `in_strict_performance_benchmark` | 엄격 성능 등급이면 `true` |
| `in_strict_molecular_benchmark` | 엄격 분자 등급이면 `true` |

## 질의 예제

SQLite 파일에서 가장 많이 나오는 도너와 억셉터 조합:

```sql
SELECT donor_canonical, acceptor_canonical,
       count(*) AS n, round(avg(pce), 2) AS mean_pce, round(max(pce), 2) AS max_pce
FROM opv_devices
WHERE in_strict_molecular_benchmark = 'true'
GROUP BY donor_canonical, acceptor_canonical
ORDER BY n DESC LIMIT 8;
```

```text
donor_canonical  acceptor_canonical   n    mean_pce  max_pce
---------------  ------------------  ----  --------  -------
PM6              Y6                  2580     14.23    20.28
PM6              L8-BO               1231     17.09    20.52
P3HT             PCBM                 950      2.80    10.02
PM6              BTP-eC9              944     16.18    20.40
PTB7-Th          PC71BM               628      7.96    12.50
D18              L8-BO                507     18.19    20.94
PBDB-T           ITIC                 486      9.00    21.83
PTB7             PC71BM               417      6.25    16.38
```

pandas로 본 요약 통계:

```python
import pandas as pd

df = pd.read_csv("data/opv_devices.csv", low_memory=False)
perf = df[df["in_strict_performance_benchmark"]]
print(perf[["voc", "jsc", "ff", "pce"]].describe().round(2))
```

```text
            voc       jsc        ff       pce
count  31360.00  31360.00  31360.00  31360.00
mean       0.83     17.10     62.57      9.72
std        0.13      7.73     12.88      5.72
min        0.00      0.00      3.90      0.00
25%        0.78     10.64     54.60      4.58
50%        0.85     17.42     65.25      9.47
75%        0.90     24.73     72.90     15.12
max        1.97     44.32     88.52     21.83
```

## 들어 있는 검증 파일

- `validation/opv_quality_tier_rules.json`
- `validation/opv_quality_tier_summary.csv`
- `validation/opv_quality_tier_field_coverage.csv`
- `validation/opv_pce_consistency_records.csv`

`opv_quality_tier_summary.csv`의 `all_four_metrics_records`는 PCE, Voc, Jsc, FF가 모두 채워진 기록 수입니다. `pce_consistency_checkable_records`는 여기에 `pce_recomputed`와 `pce_relative_error_percent`까지 남아 있는 기록만 센 값입니다.

## 한계

- **엄격 등급은 값이 서로 맞는지를 볼 뿐, 사실인지를 보증하지 않습니다.** 네 값이 서로 맞고 물리 범위 안에 있는지만 검사하므로, 논문에서 잘못 옮긴 값도 통과할 수 있습니다. 예를 들어 PBDB-T:ITIC에서 가장 높은 기록들은 Voc 1.54 V에 PCE 21.8%인데, 이 조합의 평균은 9.0%입니다. 극단적인 값은 인용된 논문에서 확인하세요.
- **기록은 서로 독립이 아닙니다.** 논문 한 편에서 소자가 여러 개 나오는 일이 많으므로, 학습용과 시험용은 DOI 단위로 나누세요.
- **공정 조건은 빈칸이 많습니다.** 위의 비율 그림을 참고하세요.
- **행마다 어느 외부 자료에서 왔는지는 적혀 있지 않습니다.** [`THIRD_PARTY_ATTRIBUTION.md`](THIRD_PARTY_ATTRIBUTION.md)를 보세요.

## 코드 공개 범위

논문 그림과 릴리스 검사에 쓴 코드는 논문의 Code Availability 문구에 따라 따로 보관해야 합니다. 데이터 등록 묶음에는 데이터, 검증 요약, 메타데이터, 출처 표기, 체크섬만 일부러 넣었습니다. 저장소에는 README 그림을 그리는 스크립트와 내려받기 파일을 만들고 갱신하는 스크립트가 더 있습니다.

데이터 릴리스의 정확한 파일 목록과 체크섬은 `metadata/release_manifest.json`과 `metadata/SHA256SUMS.txt`에 있습니다. 이 README처럼 릴리스 뒤에 고친 문서는 고정한 체크섬과 다르지만, 데이터 파일은 일치합니다.

## 인용과 라이선스

[`CITATION.cff`](CITATION.cff)에 있는 이 릴리스의 정보(GitHub에 "Cite this repository" 단추로 나옵니다)와 **원본 OPV-DB**(Qiu, Jiangjie, <https://doi.org/10.5281/zenodo.20841543>)를 함께 인용해 주세요. DOI [10.5281/zenodo.23682463](https://doi.org/10.5281/zenodo.23682463)은 항상 가장 최근에 보관된 버전으로 이어집니다.

데이터는 **CC BY 4.0**으로 배포합니다. [LICENSE](LICENSE)를 보세요. 잘못된 기록이나 다른 문제는 `id`와 DOI를 적어 [Issues](https://github.com/jongsu-king/opv-db-based-on-literature/issues)에 알려 주세요.
