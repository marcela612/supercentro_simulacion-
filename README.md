#  Simulación del Sistema de Pagos - Centro Comercial Supercentro

> Proyecto académico para el Módulo 4 - Actividad Didáctica 2  
> **Modelo de colas M/M/1 con 3 cajeros independientes**

---

##  Tabla de Contenidos

1. [Descripción del Proyecto](#descripción-del-proyecto)
2. [Problema Planteado](#problema-planteado)
3. [Modelo Matemático](#modelo-matemático)
4. [Metodología](#metodología)
5. [Resultados Obtenidos](#resultados-obtenidos)
6. [Estrategia de Mejora](#estrategia-de-mejora)
7. [Cómo Ejecutar](#cómo-ejecutar)
8. [Estructura del Proyecto](#estructura-del-proyecto)
9. [Conclusiones](#conclusiones)

---

##  Descripción del Proyecto

Este proyecto simula el **sistema de pago de parqueaderos** del centro comercial **Supercentro**, específicamente analizando si los **3 cajeros disponibles por cada salida** son suficientes para atender la demanda actual de usuarios.

El modelo utiliza **simulación de eventos discretos** con colas **M/M/1** (Markovianas), donde:
- **M** = llegadas Markovianas (distribución Poisson)
- **M** = servicio Markoviano (distribución exponencial)
- **1** = un servidor por cola

---

##  Problema Planteado

El centro comercial tiene **3 cajeros por salida** con filas independientes (sin cambio ni deserción). La velocidad de atención varía según el **tipo de usuario**:

| Tipo de Usuario | Porcentaje | Media de Servicio |
|----------------|------------|-------------------|
| Rápido | 25% | 1 minuto |
| Normal | 20% | 3 minutos |
| Lento | 30% | 5 minutos |
| Muy Lento | 25% | 7 minutos |

**Tasa de llegadas:** 1.8 clientes por minuto (108 clientes/hora)

### Preguntas a responder:

- ✅ ¿Con 3 cajeros es suficiente o se necesitan más?
- ✅ ¿Cuál cajero tiene el menor y mayor tiempo promedio de atención?
- ✅ ¿Cuál es la distribución real de usuarios por tipo?
- ✅ ¿Qué estrategia se puede implementar para mejorar el servicio?

---

##  Modelo Matemático

### Teoría de Colas M/M/1

Para un sistema M/M/1 en estado estable:

- **λ (lambda)** = tasa de llegadas (clientes/tiempo)
- **μ (mu)** = tasa de servicio (clientes/tiempo)
- **ρ (rho)** = factor de utilización = λ/μ

**Condición de estabilidad:** ρ < 1 (si ρ ≥ 1, la cola crece infinitamente)

### Parámetros del Modelo

```python
λ = 1.8 clientes/minuto (total)
μ_rápido = 1 cliente/minuto
μ_normal = 0.333 clientes/minuto
μ_lento = 0.2 clientes/minuto
μ_muy_lento = 0.143 clientes/minuto