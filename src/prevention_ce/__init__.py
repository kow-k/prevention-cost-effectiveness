"""Cost-effectiveness of prevention under uncertainty: the omission-regret model."""
from .model import (evaluate, decompose, robust_omega, liability_per_event, private_incentive,
                    responsibility_degree, omission_responsibility, shapley)
from .sampling import sample, bounds

__all__ = ["evaluate", "decompose", "robust_omega", "liability_per_event", "private_incentive",
           "responsibility_degree", "omission_responsibility", "shapley", "sample", "bounds"]
__version__ = "0.1.0"
