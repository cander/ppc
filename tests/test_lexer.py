import pytest
from ppc.lexer import Lexer, LexerInput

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



class TestLexer:
    # need more testing of nextch?
    def test_nextch_end_of_line(self):
        l = Lexer(LexerInput(io.StringIO("a\nb")))
        assert l.at_eol() == False
        assert l.nextch() == 'a'

        l.error(123)
        assert l.error_count() == 1

        l.nextch()  # don't care about returned character
        assert l.at_eol() == True

        # next call will clear at_eol and reset the errors
        assert l.nextch() == 'b'
        assert l.error_count() == 0
        assert l.at_eol() == False

    def test_keyword_or_ident(self):
        li = LexerInput(io.StringIO("cat.if ="))
        l = Lexer(li)
        sy = l.insymbol()

        assert sy.type == SymType.IDENTIFIER
        assert sy.str_value == "cat"

        li.nextch()   # kinda lame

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
        li = LexerInput(io.StringIO("a (*comment*) b(*x*)c"))
        l = Lexer(li)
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
        l = Lexer(LexerInput(io.StringIO("'hello'")))
        sy = l.insymbol()
        assert sy.type == SymType.STRINGCONST
        assert sy.str_value == "hello"

    def test_string_with_embedded_quotes(self):
        l = Lexer(LexerInput(io.StringIO("'''hello'''")))
        sy = l.insymbol()
        assert sy.type == SymType.STRINGCONST
        assert sy.str_value == "'hello'"

    def test_unclosed_string(self):
        l = Lexer(LexerInput(io.StringIO("'hello")))
        sy = l.insymbol()
        assert sy is None
        assert l.error_count() > 0  # could test error number

    def test_empty_string(self):
        l = Lexer(LexerInput(io.StringIO("''")))
        sy = l.insymbol()
        assert sy is None
        assert l.error_count() > 0

    def test_integer_literal(self):
        l = Lexer(LexerInput(io.StringIO("12345 ")))
        sy = l.insymbol()
        assert sy.type == SymType.INTCONST
        assert sy.str_value == "12345"
        assert sy.actual_value == 12345

    def test_integer_literal_in_range(self):
        l = Lexer(LexerInput(io.StringIO("12..34 ")))
        sy = l.insymbol()
        assert sy.type == SymType.INTCONST
        assert sy.str_value == "12"
        assert sy.actual_value == 12
        # the next two characters are ".."
        assert l.current_char() == '.'
        assert l.peekch() == '.'

    def test_real_literal(self):
        l = Lexer(LexerInput(io.StringIO("123.45 67. ")))
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "123.45"
        assert sy.actual_value == 123.45

        # must include a digit after the decimal point to be a real number
        sy = l.insymbol()
        assert sy is None
        assert l.error_count() == 1

    def test_real_literal_with_exponent(self):
        l = Lexer(LexerInput(io.StringIO("123.45e-6 67e+3  13e  66.6e+ ")))
        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "123.45e-6"
        assert sy.actual_value == 0.00012345

        sy = l.insymbol()
        assert sy.type == SymType.REALCONST
        assert sy.str_value == "67e+3"
        assert sy.actual_value == 67000

        sy = l.insymbol()
        assert sy.type == SymType.REALCONST  # details of real are undefined,
        assert l.error_count() == 1

        sy = l.insymbol()
        assert sy.type == SymType.REALCONST  # details of real are undefined,
        assert l.error_count() == 2

from ppc.symbol import Operator, OperatorSymbol, SymType
class TestLexerSymbols:
    def test_colon(self):
        l = Lexer(LexerInput(io.StringIO(": ")))
        sy = l.insymbol()
        assert sy.type == SymType.COLON

    def test_colon_equals(self):
        l = Lexer(LexerInput(io.StringIO(":= ")))
        sy = l.insymbol()
        assert sy.type == SymType.BECOMES   

    def test_dot_dot_range(self):
        l = Lexer(LexerInput(io.StringIO(".. ")))
        sy = l.insymbol()
        assert sy.type == SymType.COLON

    def test_dot_something_else(self):
        l = Lexer(LexerInput(io.StringIO(".x ")))
        sy = l.insymbol()
        assert sy.type == SymType.PERIOD

    def test_star(self):
        l = Lexer(LexerInput(io.StringIO("* ")))
        sy = l.insymbol()
        assert sy.type == SymType.MULOP
        assert sy.operator == Operator.MUL

    def test_slash(self):
        l = Lexer(LexerInput(io.StringIO("/ ")))
        sy = l.insymbol()
        assert sy.type == SymType.MULOP
        assert sy.operator == Operator.RDIV

    def test_plus(self):
        l = Lexer(LexerInput(io.StringIO("+ ")))
        sy = l.insymbol()
        assert sy.type == SymType.ADDOP
        assert sy.operator == Operator.PLUS

    def test_minus(self):
        l = Lexer(LexerInput(io.StringIO("- ")))
        sy = l.insymbol()
        assert sy.type == SymType.ADDOP
        assert sy.operator == Operator.MINUS

    def test_less_than(self):
        l = Lexer(LexerInput(io.StringIO("< ")))
        sy = l.insymbol()
        assert sy.type == SymType.RELOP
        assert sy.operator == Operator.LTOP

    def test_not_equal(self):
        l = Lexer(LexerInput(io.StringIO("<> ")))
        sy = l.insymbol()
        assert sy.type == SymType.RELOP
        assert sy.operator == Operator.NEOP

    def test_less_than_equal(self):
        l = Lexer(LexerInput(io.StringIO("<= ")))
        sy = l.insymbol()
        assert sy.type == SymType.RELOP
        assert sy.operator == Operator.LEOP


    def test_greater_than(self):
        l = Lexer(LexerInput(io.StringIO("> >= ")))
        sy = l.insymbol()
        assert sy.type == SymType.RELOP
        assert sy.operator == Operator.GTOP

        sy = l.insymbol()
        assert sy.type == SymType.RELOP
        assert sy.operator == Operator.GEOP
