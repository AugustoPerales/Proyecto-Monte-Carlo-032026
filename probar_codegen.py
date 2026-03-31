from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic_validator import SemanticValidator
from app.compiler.codegen import PythonCodeGenerator

texto = """a \\sim \\normal(10, 0.5);
b \\sim \\tabla((10,0.5),(15,0.3),(20,0.2));
c \\sim \\uniforme(-20,30);

x = a + b - c;

\\simulaciones(1000000);
\\resultados(promedio,minimo,maximo);
"""

lexer = Lexer(texto)
tokens = lexer.tokenizar()

parser = Parser(tokens)
ast = parser.parse()

validator = SemanticValidator()
validator.validate(ast)

generator = PythonCodeGenerator()
codigo = generator.generate(ast)

print(codigo)

generator.guardar_codigo(codigo, "generated/modelo_generado.py")
print("\nArchivo generado en: generated/modelo_generado.py")