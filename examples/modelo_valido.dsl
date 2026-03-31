a \sim \normal(10, 0.5);
b \sim \tabla((10,0.5),(15,0.3),(20,0.2));
c \sim \uniforme(-20,30);

x = a + b - c;

\simulaciones(1000000);
\resultados(promedio,minimo,maximo);