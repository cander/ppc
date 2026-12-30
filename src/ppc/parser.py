from ppc.errors import error
from ppc.lexer import Lexer
from ppc.display import Display
from ppc.symbol import SymType

class Parser:
    def __init__(self, lexer, display):
        self.lexer = lexer
        self.display = display
        self._intlabel = 0
        self.lexer.insymbol() # not sure if we should always do this

    # https://homepages.cwi.nl/~steven/pascal/book/pcom.html#p3566
    def sy_type(self) -> SymType:
        if self.lexer.curr_sy is not None:
            return self.lexer.curr_sy.type
        return None

    def skip(self, fsys):
        while self.sy_type() not in fsys and not self.lexer.at_eof():
            self.lexer.insymbol()
        if self.sy_type() not in fsys:
            self.lexer.insymbol()

    def block(self, fsys):
        if self.sy_type() == SymType.LABELSY:
            self.lexer.insymbol()
            self.labeldeclaration(fsys)
        # if sy = labelsy then
        #   begin insymbol; labeldeclaration end;
        # if sy = constsy then
        #   begin insymbol; constdeclaration end;

    def genlabel(self):
        self._intlabel = self._intlabel + 1
        return self._intlabel

    def labeldeclaration(self, fsys):
        syms = fsys.union({SymType.COMMA,SymType.SEMICOLON})
        done = False
        while not done:
            if self.sy_type() == SymType.INTCONST:
                labval = int(self.lexer.curr_sy.actual_value)
                lbname = self.genlabel()
                self.display.insert_label(labval, lbname)
                self.lexer.insymbol()
            else:
                error(15)

            if self.sy_type() not in syms:
                error(6)
                self.skip(syms)
            if self.sy_type() == SymType.COMMA:
                self.lexer.insymbol()
            else:
                done = True

        if self.sy_type() == SymType.SEMICOLON:
            self.lexer.insymbol()
        else:
            error(14)
