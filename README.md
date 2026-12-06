# Simulación de cajeros de pago: centro comercial Supercentro

¿Bastan 3 cajeros por salida para el pago del parqueadero de un centro comercial? Este proyecto lo responde con una simulación de eventos discretos en Python.

**Respuesta:** no. Con 3 cajeros la espera promedio fue de **409,7 minutos**, frente a un objetivo de 2. Hacen falta al menos **8 cajeros** para que las filas no crezcan sin límite y **16** para cumplir el objetivo.

Proyecto académico, Módulo 4, Actividad Didáctica 2. Puedes probar una versión interactiva en [mi portafolio](https://marcela612.github.io/#p-sim).

## El problema

Cada salida tiene 3 cajeros con filas independientes. Llegan 1,8 personas por minuto (108 por hora) y el tiempo de atención depende del tipo de usuario:

| Tipo de usuario | Porcentaje | Atención promedio |
| --- | ---: | ---: |
| Rápido | 25 % | 1 minuto |
| Normal | 20 % | 3 minutos |
| Lento | 30 % | 5 minutos |
| Muy lento | 25 % | 7 minutos |

## El modelo

- Las llegadas siguen un proceso de Poisson.
- El tiempo de atención de cada tipo de usuario es exponencial.
- Cada persona se asigna por turno a un cajero, no cambia de fila y no se retira.
- La corrida principal dura 500 minutos y usa una semilla fija, así que siempre da el mismo resultado.

En promedio, atender a una persona toma 4,1 minutos. La carga de cada cajero es:

```text
ρ = llegadas por minuto × minutos de atención ÷ cajeros = 1,8 × 4,1 ÷ 3 = 2,46
```

Para que una fila sea estable, ρ debe ser menor que 1. Con 2,46 llega más del doble del trabajo que los cajeros pueden atender.

## Resultados con 3 cajeros

| Cajero | Personas atendidas | Atención promedio (min) | Espera promedio (min) |
| --- | ---: | ---: | ---: |
| 0 | 254 | 3,59 | 334,0 |
| 1 | 254 | 3,84 | 422,5 |
| 2 | 253 | 4,38 | 472,9 |

El cajero 0 tuvo el menor tiempo promedio de atención y el cajero 2, el mayor. La proporción simulada de cada tipo de usuario quedó a menos de 2 puntos porcentuales de la teórica.

## Estrategia de mejora

### Opción 1: separar las filas por tipo de usuario

| Cajero | Usuarios | Carga (ρ) | ¿Estable? |
| --- | --- | ---: | --- |
| Exprés | Rápidos | 0,45 | Sí |
| Normal | Normales | 1,08 | No |
| Lento | Lentos y muy lentos | 5,85 | No |

Ayuda a los usuarios rápidos, pero no resuelve el problema: dos de las tres filas siguen creciendo.

### Opción 2: abrir más cajeros

| Cajeros | Carga (ρ) | Espera promedio (min) |
| ---: | ---: | ---: |
| 3 | 2,46 | 366,2 |
| 8 | 0,92 | 19,4 |
| 12 | 0,61 | 4,1 |
| 15 | 0,49 | 2,1 |
| **16** | **0,46** | **1,8** |

![Espera promedio según el número de cajeros](graficas/escenarios_cajeros.png)

Cada escenario promedia 300 corridas de 500 minutos e incluye el arranque del sistema. Por eso, con 3 cajeros da 366,2 y no los 409,7 de la corrida principal, que descarta el arranque.

## Límites del modelo

- El enunciado lo plantea como M/M/1. Al mezclar cuatro tipos de usuario, el tiempo de atención deja de ser exponencial, y con la asignación por turnos las llegadas a cada cajero tampoco son Poisson. Por eso las conclusiones salen de la simulación y no de las fórmulas M/M/1.
- Con 3 cajeros no existe un estado estable. La espera sigue creciendo mientras dure la simulación, así que los 409,7 minutos corresponden a una jornada de 500.

## Cómo ejecutarlo

Necesitas Python 3.9 o superior.

```bash
git clone https://github.com/marcela612/supercentro_simulacion-.git
cd supercentro_simulacion-
pip install -r requirements.txt
python simulacion.py
```

El programa guarda las tablas en `resultados/` y las gráficas en `graficas/`. Al final abre las gráficas en ventanas.

## Autoría

Yuri Marcela Cuervo Quintero, [@marcela612](https://github.com/marcela612)
