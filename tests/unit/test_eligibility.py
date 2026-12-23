from reviable.domain.eligibility import check_value

def test_free_within_budget_passes():
    assert check_value(actual=38000, operator="lte", wanted=40000) == "pass"

def test_fee_over_budget_fails():
    assert check_value(actual=45000, operator="lte", wanted=40000) == "fail"

def test_missing_fee_is_unknown():
    assert check_value(actual=None, operator="lte", wanted=40000) == "unknown"

def test_weekend_batch_matches():
    assert check_value(actual="weekend", operator="eq", wanted="weekend") == "pass"