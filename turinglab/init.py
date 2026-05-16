"""
TuringLab paketi.
Dışarıdan 'from turinglab import SingleTapeTM, RunResult' diyince
bu dosya devreye girer ve tm_engine modülünden ilgili sınıfları getirir.
"""
 
from turinglab.tm_engine import SingleTapeTM, RunResult
 
__all__ = ["SingleTapeTM", "RunResult"]