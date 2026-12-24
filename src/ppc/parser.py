from ppc.errors import error
from ppc.lexer import Lexer
from ppc.display import Display
from ppc.symbol import SymType

class Parser:
    def __init__(self, lexer, display):
        self.lexer = lexer
        self.display = display
        self.lexer.insymbol() # not sure if we should always do this

    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p3566
    def sy_type(self) -> SymType:
        return self.lexer.curr_sy.type

    def block(self):
        if self.sy_type() == SymType.LABELSY:
            self.lexer.insymbol()
            self.labeldeclaration()
        # if sy = labelsy then
        #   begin insymbol; labeldeclaration end;
        # if sy = constsy then
        #   begin insymbol; constdeclaration end;

    def labeldeclaration(self):
        if self.sy_type() == SymType.INTCONST:
            labval = int(self.lexer.curr_sy.actual_value)
            lbname = 69 # should be genlabel()
            self.display.insert_label(labval, lbname)
            self.lexer.insymbol()
        else:
            error(15)
        # look for comma
        # keep looping until semicolon
