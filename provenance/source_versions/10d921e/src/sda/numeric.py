"""Allocation-safe identity construction, verified equal to numpy.eye.

Observed NumPy 2.4.0 macOS/Python 3.11.1 flat-iterator allocation persistence is
documented in results/C2/identity_allocation_probe.json; no upstream fix assumed.
"""
import numpy as np
def eye(n):
    a=np.zeros((n,n),dtype=np.float64);idx=np.arange(n);a[idx,idx]=1.;return a
