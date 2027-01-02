# Statistical Analysis Python Helper Reference

## scripts/analysis.py

- throw_if(name, value): Reject a missing or blank required value.
- check_assumptions(groups, alpha=0.05): Run per-group Shapiro-Wilk checks for sample sizes from 3 through 5000 and median-centered Levene testing for variance homogeneity.

The helper does not select the study design, diagnose regression residuals, estimate effect sizes, or produce a statistical conclusion. Review plots and assumptions in context.
