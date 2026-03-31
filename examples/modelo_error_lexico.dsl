a \sim \normal(10, 0.5);
b \sim \tablax((10,0.5),(15,0.3),(20,0.2));

x = a + b;

\simulaciones(1000);
\resultados(promedio,maximo);