"""
Algorithmic problem generators for SOA Exam P topics.

Each generator module (discrete, continuous, probability, multivariate) registers
its functions via the @register decorator in base.py. Call
generate(kind, ask, params, seed) to produce a Problem.

A concept maps to a kind string (e.g. "binomial", "normal"). Each kind exposes
one or more ask variants (e.g. "mean", "pmf_eq"). The full ask list lives in
data/concept_graph.seed.json under generator.params.ask.
"""
