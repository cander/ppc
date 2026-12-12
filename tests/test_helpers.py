
import ppc.errors
import pytest

# get the current list of errors as a set of error numbers
def errors_as_set():
    errs = [e[0] for e in ppc.errors.get_error_list()]
    return set(errs)

# check that a specific error number occurred, failing if not
def check_error(expected_error):
    __tracebackhide__ = True
    if ppc.errors.error_count() == 0:
        pytest.fail(f"Expected to find error {expected_error}, but found no errors")
    err_set = errors_as_set()
    if expected_error not in err_set:
        pytest.fail(f"Expected to find error {expected_error}, but found errors {err_set}")

# check that a specific error number occurred, failing if not
def check_no_errors():
    __tracebackhide__ = True
    if ppc.errors.error_count() != 0:
        pytest.fail(f"Expected no errors, but found errors {errors_as_set()}")