GRAMATICA = r"""
programa               ::= declaraciones asignacion simulaciones resultados EOF

declaraciones          ::= declaracion declaraciones | declaracion
declaracion            ::= IDENTIFICADOR SIM distribucion PUNTO_Y_COMA

distribucion           ::= NORMAL PAREN_IZQ NUMERO COMA NUMERO PAREN_DER
                         | UNIFORME PAREN_IZQ expresion_numerica_simple COMA expresion_numerica_simple PAREN_DER
                         | TABLA PAREN_IZQ lista_pares PAREN_DER

lista_pares            ::= par COMA lista_pares | par
par                    ::= PAREN_IZQ NUMERO COMA NUMERO PAREN_DER

asignacion             ::= IDENTIFICADOR IGUAL expresion PUNTO_Y_COMA

expresion              ::= termino ((MAS | MENOS) termino)*
termino                ::= factor ((MULT | DIV) factor)*
factor                 ::= IDENTIFICADOR
                         | NUMERO
                         | MENOS factor
                         | PAREN_IZQ expresion PAREN_DER

expresion_numerica_simple ::= NUMERO
                            | MENOS NUMERO

simulaciones           ::= SIMULACIONES PAREN_IZQ NUMERO PAREN_DER PUNTO_Y_COMA
resultados             ::= RESULTADOS PAREN_IZQ lista_resultados PAREN_DER PUNTO_Y_COMA
lista_resultados       ::= resultado COMA lista_resultados | resultado
resultado              ::= PROMEDIO | MINIMO | MAXIMO
"""