# Especificación del DSL

Este DSL es un lenguaje específico de dominio para definir modelos de simulación Monte Carlo.

Permite:

- declarar variables aleatorias
- definir una expresión objetivo
- indicar el número de simulaciones
- solicitar estadísticas de salida

## Estructura general esperada

1. Declaración de variables aleatorias
2. Definición de la expresión objetivo
3. Número de simulaciones
4. Resultados solicitados

## Palabras reservadas

El lenguaje aceptará las siguientes palabras reservadas:

- \sim
- \normal
- \uniforme
- \tabla
- \simulaciones
- \resultados
- promedio
- minimo
- maximo

## Símbolos permitidos

- letras para nombres de variables
- números enteros y decimales
- paréntesis: ( )
- comas: ,
- punto y coma: ;
- signo igual: =
- operadores aritméticos: + - * /

## Formas válidas

### Declaración de variable aleatoria normal

a \sim \normal(10, 0.5);

### Declaración de variable aleatoria uniforme

b \sim \uniforme(1, 8);

### Declaración de variable aleatoria tabular

c \sim \tabla((10,0.5),(15,0.3),(20,0.2));

### Definición de expresión objetivo

x = a + b - c;

### Número de simulaciones

\simulaciones(100000);

### Resultados solicitados

\resultados(promedio,minimo,maximo);

## Ejemplo completo válido

a \sim \normal(10, 0.5);
b \sim \tabla((10,0.5),(15,0.3),(20,0.2));
c \sim \uniforme(-20,30);

x = a + b - c;

\simulaciones(1000000);
\resultados(promedio,minimo,maximo);

## Restricciones

No se permitirá:

- usar palabras distintas a las definidas en el DSL
- usar funciones externas de Python
- declarar variables sin punto y coma
- usar variables no declaradas previamente
- usar distribuciones con parámetros inválidos
- usar probabilidades negativas o mayores que 1
- usar una distribución uniforme donde el mínimo sea mayor o igual al máximo
- omitir la instrucción \simulaciones(...)
- omitir la instrucción \resultados(...)