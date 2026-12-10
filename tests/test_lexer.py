
from ppc.lexer import Lexer, LexerInput
import pytest
import io

class TestLexerInput:
    def test_nextch_simple(self):
        f = io.StringIO("some initial text data")
        l = LexerInput(f)
        assert l.nextch() == 's'
        assert l.current_char == 's'
        assert l.column_position == 1

        assert l.nextch() == 'o'
        assert l.current_char == 'o'
        assert l.column_position == 2

    def test_nextch_end_of_file(self):
        l = LexerInput(io.StringIO("ab"))
        assert l.at_eof == False

        assert l.nextch() == 'a'
        assert l.nextch() == 'b'

        assert l.nextch() == ''
        assert l.current_char == ''
        assert l.column_position == 2
        assert l.at_eof == True
        assert l.at_eol == True

    def test_nextch_end_of_line(self):
        l = LexerInput(io.StringIO("a\nb"))
        assert l.at_eol == False
        assert l.nextch() == 'a'

        l.nextch()  # don't care about returned character
        assert l.at_eol == True

        # next call will clear at_eol and reset the column position
        assert l.nextch() == 'b'
        assert l.column_position == 1
        assert l.at_eol == False

    def test_peekch(self):
        l = LexerInput(io.StringIO("abcd"))
        assert l.peekch() == 'a'
        assert l.peekch() == 'a'  # peek again
        assert l.nextch() == 'a'  # consume the character
        assert l.nextch() == 'b'  # consume the character
        assert l.peekch() == 'c'

    def test_peekch_end_of_line(self):
        l = LexerInput(io.StringIO("a\nb"))
        assert l.at_eol == False
        assert l.nextch() == 'a'

        assert l.peekch() is not None
        assert l.at_eol == False

        l.nextch()  # consume newline
        assert l.at_eol == True

        # next call will clear at_eol and reset the column position
        assert l.nextch() == 'b'
        assert l.column_position == 1
        assert l.at_eol == False


# Construct Lexer from a string
import ppc.errors
def lexer(str):
    ppc.errors.reset_error_list()  # reset errors before creating a new lexer
    return Lexer(LexerInput(io.StringIO(str)))

def errors_as_set():
    errs = [e[0] for e in ppc.errors.get_error_list()]
    return set(errs)

def checkerror(expected_error):
    __tracebackhide__ = True
    if ppc.errors.error_count() == 0:
        pytest.fail(f"Expected to find error {expected_error}, but found no errors")
    err_set = errors_as_set()
    if expected_error not in err_set:
        pytest.fail(f"Expected to find error {expected_error}, but found errors {err_set
                                                                                 }")

class TestLexer:
    # need more testing of nextch?
    def test_nextch_end_of_line(self):
        l = lexer("a\nb")
        assert l.at_eol() == False
        assert l.nextch() == 'a'

        l.error(174)
        l.error(666)  # not a real error, but just to test that we can record multiple errors
        assert ppc.errors.error_count() == 2

        l.nextch()  # don't care about returned character
        assert l.at_eol() == True

        # next call will clear at_eol and reset the errors
        assert l.nextch() == 'b'
        assert ppc.errors.error_count() == 0
        assert l.at_eol() == False

    def test_keyword_or_ident(self):
        li = LexerInput(io.StringIO("cat.if ="))
        l = Lexer(li)
        sy = l.insymbol()

        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "cat"

        li.nextch()   # kinda lame that we reach into li to advance

        sy = l.keyword_or_ident()
        assert sy.type == SymType.IFSY
        assert sy.str_value == "if"

        # try to trick it
        li = LexerInput(io.StringIO("ify ="))
        l = Lexer(li)
        sy = l.insymbol()
        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "ify"

    def test_keyword_or_ident_directly(self):
        # arguably shouldn't test this, but that's how I started
        li = LexerInput(io.StringIO("cat.if ="))
        li.nextch()
        l = Lexer(li)
        sy = l.keyword_or_ident()

        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "cat"

        li.nextch() # consume end of word
        sy = l.keyword_or_ident()
        assert sy.type == SymType.IFSY
        assert sy.str_value == "if"

        # try to trick it
        li = LexerInput(io.StringIO("ify ="))
        li.nextch()
        l = Lexer(li)
        sy = l.keyword_or_ident()
        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "ify"

    def test_skip_comments(self):
        l = lexer("a (*comment*) b(*x*)c")
        sy = l.insymbol()
        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "a"

        sy = l.insymbol()
        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "b"

        sy = l.insymbol()
        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "c"

    def test_simple_string(self):
        l = lexer("'hello'")
        sy = l.insymbol()
        assert sy.type == SymType.STRINGCONST
        assert sy.str_value == "hello"

    def test_string_with_embedded_quotes(self):
        l = lexer("'''hello'''")
        sy = l.insymbol()
        assert sy.type == SymType.STRINGCONST
        assert sy.str_value == "'hello'"

    def test_unclosed_string(self):
        l = lexer("'hello")
        sy = l.insymbol()
        assert sy is None
        checkerror(202)  # string constant must not exceed source line

    def test_empty_string(self):
        l = lexer("''")
        sy = l.insymbol()
        assert sy is None
        checkerror(205)  # zero-length string

    def test_integer_literal(self):
        l = lexer("12345 ")
        sy = l.insymbol()
        assert sy.type == SymType.INTCONST
        assert sy.str_value == "12345"
        assert sy.actual_value == 12345

    def test_integer_literal_in_range(self):
        l = lexer("12..34 ")
        sy = l.insymbol()
        assert sy.type == SymType.INTCONST
        assert sy.str_value == "12"
        assert sy.actual_value == 12
        # the next two characters are ".."
        assert l.current_char() == '.'
        assert l.peekch() == '.'

    def test_real_literal(self):
        l = lexer("123.45 67. ")
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "123.45"
        assert sy.actual_value == 123.45

        # must include a digit after the decimal point to be a real number
        sy = l.insymbol()
        assert sy is None
        checkerror(201)  # error in real constant

    def test_real_literal_with_exponent(self):
        l = lexer("123.45e-6 67e+3  13e  66.6e+ ")
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "123.45e-6"
        assert sy.actual_value == 0.00012345

        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "67e+3"
        assert sy.actual_value == 67000

        # 13e
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST  # details of real are undefined,
        checkerror(201)  # error in real constant

        # 66.6e+
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST  # details of real are undefined,
        assert ppc.errors.error_count() == 2 # same error no

from ppc.symbol import Operator, SymType
def checksymop(sy, expected_type, expected_operator):
    __tracebackhide__ = True
    if sy is None:
        pytest.fail(f"Expected symbol type {expected_type}, but got no symbol") 
    if not sy.type == expected_type:
        pytest.fail(f"Expected symbol type {expected_type}, but got {sy.type} for symbol {sy.str_value}")
    # not testing for OperatorSymbol, but we could if we wanted to
    if not sy.operator == expected_operator:
        pytest.fail(f"Expected operator {expected_operator}, but got {sy.operator} for symbol {sy.str_value}")

class TestLexerSymbols:
    def test_colon(self):
        l = lexer(": ")
        sy = l.insymbol()
        assert sy.type == SymType.COLON

    def test_colon_equals(self):
        l = lexer(":= ")
        sy = l.insymbol()
        assert sy.type == SymType.BECOMES   

    def test_dot_dot_range(self):
        l = lexer(".. ")
        sy = l.insymbol()
        assert sy.type == SymType.COLON

    def test_dot_something_else(self):
        l = lexer(".x ")
        sy = l.insymbol()
        assert sy.type == SymType.PERIOD

    def test_star(self):
        l = lexer("* ")
        sy = l.insymbol()
        checksymop(sy, SymType.MULOP, Operator.MUL)

    def test_slash(self):
        l = lexer("/ ")
        sy = l.insymbol()
        checksymop(sy, SymType.MULOP, Operator.RDIV)

    def test_plus(self):
        l = lexer("+ ")
        sy = l.insymbol()
        checksymop(sy, SymType.ADDOP, Operator.PLUS)

    def test_minus(self):
        l = lexer("- ")
        sy = l.insymbol()
        checksymop(sy, SymType.ADDOP, Operator.MINUS)

    def test_less_than(self):
        l = lexer("< ")
        sy = l.insymbol()
        checksymop(sy, SymType.RELOP, Operator.LTOP)

    def test_not_equal(self):
        l = lexer("<> ")
        sy = l.insymbol()
        checksymop(sy, SymType.RELOP, Operator.NEOP)

    def test_less_than_equal(self):
        l = lexer("<= ")
        sy = l.insymbol()
        checksymop(sy, SymType.RELOP, Operator.LEOP)

    def test_greater_than(self):
        l = lexer("> >= ")
        sy = l.insymbol()
        checksymop(sy, SymType.RELOP, Operator.GTOP)

        sy = l.insymbol()
        checksymop(sy, SymType.RELOP, Operator.GEOP)

    def test_lparen(self):
        l = lexer("(8 ")
        sy = l.insymbol()
        checksymop(sy, SymType.LPARENT, Operator.NOOP)

    def test_rparen(self):
        l = lexer(") ")
        sy = l.insymbol()
        checksymop(sy, SymType.RPARENT, Operator.NOOP)
