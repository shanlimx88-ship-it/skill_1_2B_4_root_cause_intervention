# Skill 1.2B-4: Root Cause Diagnosis + Intervention + A/B Test

## Overview
Diagnose why users churn, recommend interventions, and design A/B tests to validate effectiveness.

## Output

| Section | Content |
|---------|---------|
| Intervention Plan | Each root cause → action → priority → A/B test design |
| A/B Test Framework | Hypothesis, treatment, control, metrics, sample size |
| Root Cause Distribution | User counts and percentages |

## Priority Levels

| Priority | Criteria |
|----------|----------|
| P0 | High impact, high urgency → immediate action |
| P1 | Medium impact → short-term action |
| P2 | Low impact → monitor |

## A/B Test Design

Each intervention includes:
- **Hypothesis**: What we expect to happen
- **Treatment/Control**: What users see
- **Primary Metric**: The main success indicator
- **Guardrail Metric**: What must not degrade
- **Duration**: How long to run the test

## Sample Size Calculation

Based on two-proportion Z-test:
- baseline_rate = 50%
- MDE = 10%
- power = 80%
- alpha = 5%
→ ~1,550 users per group

## Quick Start

```bash
pip install pandas numpy jinja2 scipy statsmodels
python3 root_cause_intervention.py
open output/intervention_report.html
