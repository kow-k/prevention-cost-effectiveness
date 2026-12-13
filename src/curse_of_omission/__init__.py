"""curse_of_omission: the expected cost of not considering uncertain factors (omission regret),
and the optimal timing of acting on them."""
from .model import (evaluate, decompose, robust_omega, liability_per_event, private_incentive,
                    responsibility_degree, omission_responsibility, shapley)
from .sampling import sample, bounds
from .dynamic import DynamicProblem, Measure, Renewal, annual_rate, bpt_cdf

__all__ = ["evaluate", "decompose", "robust_omega", "liability_per_event", "private_incentive",
           "responsibility_degree", "omission_responsibility", "shapley", "sample", "bounds",
           "DynamicProblem", "Measure", "Renewal", "annual_rate", "bpt_cdf"]
__version__ = "0.1.0"
