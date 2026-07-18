import re
from typing import List, Union


class Token:
    def __init__(self, tipo: str, valor: str):
        self.tipo = tipo
        self.valor = valor

    def __repr__(self):
        return f"Token({self.tipo}, {self.valor!r})"


class Lexer:
    def __init__(self, texto: str):
        self.texto = texto.replace(" ", "")
        self.pos = 0
        self.tokens: List[Token] = []
        self._tokenizar()

    def _tokenizar(self):
        patrones = [
            ("NUM", r"\d+(?:\.\d+)?"),
            ("MAS", r"\+"),
            ("MENOS", r"-"),
            ("MUL", r"\*"),
            ("DIV", r"/"),
            ("POT", r"\^"),
            ("PAREN_IZQ", r"\("),
            ("PAREN_DER", r"\)"),
        ]
        regex = "|".join(f"(?P<{n}>{p})" for n, p in patrones)
        for match in re.finditer(regex, self.texto):
            tipo = match.lastgroup
            valor = match.group()
            self.tokens.append(Token(tipo, valor))

    def __iter__(self):
        return iter(self.tokens)


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def _actual(self) -> Union[Token, None]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _consumir(self, tipo: str) -> Token:
        tok = self._actual()
        if tok is None or tok.tipo != tipo:
            raise SyntaxError(f"Se esperaba {tipo}, se obtuvo {tok}")
        self.pos += 1
        return tok

    def _es_numero(self, tok: Token) -> bool:
        if tok.tipo == "NUM":
            return True
        return False

    def expr(self) -> str:
        resultado = self.term()
        while self._actual() and self._actual().tipo in ("MAS", "MENOS"):
            op = self._consumir(self._actual().tipo)
            derecha = self.term()
            if op.tipo == "MAS":
                resultado = f"{resultado} + {derecha}"
            else:
                resultado = f"{resultado} - {derecha}"
        return resultado

    def term(self) -> str:
        resultado = self.power()
        while self._actual() and self._actual().tipo in ("MUL", "DIV"):
            op = self._consumir(self._actual().tipo)
            derecha = self.power()
            if op.tipo == "MUL":
                resultado = f"{resultado} \\times {derecha}"
            else:
                resultado = f"\\frac{{{resultado}}}{{{derecha}}}"
        return resultado

    def power(self) -> str:
        resultado = self.unary()
        if self._actual() and self._actual().tipo == "POT":
            self._consumir("POT")
            exponente = self.power()
            resultado = f"{resultado}^{{{exponente}}}"
        return resultado

    def unary(self) -> str:
        if self._actual() and self._actual().tipo == "MENOS":
            self._consumir("MENOS")
            return f"-{self.unary()}"
        return self.atom()

    def atom(self) -> str:
        tok = self._actual()
        if tok is None:
            raise SyntaxError("Expresión incompleta")
        if self._es_numero(tok):
            self._consumir("NUM")
            return tok.valor
        if tok.tipo == "PAREN_IZQ":
            self._consumir("PAREN_IZQ")
            resultado = self.expr()
            self._consumir("PAREN_DER")
            return f"\\left({resultado}\\right)"
        raise SyntaxError(f"Token inesperado: {tok}")


def convertir(expr: str, entorno: bool = False) -> str:
    lexer = Lexer(expr)
    parser = Parser(list(lexer))
    latex = parser.expr()
    if parser._actual() is not None:
        raise SyntaxError(f"Tokens extra después de la expresión: {parser._actual()}")
    if entorno:
        return f"$$ {latex} $$"
    return f"$ {latex} $"


def analizar(expr: str) -> dict:
    lexer = Lexer(expr)
    tokens = list(lexer)
    depth = 0
    for i, tok in enumerate(tokens):
        if tok.tipo == "PAREN_IZQ":
            depth += 1
        elif tok.tipo == "PAREN_DER":
            depth -= 1
        elif depth == 0 and tok.tipo in ("MAS", "MENOS", "MUL", "DIV"):
            mapa = {"MAS": "suma", "MENOS": "resta", "MUL": "multiplicacion", "DIV": "division"}
            a = "".join(t.valor for t in tokens[:i])
            b = "".join(t.valor for t in tokens[i + 1:])
            return {"tipo": mapa[tok.tipo], "a": a, "b": b, "expresion": expr}
    return {"tipo": "numero", "a": expr, "b": "", "expresion": expr}
