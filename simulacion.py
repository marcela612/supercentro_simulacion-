"""
SIMULACIÓN DE SISTEMA DE PAGOS - CENTRO COMERCIAL SUPERMERCADO
Módulo 4 - Actividad Didáctica 2
Modelo M/M/1 con 3 cajeros independientes
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from collections import defaultdict
import warnings
import os

warnings.filterwarnings('ignore')

# Crear carpetas si no existen
os.makedirs('graficas', exist_ok=True)
os.makedirs('resultados', exist_ok=True)

# Configurar matplotlib
plt.rcParams['figure.dpi'] = 100
plt.rcParams['figure.figsize'] = (12, 6)

# ==================================================
# 1. PARÁMETROS DEL MODELO
# ==================================================

tipos_usuario = {
    'Rapido':   {'prob': 0.25, 'media_servicio_min': 1.0},
    'Normal':   {'prob': 0.20, 'media_servicio_min': 3.0},
    'Lento':    {'prob': 0.30, 'media_servicio_min': 5.0},
    'Muy Lento':{'prob': 0.25, 'media_servicio_min': 7.0}
}

LAMBDA_LLEGADAS_POR_MINUTO = 1.8
NUM_CAJEROS = 3
TIEMPO_SIMULACION_MINUTOS = 500
VENTANA_PROMEDIO_MOVIL = 50
TOLERANCIA_ESTABILIZACION = 0.05

# Comparación de escenarios con más cajeros
UMBRAL_ESPERA_MIN = 2
MAX_CAJEROS = 18
REPETICIONES = 300

np.random.seed(42)

print(f"\n{'='*60}")
print("SIMULACIÓN DE SISTEMA DE PAGOS - SUPERMERCADO")
print(f"{'='*60}")
print(f"Tasa de llegadas: {LAMBDA_LLEGADAS_POR_MINUTO} clientes/minuto")
print(f"Número de cajeros: {NUM_CAJEROS}")
print(f"Tiempo de simulación: {TIEMPO_SIMULACION_MINUTOS} minutos")

# ==================================================
# 2. CLASE CAJERO M/M/1
# ==================================================

class CajeroMM1:
    def __init__(self, id_cajero):
        self.id = id_cajero
        self.tiempo_libre = 0.0
        self.clientes_atendidos = []
    
    def llegada_cliente(self, tiempo_llegada, tipo_usuario, media_servicio):
        tiempo_servicio = np.random.exponential(media_servicio)
        tiempo_inicio_servicio = max(tiempo_llegada, self.tiempo_libre)
        espera_cola = tiempo_inicio_servicio - tiempo_llegada
        
        self.clientes_atendidos.append({
            'llegada': tiempo_llegada,
            'inicio': tiempo_inicio_servicio,
            'fin': tiempo_inicio_servicio + tiempo_servicio,
            'servicio': tiempo_servicio,
            'espera_cola': espera_cola,
            'tipo': tipo_usuario,
            'id_cliente': len(self.clientes_atendidos)
        })
        
        self.tiempo_libre = tiempo_inicio_servicio + tiempo_servicio
        return tiempo_servicio, espera_cola
    
    def obtener_tiempos_espera(self):
        return [c['espera_cola'] for c in self.clientes_atendidos]
    
    def obtener_tiempos_servicio(self):
        return [c['servicio'] for c in self.clientes_atendidos]

# ==================================================
# 3. FUNCIONES AUXILIARES
# ==================================================

def generar_llegadas_poisson(tasa_por_minuto, tiempo_total_minutos):
    tasa_por_segundo = tasa_por_minuto / 60.0
    tiempos_llegada = []
    tiempo_actual = 0.0
    
    while tiempo_actual < tiempo_total_minutos * 60:
        intervalo = np.random.exponential(1.0 / tasa_por_segundo)
        tiempo_actual += intervalo
        if tiempo_actual < tiempo_total_minutos * 60:
            tiempos_llegada.append(tiempo_actual / 60.0)
    
    return tiempos_llegada

def asignar_tipo_usuario():
    r = np.random.random()
    acumulado = 0
    for tipo, datos in tipos_usuario.items():
        acumulado += datos['prob']
        if r <= acumulado:
            return tipo, datos['media_servicio_min']
    return 'Normal', 3.0

def detectar_punto_estable(tiempos_espera, ventana=50, tolerancia=0.05):
    if len(tiempos_espera) < ventana * 2:
        return len(tiempos_espera) // 2
    
    promedios_moviles = []
    for i in range(ventana, len(tiempos_espera)):
        prom = np.mean(tiempos_espera[i-ventana:i])
        promedios_moviles.append(prom)
    
    estabilizado = 0
    for i in range(1, len(promedios_moviles)):
        cambio_relativo = abs(promedios_moviles[i] - promedios_moviles[i-1]) / (promedios_moviles[i-1] + 1e-6)
        if cambio_relativo < tolerancia:
            estabilizado = i + ventana
            break
    
    if estabilizado == 0:
        estabilizado = int(len(tiempos_espera) * 0.7)
    
    return estabilizado

def ejecutar_simulacion():
    tiempos_llegada = generar_llegadas_poisson(LAMBDA_LLEGADAS_POR_MINUTO, TIEMPO_SIMULACION_MINUTOS)
    cajeros = [CajeroMM1(i) for i in range(NUM_CAJEROS)]
    
    idx_cajero = 0
    for t_llegada in tiempos_llegada:
        tipo, media_servicio = asignar_tipo_usuario()
        cajero = cajeros[idx_cajero % NUM_CAJEROS]
        cajero.llegada_cliente(t_llegada, tipo, media_servicio)
        idx_cajero += 1
    
    return cajeros, tiempos_llegada

def evaluar_filas_separadas():
    """Carga de cada cajero si se separan las filas por tipo de usuario.

    La carga es llegadas por minuto x minutos de atención. Si es 1 o más,
    llega más trabajo del que el cajero puede atender y la fila no deja de crecer.
    """
    filas = {
        'Exprés': ['Rapido'],
        'Normal': ['Normal'],
        'Lento': ['Lento', 'Muy Lento'],
    }
    datos = []
    for nombre, tipos in filas.items():
        carga = LAMBDA_LLEGADAS_POR_MINUTO * sum(
            tipos_usuario[t]['prob'] * tipos_usuario[t]['media_servicio_min'] for t in tipos)
        datos.append({'Cajero': nombre, 'Carga': round(carga, 2), 'Estable': 'SI' if carga < 1 else 'NO'})
    return pd.DataFrame(datos)

def simular_espera_promedio(num_cajeros, rng):
    """Espera promedio de una corrida, con las mismas reglas de ejecutar_simulacion."""
    probs = [d['prob'] for d in tipos_usuario.values()]
    medias = np.array([d['media_servicio_min'] for d in tipos_usuario.values()])

    n = rng.poisson(LAMBDA_LLEGADAS_POR_MINUTO * TIEMPO_SIMULACION_MINUTOS)
    llegadas = np.sort(rng.uniform(0, TIEMPO_SIMULACION_MINUTOS, n))
    servicios = rng.exponential(medias[rng.choice(len(medias), size=n, p=probs)])

    libre = [0.0] * num_cajeros
    espera_total = 0.0
    for i, (llegada, servicio) in enumerate(zip(llegadas.tolist(), servicios.tolist())):
        cajero = i % num_cajeros
        inicio = max(llegada, libre[cajero])
        espera_total += inicio - llegada
        libre[cajero] = inicio + servicio
    return espera_total / n

def evaluar_escenarios():
    """Espera promedio para cada cantidad de cajeros, sobre varias corridas."""
    media_servicio = sum(d['prob'] * d['media_servicio_min'] for d in tipos_usuario.values())
    datos = []
    for num in range(NUM_CAJEROS, MAX_CAJEROS + 1):
        # Generador propio: no altera los resultados de la simulación principal
        rng = np.random.default_rng(42)
        espera = np.mean([simular_espera_promedio(num, rng) for _ in range(REPETICIONES)])
        datos.append({
            'Cajeros': num,
            'Carga_por_cajero': round(LAMBDA_LLEGADAS_POR_MINUTO * media_servicio / num, 2),
            'Espera_promedio_min': round(espera, 2),
            'Cumple_objetivo': 'SI' if espera <= UMBRAL_ESPERA_MIN else 'NO',
        })
    return pd.DataFrame(datos)

# ==================================================
# 4. FUNCIONES DE GRÁFICAS
# ==================================================

def graficar_proceso_vv():
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis('off')
    ax.set_title("PROCESO DE VERIFICACIÓN, CALIBRACIÓN Y VALIDACIÓN (V&V)", 
                 fontsize=14, fontweight='bold', pad=20)
    
    pasos = [
        (1, 8.5, "1. DEFINICIÓN\n• 3 cajeros M/M/1\n• 4 tipos de usuarios"),
        (5, 8.5, "2. IMPLEMENTACIÓN\n• Generador Poisson\n• Asignación probabilística"),
        (9, 8.5, "3. VERIFICACIÓN\n• Pruebas unitarias\n• Suma probabilidades = 1"),
        (1, 5, "4. CALIBRACIÓN\n• Ajuste de parámetros\n• Ventana promedio móvil"),
        (5, 5, "5. VALIDACIÓN\n• Comparación teoría M/M/1\n• Verificación tendencias"),
        (9, 5, "6. EXPERIMENTACIÓN\n• Eliminación transitorio\n• Cálculo métricas"),
        (5, 1.5, "7. ANÁLISIS Y DECISIÓN\n• Evaluación resultados\n• Propuesta mejora")
    ]
    
    for x, y, texto in pasos:
        rect = plt.Rectangle((x-1.8, y-0.8), 3.6, 1.6, 
                            fill=True, edgecolor='navy', facecolor='lightblue', 
                            linewidth=2, alpha=0.9)
        ax.add_patch(rect)
        ax.text(x, y, texto, ha='center', va='center', fontsize=9, fontweight='bold')
    
    for x1, x2, y in [(2.8, 3.2, 8.5), (6.8, 7.2, 8.5), 
                      (2.8, 3.2, 5), (6.8, 7.2, 5)]:
        ax.annotate("", xy=(x2, y), xytext=(x1, y), 
                   arrowprops=dict(arrowstyle="->", color='red', lw=2))
    
    ax.annotate("", xy=(5, 6.3), xytext=(5, 7.7), 
               arrowprops=dict(arrowstyle="->", color='red', lw=2))
    ax.annotate("", xy=(5, 3.3), xytext=(5, 4.7), 
               arrowprops=dict(arrowstyle="->", color='red', lw=2))
    
    plt.tight_layout()
    return fig

def graficar_eliminacion_transitorio(cajeros, warmup_corte):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    cajero_ejemplo = max(cajeros, key=lambda c: len(c.clientes_atendidos))
    tiempos_espera = cajero_ejemplo.obtener_tiempos_espera()
    indices = list(range(len(tiempos_espera)))
    
    axes[0].plot(indices, tiempos_espera, 'b.', markersize=2, alpha=0.4)
    axes[0].axvline(x=warmup_corte, color='red', linestyle='--', linewidth=2, 
                   label=f'Punto de corte (cliente {warmup_corte})')
    axes[0].set_xlabel('Número de cliente atendido')
    axes[0].set_ylabel('Tiempo de espera en cola (minutos)')
    axes[0].set_title('ANTES de eliminar el estado transitorio')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    tiempos_post = tiempos_espera[warmup_corte:]
    indices_post = list(range(warmup_corte, len(tiempos_espera)))
    axes[1].plot(indices_post, tiempos_post, 'g.', markersize=2, alpha=0.6)
    axes[1].set_xlabel('Número de cliente atendido')
    axes[1].set_ylabel('Tiempo de espera en cola (minutos)')
    axes[1].set_title('DESPUÉS de eliminar el estado transitorio')
    axes[1].grid(True, alpha=0.3)
    
    plt.suptitle('ELIMINACIÓN DEL ESTADO TRANSITORIO - TÉCNICA DEL PROMEDIO MÓVIL', 
                fontsize=14, fontweight='bold')
    plt.tight_layout()
    return fig

def graficar_comparacion_cajeros(cajeros, warmup_corte):
    fig, ax = plt.subplots(figsize=(10, 6))
    
    cajero_ids = []
    tiempos_promedio = []
    colores = []
    
    for c in cajeros:
        datos_post = c.clientes_atendidos[warmup_corte:]
        if datos_post:
            tiempo_prom = np.mean([d['servicio'] for d in datos_post])
            cajero_ids.append(f'Cajero {c.id}')
            tiempos_promedio.append(tiempo_prom)
            colores.append('red' if tiempo_prom == max(tiempos_promedio) else 
                          'green' if tiempo_prom == min(tiempos_promedio) else 'steelblue')
    
    bars = ax.bar(cajero_ids, tiempos_promedio, color=colores, edgecolor='black', linewidth=1.5)
    ax.set_ylabel('Tiempo promedio de atención (minutos)', fontsize=12)
    ax.set_xlabel('Cajero', fontsize=12)
    ax.set_title('A. Comparación de tiempos promedio de atención por cajero', fontsize=13, fontweight='bold')
    
    for bar, valor in zip(bars, tiempos_promedio):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
               f'{valor:.3f} min', ha='center', va='bottom', fontweight='bold')
    
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    return fig

def graficar_escenarios(df):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df['Cajeros'], df['Espera_promedio_min'], marker='o', color='steelblue', linewidth=2)
    ax.axhline(UMBRAL_ESPERA_MIN, color='green', linestyle='--', label=f'Objetivo: {UMBRAL_ESPERA_MIN} min')
    ax.set_yscale('log')
    ax.set_xticks(df['Cajeros'])
    ax.set_xlabel('Número de cajeros')
    ax.set_ylabel('Espera promedio (minutos, escala logarítmica)')
    ax.set_title('D. Espera promedio según el número de cajeros', fontsize=13, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig

def graficar_distribucion_usuarios(cajeros, warmup_corte):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    conteo_tipos = defaultdict(int)
    for c in cajeros:
        datos_post = c.clientes_atendidos[warmup_corte:]
        for d in datos_post:
            conteo_tipos[d['tipo']] += 1
    
    total = sum(conteo_tipos.values())
    tipos = list(conteo_tipos.keys())
    cantidades = [conteo_tipos[t] for t in tipos]
    colores_tipos = ['lightgreen', 'lightblue', 'orange', 'salmon']
    
    bars = ax1.bar(tipos, cantidades, color=colores_tipos, edgecolor='black', linewidth=1.5)
    ax1.set_xlabel('Tipo de usuario')
    ax1.set_ylabel('Cantidad de usuarios atendidos')
    ax1.set_title('B. Distribución de usuarios por tipo', fontsize=12, fontweight='bold')
    
    for bar, cantidad in zip(bars, cantidades):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                f'{cantidad}\n({cantidad/total*100:.1f}%)', ha='center', va='bottom', fontweight='bold')
    
    ax2.pie(cantidades, labels=tipos, autopct='%1.1f%%', startangle=90,
           colors=colores_tipos, explode=[0.02, 0.02, 0.02, 0.02])
    ax2.set_title('Proporción de usuarios por tipo', fontsize=12, fontweight='bold')
    
    plt.suptitle(f'Total de usuarios analizados: {total} (post-warmup)', fontsize=11)
    plt.tight_layout()
    return fig

# ==================================================
# 5. FUNCIÓN PRINCIPAL
# ==================================================

def main():
    print("\n" + "="*60)
    print("EJECUTANDO SIMULACIÓN...")
    print("="*60)
    
    cajeros, todas_llegadas = ejecutar_simulacion()
    
    # Detectar warmup
    puntos_corte = []
    for c in cajeros:
        tiempos_espera = c.obtener_tiempos_espera()
        if len(tiempos_espera) > 0:
            punto = detectar_punto_estable(tiempos_espera, VENTANA_PROMEDIO_MOVIL, TOLERANCIA_ESTABILIZACION)
            puntos_corte.append(punto)
    
    warmup_corte = max(puntos_corte) if puntos_corte else 0
    print(f"\nPunto de corte del estado transitorio: cliente N° {warmup_corte}")
    
    # ==================================================
    # A. Estadísticas por cajero
    # ==================================================
    print("\n" + "="*60)
    print("A. ESTADÍSTICAS POR CAJERO (Post-eliminación)")
    print("="*60)
    
    tiempos_promedio_atencion = []
    datos_cajeros = []
    
    for c in cajeros:
        datos_post = c.clientes_atendidos[warmup_corte:]
        if datos_post:
            prom_atencion = np.mean([d['servicio'] for d in datos_post])
            prom_espera = np.mean([d['espera_cola'] for d in datos_post])
            tiempos_promedio_atencion.append(prom_atencion)
            
            datos_cajeros.append({
                'Cajero': c.id,
                'Clientes_Atendidos': len(datos_post),
                'Tiempo_Promedio_Atencion_min': round(prom_atencion, 3),
                'Tiempo_Promedio_Espera_min': round(prom_espera, 3),
                'Tiempo_Total_Ocupado_min': round(sum([d['servicio'] for d in datos_post]), 1)
            })
            
            print(f"\nCajero {c.id}:")
            print(f"  • Clientes: {len(datos_post)}")
            print(f"  • Atención promedio: {prom_atencion:.3f} min")
            print(f"  • Espera promedio: {prom_espera:.3f} min")
    
    # Guardar CSV de cajeros
    df_cajeros = pd.DataFrame(datos_cajeros)
    df_cajeros.to_csv('resultados/estadisticas_cajeros.csv', index=False)
    print("\n✅ Guardado: resultados/estadisticas_cajeros.csv")
    
    idx_min = np.argmin(tiempos_promedio_atencion)
    idx_max = np.argmax(tiempos_promedio_atencion)
    print("\n" + "-"*40)
    print(f"✓ MENOR tiempo: Cajero {idx_min} ({tiempos_promedio_atencion[idx_min]:.3f} min)")
    print(f"⚠ MAYOR tiempo: Cajero {idx_max} ({tiempos_promedio_atencion[idx_max]:.3f} min)")
    
    # ==================================================
    # B. Distribución de usuarios (CORREGIDO)
    # ==================================================
    print("\n" + "="*60)
    print("B. DISTRIBUCIÓN DE USUARIOS")
    print("="*60)
    
    # Calcular conteo de tipos
    conteo_tipos = defaultdict(int)
    for c in cajeros:
        datos_post = c.clientes_atendidos[warmup_corte:]
        for d in datos_post:
            conteo_tipos[d['tipo']] += 1
    
    total_post = sum(conteo_tipos.values())
    print(f"\nTotal clientes post-warmup: {total_post}")
    print("\nTipo       Observado   Teórico")
    print("-" * 35)
    
    datos_distribucion = []
    for tipo in tipos_usuario.keys():
        obs = conteo_tipos[tipo] / total_post if total_post > 0 else 0
        teorico = tipos_usuario[tipo]['prob']
        print(f"{tipo:<10} {obs:>8.1%}   {teorico:>8.1%}")
        
        datos_distribucion.append({
            'Tipo_Usuario': tipo,
            'Observado': f"{obs:.1%}",
            'Observado_Num': round(obs, 4),
            'Teorico': f"{teorico:.1%}",
            'Teorico_Num': teorico
        })
    
    # Guardar CSV de distribución
    df_distribucion = pd.DataFrame(datos_distribucion)
    df_distribucion.to_csv('resultados/distribucion_usuarios.csv', index=False)
    print("\n✅ Guardado: resultados/distribucion_usuarios.csv")
    
    # ==================================================
    # C. Estrategia
    # ==================================================
    print("\n" + "="*60)
    print("C. ESTRATEGIA DE MEJORA")
    print("="*60)
    
    todos_tiempos_espera = []
    for c in cajeros:
        tiempos = c.obtener_tiempos_espera()
        if len(tiempos) > warmup_corte:
            todos_tiempos_espera.extend(tiempos[warmup_corte:])
    
    tiempo_espera_global = np.mean(todos_tiempos_espera) if todos_tiempos_espera else 0
    print(f"\nTiempo de espera promedio: {tiempo_espera_global:.1f} minutos")
    print(f"Umbral de tolerancia: {UMBRAL_ESPERA_MIN} minutos")
    
    if tiempo_espera_global > UMBRAL_ESPERA_MIN:
        print(f"Estado: ❌ INSUFICIENTE (excede por {tiempo_espera_global - UMBRAL_ESPERA_MIN:.1f} min)")
    else:
        print(f"Estado: ✅ SUFICIENTE")
    
    # Guardar resumen
    resumen = {
        'Metrica': [
            'Tasa_llegada_clientes_por_minuto',
            'Total_clientes_generados',
            'Clientes_post_warmup',
            'Punto_corte_warmup',
            'Tiempo_espera_promedio_global_min',
            'Umbral_tolerancia_min',
            'Sistema_suficiente'
        ],
        'Valor': [
            LAMBDA_LLEGADAS_POR_MINUTO,
            len(todas_llegadas),
            total_post,
            warmup_corte,
            round(tiempo_espera_global, 1),
            UMBRAL_ESPERA_MIN,
            'NO' if tiempo_espera_global > UMBRAL_ESPERA_MIN else 'SI'
        ]
    }
    
    df_resumen = pd.DataFrame(resumen)
    df_resumen.to_csv('resultados/resumen_general.csv', index=False)
    print("\n✅ Guardado: resultados/resumen_general.csv")
    
    # Opción 1: separar las filas por tipo de usuario, con los mismos 3 cajeros
    df_filas = evaluar_filas_separadas()
    df_filas.to_csv('resultados/filas_separadas.csv', index=False)
    print("\nOpción 1: separar las filas por tipo de usuario (3 cajeros)")
    print(df_filas.to_string(index=False))
    inestables = df_filas.loc[df_filas['Estable'] == 'NO', 'Cajero'].tolist()
    if inestables:
        print(f"No resuelve el problema: la fila sigue creciendo en {', '.join(inestables)}.")
    
    # Opción 2: abrir más cajeros
    print(f"\nOpción 2: abrir más cajeros ({REPETICIONES} corridas por escenario)")
    df_escenarios = evaluar_escenarios()
    df_escenarios.to_csv('resultados/escenarios_cajeros.csv', index=False)
    print(df_escenarios.to_string(index=False))
    
    estables = df_escenarios[df_escenarios['Carga_por_cajero'] < 1]
    cumplen = df_escenarios[df_escenarios['Cumple_objetivo'] == 'SI']
    if not estables.empty:
        print(f"\nMínimo para que las filas no crezcan sin límite: {estables['Cajeros'].min()} cajeros")
    if not cumplen.empty:
        print(f"Mínimo para cumplir el objetivo de {UMBRAL_ESPERA_MIN} min: {cumplen['Cajeros'].min()} cajeros")
    
    # ==================================================
    # Generar y guardar gráficas
    # ==================================================
    print("\n" + "="*60)
    print("GENERANDO Y GUARDANDO GRÁFICAS...")
    print("="*60)
    
    fig_vv = graficar_proceso_vv()
    fig_vv.savefig('graficas/proceso_vv.png', dpi=150, bbox_inches='tight')
    print("✅ Guardado: graficas/proceso_vv.png")
    
    fig_transitorio = graficar_eliminacion_transitorio(cajeros, warmup_corte)
    fig_transitorio.savefig('graficas/eliminacion_transitorio.png', dpi=150, bbox_inches='tight')
    print("✅ Guardado: graficas/eliminacion_transitorio.png")
    
    fig_comparacion = graficar_comparacion_cajeros(cajeros, warmup_corte)
    fig_comparacion.savefig('graficas/comparacion_cajeros.png', dpi=150, bbox_inches='tight')
    print("✅ Guardado: graficas/comparacion_cajeros.png")
    
    fig_distribucion = graficar_distribucion_usuarios(cajeros, warmup_corte)
    fig_distribucion.savefig('graficas/distribucion_usuarios.png', dpi=150, bbox_inches='tight')
    print("✅ Guardado: graficas/distribucion_usuarios.png")
    
    fig_escenarios = graficar_escenarios(df_escenarios)
    fig_escenarios.savefig('graficas/escenarios_cajeros.png', dpi=150, bbox_inches='tight')
    print("✅ Guardado: graficas/escenarios_cajeros.png")
    
    plt.show()
    
    print("\n" + "="*60)
    print("✅ SIMULACIÓN COMPLETADA EXITOSAMENTE")
    print("="*60)
    print("\n📁 Archivos generados:")
    print("   📂 graficas/")
    print("      🖼️ proceso_vv.png")
    print("      🖼️ eliminacion_transitorio.png")
    print("      🖼️ comparacion_cajeros.png")
    print("      🖼️ distribucion_usuarios.png")
    print("      🖼️ escenarios_cajeros.png")
    print("   📂 resultados/")
    print("      📄 estadisticas_cajeros.csv")
    print("      📄 distribucion_usuarios.csv")
    print("      📄 resumen_general.csv")
    print("      📄 filas_separadas.csv")
    print("      📄 escenarios_cajeros.csv")
    
    return cajeros, warmup_corte


# ==================================================
# 6. EJECUTAR SIMULACIÓN
# ==================================================

if __name__ == "__main__":
    cajeros_resultado, warmup_final = main()
    