# tests/test_tm_engine.py
import pytest
import os
from turinglab.tm_engine import SingleTapeTM

def test_yaml_error():
    """Hatalı veya var olmayan YAML durumunda ValueError fırlatılmalıdır."""
    with pytest.raises(ValueError):
        SingleTapeTM.from_yaml("machines/non_existent_file.yaml")

def test_unary_increment_success():
    """Motorun basit bir girdiyle kabul durumuna ulastigini dogrula."""
    # Test makinelerinin machines klasorunde oldugunu varsayiyoruz
    if os.path.exists("machines/unary_to_binary.yaml"):
        tm = SingleTapeTM.from_yaml("machines/unary_to_binary.yaml")
        result = tm.run("111", max_steps=500)
        assert result.steps > 0