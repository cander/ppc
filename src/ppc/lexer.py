

class LexerInput:
    def __init__(self, in_file):
        # for the moment, assume these are pulic readable
        self.in_file = in_file
        self.current_char = ' ' # prime the pump with space
        self.peek_char = None
        self.line_number = 1
        self.column_position = 0
        self.at_eol = False
        self.at_eof = False

    # https://homepages.cwi.nl/~steven/pascal/book/1lexical.html#nextch
    # Returns the next character in the input stream.
    # Keeps track the current line number and column position
    # At end of line:
    #     at_eol is True, the returned character is undefined,
    #     the line number is incremented, and the column position is reset
    # At end of file, at_eof is True, return ''
    def nextch(self) -> str:
        if self.at_eol:
            self.process_eol()
        
        # if we cared about performance, maybe we'd read a line at a time
        if self.peek_char is not None:
            self.current_char = self.peek_char
            self.peek_char = None
        else:
            self.current_char = self.in_file.read(1)

        if self.current_char == '':
            self.at_eof = True
            self.at_eol = True # EOF is EOL, too
        else:
            self.column_position += 1
            if self.current_char == '\n':
                self.at_eol = True

        return self.current_char

    # Peek at the next character in the input stream without consuming it.
    # This is like input^ in Pascal
    def peekch(self) -> str:
        if self.peek_char is None:
            self.peek_char = self.in_file.read(1)

        return self.peek_char

    # This is not the same as -
    # https://homepages.cwi.nl/~steven/pascal/book/1lexical.html#endofline
    # We only care about our local state relating to eol
    def process_eol(self):
        self.line_number += 1
        self.column_position = 0
        self.at_eol = False

# at some point, just import *
# from ppc.symbol import Symbol, SymType, reserve_to_sym, character_to_sym, character_to_operator
from ppc.symbol import *
import ppc.errors as errors

class Lexer:
    def __init__(self, lexer_input):
        self.lexer_input = lexer_input
        self.curr_sy = None

    # wrappers around FileInput to reduce Demeter violations
    def nextch(self):
        if self.at_eol():
            # maybe we want our own process_eol method?
            self.print_errors()
            self.lexer_input.process_eol()
            errors.reset_error_list()

        if self.at_eof():
            print(f"     *** EOF encountered at line {self.lexer_input.line_number}, column {self.lexer_input.column_position}")
            return ''

        return self.lexer_input.nextch()

    def current_char(self):
        return self.lexer_input.current_char

    def at_eol(self) -> bool:
        return self.lexer_input.at_eol

    def at_eof(self) -> bool:
        return self.lexer_input.at_eof

    def peekch(self):
        return self.lexer_input.peekch()

    # The original code stores the symbol in the global sy.
    # We return it from this function and cache it in curr_sy
    # https://homepages.cwi.nl/~steven/pascal/book/1lexical.html#insymbol
    def insymbol(self) -> Symbol:
        self.skip_whitespace()
        # check for EOF here? Probably
        if self.at_eof():
            self.curr_sy = None
            return self.curr_sy

        # try to keep context for errors that happen. The original code
        # has a glboal call chcnt. We're restricted outside the lexer
        errors.update_last_column(self.lexer_input.column_position)

        # classify the token
        # see https://homepages.cwi.nl/~steven/pascal/book/9program.html#chartypes
        ch = self.current_char()
        if ch.isalpha():
            self.curr_sy = self.keyword_or_ident()
            return self.curr_sy
        elif ch.isdigit():
            self.curr_sy = self.number_literal()
            return self.curr_sy
        # quote
        elif ch == "'":
            self.curr_sy = self.string_or_character_literal()
            return self.curr_sy
        # operators/symbols - special characters
        # want to find left paren but we don't need to worry about comments
        # maybe handle that below
        elif ch in ':.+ - */()=,[]^;<>':
            self.curr_sy = self.symbol_operator(ch)
            return self.curr_sy
        else:
            # not sure if this is the right way to handle this
            self.error(200) # unknown character
            self.nextch() # skip the character
            print(f"insymbol: Unexpected character: {ch} found")
            self.curr_sy = None
            return self.curr_sy

    def skip_whitespace(self):
        while not self.at_eof():
            if self.current_char() in [' ', '\t'] or self.at_eol():
                self.nextch()
            elif self.current_char() == '(' and self.peekch() == '*':
                self.skip_comment()
            else:
                # not whitespace or a comment - done
                return

    # Current character is '(' and we see '*' up next - find the closing
    def skip_comment(self):
        self.nextch()     # swallow (
        self.nextch()     # swallow *
        while not self.at_eof():
            # we could look for options in comments
            # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p373
            if self.nextch() == '*' and self.peekch() == ')':
                self.nextch()     # swallow *
                self.nextch()     # swallow )
                return

    def error(self, ferrnr: int):
        errors.error(ferrnr, self.lexer_input.column_position)

    def print_errors(self) -> None:
        lineno = self.lexer_input.line_number
        for errno, column in errors.get_error_list():
            if errno in errors.ERRORS:
                msg = errors.ERRORS[errno]
                print(f">>    {msg} at line {lineno}, column {column}")
            else:
                print(f">>    Unknown error {errno} at line {lineno}, column {column}")

    # get a keyword or identifier after seeing a letter
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p408
    def keyword_or_ident(self) -> Symbol:
        word = self.current_char()
        # assume identifiers can only be alphanumeric
        while self.nextch().isalnum():
            # allowing identifiers to be unlimited length
            word += self.current_char()

        # look for keywords
        if word in reserve_to_sym:
            return Symbol(word, reserve_to_sym[word])
        else:
            return Symbol(word, SymType.IDENTIFIER)

    # String and character literals are both started with a single quote.
    # A character literal is only one character long.
    # String are longer than one character - no zero-length strings,
    # And, embedded single quotes are represented by two single quotes in a row.
    # Entry condition: current_char is a single quote
    # Exit condition: current_char is past the closing single quote
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p481
    def string_or_character_literal(self) -> Symbol:
        self.nextch() # skip the opening quote
        literal = ''
        while True:
            ch = self.current_char()
            # watch for EOL
            if self.at_eol():
                # not sure if this is the right way to handle this
                # original code doesn't look like it breaks out code when it sees this
                self.error(202) # string literal not terminated
                return None
            if ch == "'":
                # check for embedded single quote
                if self.nextch() == "'":
                    literal += "'"
                    self.nextch()
                else:
                    break
            else:
                literal += ch
                self.nextch()

        # look for zero-length string
        if literal == '':
            self.error(205) # zero-length string
            return None

        # if the string is one character long, it's a character literal,
        # but it's the same symbol type as a string literal -
        # later code will just check the length. It seems like a
        # character literal ought to be a different symbol type, but
        # whatever.
        return Symbol(literal, SymType.STRINGCONST)

    # Called when we've seen a speical character (e.g., punctuation) that
    # we recognize as an operator or similar
    # Similar to https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p503
    def symbol_operator(self, ch) -> Symbol:
        # Todo: there is a variable called op that we should be setting
        op = Operator.NOOP
        match ch:
            case  ':':
                ch = self.nextch()
                if ch == '=':
                    self.nextch() # swallow the '='
                    return OperatorSymbol(":=", SymType.BECOMES)
                else:
                    return OperatorSymbol(":", SymType.COLON)
            # period
            case '.':
                ch= self.nextch()
                if ch == '.':
                    # for some reason, .. is colon
                    return OperatorSymbol(":", SymType.COLON)
                else:
                    return OperatorSymbol(".", SymType.PERIOD)
            # less than
            case '<':
                ch = self.nextch()
                sy = SymType.RELOP
                if ch == '=':
                    return OperatorSymbol("<=", sy, Operator.LEOP)
                elif ch == '>':
                    return OperatorSymbol("<>", sy, Operator.NEOP)
                else:
                    return OperatorSymbol("<", sy, Operator.LTOP)
            # greater than
            case '>':
                ch = self.nextch()
                sy = SymType.RELOP
                if ch == '=':
                    self.nextch() # swallow the '='
                    return OperatorSymbol(">=", sy, Operator.GEOP)
                else:
                    return OperatorSymbol(">", sy, Operator.GTOP)
            # special and lparen
            case _:
                # if either lookup fails we'lll get KeyError, which means a bug
                sy = character_to_sym[ch]
                op = character_to_operator[ch]
                self.nextch() # swallow the character
                return OperatorSymbol(ch, sy, op)
                # print(f"Unexpected character: {ch} found in symb_operator")

    # TBD: is plus/minus in front of literal handled here?
    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p426
    def number_literal(self) -> Symbol:
        # integer portion
        int_str = self.collect_digits()
        # look for decimal point and scientific notation
        if self.current_char() == '.' and self.peekch() == '.':
                # range operator, not a real number
                # leaving the state such that current_char is dot and 
                # the next char is dot, too, so we can recognize ".."
                return Symbol(int_str, SymType.INTCONST, int(int_str))  

        if self.current_char() == '.':
            ch = self.nextch()
            if ch.isdigit():
                frac_str = self.collect_digits()
                float_str = int_str + '.' + frac_str
                # look for scientific notation
                if self.current_char() == 'e':
                    float_str += self.collect_exponent()
                return Symbol(float_str, SymType.REALCONST, float(float_str))
            else:
                # must be at least one digit after the decimal point to be a real number
                self.error(201) # real number not terminated
        else:
            # no decimal point, but could be scientific notation, which makes
            # it a real number.
            if self.current_char() == 'e':
                float_str = int_str + self.collect_exponent()
                return Symbol(float_str, SymType.REALCONST, float(float_str))
            else:
                return Symbol(int_str, SymType.INTCONST, int(int_str))

    # Assume we're sitting on a digit, collect all the following
    # digits for some sort of integer
    def collect_digits(self) -> str:
        num_str = ''
        # worry about maximum length?
        while self.current_char().isdigit():
            num_str += self.current_char()
            self.nextch()

        return num_str

    # Assume we're sitting on the 'e' of a real number, collect the exponent
    # Return empty if there's an error, which will bugger the real number
    # that the lexer finds, but it's an error - accuracy won't matter
    def collect_exponent(self) -> str:
        exp_str = self.current_char() # should be 'e'
        self.nextch()
        if self.current_char() in ['+', '-']:
            exp_str += self.current_char()
            self.nextch()

        if self.current_char().isdigit():
            exp_str += self.collect_digits()
        else:
            self.error(201) # no digits after 'e'
            exp_str = ''

        return exp_str
