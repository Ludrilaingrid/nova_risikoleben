# actuarial_term_life_valuation
Python-based actuarial valuation engine for term life insurance, including mortality table extraction and validation (DAV 2008 T), net and gross premium calculation, and prospective reserve modelling.
# Actuarial Term Life Insurance Valuation

## 1. Project Overview

This project implements a Python-based actuarial valuation engine
for term life insurance (Risikolebensversicherung).

The objective is to translate actuarial theory into a structured,
reproducible and maintainable software solution for insurance
premium calculation and prospective reserving.


## 2. Key Features

- Extraction of mortality data from the DAV 2008 T mortality tables
- Automated data transformation and validation
- Calculation of survival and death probabilities
- Calculation of actuarial present value factors
- Net single premium calculation
- Annual net premium calculation
- Annual gross premium calculation incorporating expenses
- Prospective net premium reserve calculation
- SQL database schema for insurance policies and mortality tables

## 3. Actuarial Methodology

### 3.1 Model Assumptions

The valuation framework is based on the following assumptions:

- Fixed insurance term
- Constant sum insured
- Constant annual technical interest rate
- Death benefits paid at the end of the year of death
- Annual premiums paid in advance while the insured is alive
- Age-dependent mortality probabilities
- No surrender or lapse modelling

### 3.2 Mortality and Survival Probabilities

The probability that an individual aged x survives another
k years is calculated as:

$$
{}_kp_x = \prod_{j=0}^{k-1}(1-q_{x+j})
$$

where $q_x$ denotes the annual mortality probability at age x.

### 4.3 Actuarial Present Value Factors

The actuarial present value factor of a term life insurance
benefit is:

$$
A_{x:\overline{n}|}^{1}
=
\sum_{k=0}^{n-1}
v^{k+1}{}_kp_xq_{x+k}
$$

The corresponding temporary life annuity-due factor is:

$$
\ddot{a}_{x:\overline{n}|}
=
\sum_{k=0}^{n-1}
v^k{}_kp_x
$$

where the annual discount factor is:

$$
v = \frac{1}{1+i}
$$

### 4.4 Premium Calculation

The net single premium is calculated as:

$$
NSP = S A_{x:\overline{n}|}^{1}
$$

The annual net premium follows from the equivalence principle:

$$
P = \frac{NSP}{\ddot{a}_{x:\overline{n}|}}
$$

The annual gross premium incorporates acquisition,
administrative and premium-related expenses:

$$
G =
\frac{
NSP+\gamma S\ddot{a}_{x:\overline{n}|}
}{
(1-\beta)\ddot{a}_{x:\overline{n}|}-\alpha n
}
$$

where:

- $S$: sum insured
- $n$: insurance term
- $\alpha$: acquisition expense rate applied to the total
  contractual gross premium sum
- $\beta$: premium-related expense rate
- $\gamma$: annual expense rate applied to the sum insured

### 3.5 Prospective Reserving

The prospective net premium reserve is defined as the
difference between the actuarial present value of future
insurance benefits and future net premiums.

$$
V_k =
S A_{x+k:\overline{n-k}|}^{1}
-
P\ddot{a}_{x+k:\overline{n-k}|}
$$

The reserve is evaluated immediately before the premium
payment at policy duration k, conditional on survival.

This implementation focuses on classical actuarial net
premium reserving rather than regulatory valuation under
Solvency II or German commercial accounting standards (HGB).

## 4. Mortality Data

The project uses mortality probabilities from the DAV 2008 T
mortality tables published by the Deutsche Aktuarvereinigung
(DAV).

The data distinguishes between:

- Male and female insured individuals
- First-order mortality assumptions (1. Ordnung)
- Second-order mortality assumptions (2. Ordnung)
- Ages from 0 to 121

### Data Source

[Official DAV 2008 T documentation](https://aktuar.de/content/PDF/Fachwissen/20080708_DAV_2008_T.pdf)

### Data Processing Pipeline

The mortality data processing workflow consists of:

1. PDF data extraction
2. Data transformation into a structured tabular format
3. Data quality validation
4. CSV export
5. Mortality table loading for actuarial calculations


## 5. Data Validation

The mortality data validation module checks:

- Expected data structure
- Completeness of mortality table combinations
- Uniqueness of mortality table records
- Mortality probabilities within the interval [0, 1]
- Consistency between first-order and second-order
  mortality assumptions
- Terminal mortality probability equal to one

Input validation is also incorporated into the actuarial
calculation functions.

## 6. Database Design

The SQL component defines a relational database structure
for insurance policies and mortality assumptions.

| Table | Description |
|-------|-------------|
| policen_risikoleben | Term life insurance policy data |
| sterbetafel | Mortality probabilities and table characteristics |

The database schema provides a foundation for future
database-driven portfolio valuation.

## 7. Project Structure

```text
risikolebenversicherung/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── sql/
│   ├── 01_policen_risikoleben.sql
│   └── 02_sterbetafel.sql
│
├── src/
│   ├── __init__.py
│   ├── data_extraction.py
│   ├── data_export.py
│   ├── data_loader.py
│   └── inspect_pdf.py
│
├── main.py
├── risikoleben.py
├── .gitignore
└── README.md
```

## 8. Installation and Usage

### Prepare Mortality Data

Download the DAV 2008 T PDF from the official source.

Create the following directories if they do not exist:

```text
data/raw/
data/processed/
```

Save the PDF as:

```text
data/raw/DAV_2008_T.pdf
```

### Run the Data Processing Pipeline

```bash
python main.py
```

The pipeline extracts, validates and exports the mortality
data for subsequent actuarial calculations.

### Actuarial Calculations

The module `risikoleben.py` contains the core actuarial
functions for premium and reserve calculations.

