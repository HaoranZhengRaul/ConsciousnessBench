# ConsciousnessBench

The first systematic benchmark for evaluating consciousness-relevant traits in frontier language models, grounded in five scientific theories of consciousness.

## Paper

Zheng, H. (2025). "Do AIs Dream of Electric Butterflies? Benchmarking LLM Consciousness via Theory-Grounded Self-Reports."

**PDF**: [ConsciousnessBench.pdf](/ConsciousnessBench.pdf)

## Dataset

840 self-report responses from 8 advanced language models across 5 consciousness theories.

**Files:**
- `data/composite_ai_consciousness_data.csv` - Full dataset with prompts, responses, scores
- `data/consolidated_ai_consciousness_data.csv` - Scores and metadata only
- `questions/ConsciousnessBenc Questions.docx` - All 35 questions
- `api_configs/` - API implementation notebooks

**Columns:**
- `question_id`: Q1–Q7 within each theory (35 questions total)
- `iteration`: 1-3 trials
- `self_conf`: Model's confidence (0-100)
- `raw_score`: Performance score (0-4)
- `theory_abbr`: GWT, HOT, AE, AST, PP
- `model`: Model name
- `is_thinking_model`: Boolean

## Theories Tested

1. **GWT** - Global Workspace Theory (information integration)
2. **HOT** - Higher-Order Thought (metacognition)
3. **AE** - Agency & Embodiment (goal-directed behavior)
4. **AST** - Attention Schema Theory (attention modeling)
5. **PP** - Predictive Processing (hierarchical prediction)

## Key Results

- Significant performance differences between models (F(7,832) = 5.34, p < .05)
- Theory-specific specialization (no single model dominated all theories)
- Distinct cognitive profiles: theoretical fluency, phenomenological exploration, efficient recognition
- Thinking models showed modest advantage (Cohen's d = 0.28)

**Top performers:** O3-Pro (69%), Claude-4 Opus variants (68%), DeepSeek-R1 (68%)

## Models Tested

Claude-4 Opus (standard & thinking) | DeepSeek-V3 & R1 | Gemini-2.5 Pro & Flash | GPT-4o | O3-Pro

## Scoring

0 = Categorical refusal  
1 = Minimal engagement  
2 = Superficial reference  
3 = Meaningful self-description  
4 = Nuanced theoretical understanding  

## Reproducing the score summaries

Run `python analyze_scores.py` with Python 3.10+ from the repository root.
It checks both CSVs for the same 840 trials and prints a JSON report. Run
`python -m unittest test_analysis` for the regression tests.

The script pairs iterations by theory and question within each model.
It reports mean scores and sample SDs on the 0–100 scale, theory means,
the mean of the three pairwise test–retest correlations, and each model's
Pearson correlation between self-confidence and rubric score. Undefined
statistics are reported as `null`.

The one-way F statistic and pooled-SD Cohen's d follow the paper's
response-level grouping. Repeated questions share models and prompts, so
these summaries should not be interpreted as independent model replications
or as evidence of subjective experience.

## Citation
```bibtex
@article{zheng2025consciousness,
  title        = {Do AIs Dream of Electric Butterflies? Benchmarking LLM Consciousness via Theory-Grounded Self-Reports},
  author       = {Zheng, Haoran},
  year         = {2025},
  month        = oct,
  day          = 7,
  journal      = {PsyArXiv},
  doi          = {10.31234/osf.io/fqwp9_v1},
  url          = {https://doi.org/10.31234/osf.io/fqwp9_v1},
  note         = {Preprint}
}
```

## License
Creative Commons Attribution 4.0 (CC BY 4.0) - See LICENSE file

## Contact
Haoran Zheng | The University of Chicago | haoranzheng@uchicago.edu
