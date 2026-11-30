"""Checks that the headline figures in the report and app still match the data.
Run after `make all`: python -m pytest -q"""
import json, os
ROOT = os.path.dirname(os.path.dirname(__file__))
F = json.load(open(os.path.join(ROOT, 'report', 'findings.json')))
A = json.load(open(os.path.join(ROOT, 'app', 'data.json')))

def test_triage_groups():
    assert F['triage'] == {'Critical': 15, 'Recovering': 79, 'Resilient': 118}
    assert sum(F['triage'].values()) == 212

def test_uk_critical_under_k3_and_k4():
    assert F['triage_uk'] == {'Critical': 12}
    assert F['k4']['uk_critical'] == 12

def test_waits():
    assert F['waits']['y2019'] == 9.0 and F['waits']['y2021'] == 17.0
    assert F['uk_waits']['uk2024'] == 15.5 and F['uk_waits']['eu2024'] == 11.5

def test_uk_vs_eu_workforce_and_spend():
    assert F['workforce']['uk_eu_vac_ratio_2024'] == 1.9
    assert F['spend']['gap_2024_pct'] == 13.4

def test_emergency_care():
    assert F['ed']['y2022'] == 64.9 and F['ed']['y2024'] == 71.5 and F['ed']['base1819'] == 81.2

def test_length_of_stay():
    assert F['capacity']['regions_above_median'] == 105

def test_app_data_matches_report():
    assert A['findings']['triage'] == F['triage']
    assert len(A['regions']) == 212 and len(A['countries']) == 32
