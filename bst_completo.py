import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import math
import random
import os

#  CLASE NODO 
class Nodo:
    def __init__(self, palabra, significado):
        self.palabra = palabra
        self.significado = significado
        self.izquierdo = None
        self.derecho = None

# CLASE ÁRBOL 
class Arbol:
    def __init__(self):
        self.raiz = None
    
    # INSERTAR 
    def insertar_palabra(self, palabra, significado):
        nuevo_nodo = Nodo(palabra, significado)
        
        # Si el árbol está vacío
        if self.raiz is None:
            self.raiz = nuevo_nodo
            return
        
        # Buscar dónde insertar
        actual = self.raiz
        while True:
            if palabra < actual.palabra:
                # Ir a la izquierda
                if actual.izquierdo is None:
                    actual.izquierdo = nuevo_nodo
                    break
                else:
                    actual = actual.izquierdo
            elif palabra > actual.palabra:
                # Ir a la derecha
                if actual.derecho is None:
                    actual.derecho = nuevo_nodo
                    break
                else:
                    actual = actual.derecho
            else:
                # Palabra ya existe, actualizar significado
                actual.significado = significado
                break
    
    # CONTAR nodos
    def contar_nodos(self):
        if self.raiz is None:
            return 0
        
        contador = 0
        pila = [self.raiz]
        
        while pila:
            nodo = pila.pop()
            contador += 1
            
            if nodo.derecho:
                pila.append(nodo.derecho)
            if nodo.izquierdo:
                pila.append(nodo.izquierdo)
        
        return contador

    def obtener_por_niveles(self):
        if self.raiz is None:
            return {}
        
        niveles = {}
        cola = [(self.raiz, 0)]
        
        while cola:
            nodo, nivel = cola.pop(0)
            
            if nivel not in niveles:
                niveles[nivel] = []
            
            niveles[nivel].append(nodo.palabra)
            
            if nodo.izquierdo:
                cola.append((nodo.izquierdo, nivel + 1))
            if nodo.derecho:
                cola.append((nodo.derecho, nivel + 1))
        
        return niveles
    
    # BÚSQUEDA EN PROFUNDIDAD LIMITADA POR ASCII
    def busqueda_profundidad_limitada_ascii(self, palabra_buscada, profundidad_maxima):

        if self.raiz is None:
            return {
                'encontrada': False,
                'mensaje': 'El árbol está vacío'
            }
        
        # Calcular suma ASCII de la palabra buscada
        suma_objetivo = sum(ord(c) for c in palabra_buscada.lower())
        
        # Cola: (nodo, nivel, camino)
        cola = [(self.raiz, 0, [self.raiz.palabra])]
        nodos_visitados = 0
        
        while cola:
            nodo, nivel, camino = cola.pop(0)
            nodos_visitados += 1
            
            # Calcular suma ASCII del nodo actual
            suma_actual = sum(ord(c) for c in nodo.palabra)
            
            # Verificar si es la palabra buscada (suma Y palabra exacta)
            if suma_actual == suma_objetivo and nodo.palabra == palabra_buscada.lower():
                return {
                    'encontrada': True,
                    'palabra': nodo.palabra,
                    'significado': nodo.significado,
                    'nivel': nivel,
                    'camino': camino,
                    'suma_ascii': suma_actual,
                    'nodos_visitados': nodos_visitados
                }
            
            # Si aún no alcanzamos el límite, agregar hijos a la cola
            if nivel < profundidad_maxima:
                if nodo.izquierdo:
                    nuevo_camino = camino + [nodo.izquierdo.palabra]
                    cola.append((nodo.izquierdo, nivel + 1, nuevo_camino))
                
                if nodo.derecho:
                    nuevo_camino = camino + [nodo.derecho.palabra]
                    cola.append((nodo.derecho, nivel + 1, nuevo_camino))
        
        # No se encontró
        return {
            'encontrada': False,
            'mensaje': f'No se encontró "{palabra_buscada}" hasta el nivel {profundidad_maxima}',
            'suma_ascii_buscada': suma_objetivo,
            'nodos_visitados': nodos_visitados
        }


# FUNCIÓN PARA CONSTRUIR ÁRBOL DESDE ARCHIVO 
def construir_arbol_desde_archivo(ruta_archivo, semilla=42):
    arbol = Arbol()
    palabras_insertadas = set()
    
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            lineas = archivo.readlines()
        
        # Lista para guardar las palabras
        palabras_para_insertar = []
        
        for linea in lineas:
            linea = linea.strip()
            
            if not linea:
                continue
            
            if ':' in linea:
                partes = linea.split(':', 1)
                palabra = partes[0].strip().lower()
                significado = partes[1].strip()
                
                # Validar duplicados 
                if palabra not in palabras_insertadas:
                    palabras_para_insertar.append((palabra, significado))
                    palabras_insertadas.add(palabra)

        random.seed(semilla)
        random.shuffle(palabras_para_insertar)
        
        # Ahora sí insertar
        for palabra, significado in palabras_para_insertar:
            arbol.insertar_palabra(palabra, significado)
        
        return arbol
    
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return None

# CREAR GRAFO 
def crear_grafo_networkx(arbol, nivel_maximo=None, camino_destacado=None):
    
    G = nx.DiGraph() # Grafo vacio (lienzo)
    posiciones = {}
    etiquetas = {}
    colores = []
    nodos_procesados = set()
    palabra_a_id = {}  
    
    if arbol.raiz is None:
        return G, posiciones, etiquetas, colores, []
    
    #recorre, agrega nodos y aristas, asignando posiciones, etiquetas y colores y devulve pa dibujar
    def agregar_nodos(nodo, x, y, ancho, nivel_actual):
        if nodo is None:
            return
        
        if nivel_maximo is not None and nivel_actual > nivel_maximo:
            return
        
        node_id = id(nodo)
        
        # Evitar procesar el mismo nodo dos veces
        if node_id in nodos_procesados:
            return
        
        nodos_procesados.add(node_id)
        palabra_a_id[nodo.palabra] = node_id
        
        G.add_node(node_id)
        posiciones[node_id] = (x, -y)
        
        # Solo mostrar la palabra (sin balance)
        etiquetas[node_id] = nodo.palabra
        
        # Color según si está en el camino destacado
        if camino_destacado and nodo.palabra in camino_destacado:
            colores.append('#27ae60')  
        else:
            colores.append('#74c0fc')  
        
        nuevo_ancho = ancho / 2
        
        # Procesar hijo izquierdo
        if nodo.izquierdo:
            hijo_izq_id = id(nodo.izquierdo)
            agregar_nodos(nodo.izquierdo, x - ancho, y + 1, nuevo_ancho, nivel_actual + 1)
            # Solo agregar arista si el hijo fue procesado
            if hijo_izq_id in nodos_procesados:
                G.add_edge(node_id, hijo_izq_id)
        
        # Procesar hijo derecho
        if nodo.derecho:
            hijo_der_id = id(nodo.derecho)
            agregar_nodos(nodo.derecho, x + ancho, y + 1, nuevo_ancho, nivel_actual + 1)
            # Solo agregar arista si el hijo fue procesado
            if hijo_der_id in nodos_procesados:
                G.add_edge(node_id, hijo_der_id)
    
    agregar_nodos(arbol.raiz, 0, 0, 4, 0)
    
    # Crea una lista de aristas que representan el camino buscado en el árbol
    aristas_camino = []
    if camino_destacado and len(camino_destacado) > 1:
        for i in range(len(camino_destacado) - 1):
            palabra_origen = camino_destacado[i]
            palabra_destino = camino_destacado[i + 1]
            
            if palabra_origen in palabra_a_id and palabra_destino in palabra_a_id:
                id_origen = palabra_a_id[palabra_origen]
                id_destino = palabra_a_id[palabra_destino]
                aristas_camino.append((id_origen, id_destino))
    
    return G, posiciones, etiquetas, colores, aristas_camino


# ========== MENÚ POR CONSOLA ==========
def menu_consola(arbol):
    niveles = arbol.obtener_por_niveles()
    max_nivel = max(niveles.keys()) if niveles else 0

    while True:
        print("\n" + "="*50)
        print("       MENÚ PRINCIPAL - BÚSQUEDA EN PROFUNDIDAD LIMITADA")
        print("="*50)
        print("1. Realizar búsqueda")
        print("2. Salir")
        print("="*50)
        
        opcion = input("\nSeleccione una opción (1-2): ").strip()
        
        if opcion == "1":
            print("\n" + "-"*50)
            print("       BÚSQUEDA EN PROFUNDIDAD LIMITADA POR ASCII")
            print("-"*50)
            
            # Bucle para pedir palabra hasta que sea válida
            while True:
                palabra_buscar = input("\nIngrese la palabra a buscar: ").strip()
                if palabra_buscar:
                    break
                print("Error: Debe ingresar una palabra")
            
            print(f"\n El árbol tiene {max_nivel + 1} niveles en total (nivel 0 al {max_nivel})")
            
            # Bucle para pedir nivel válido
            while True:
                try:
                    profundidad = int(input(f"Ingrese la profundidad máxima (0-{max_nivel}): ").strip())
                    if 0 <= profundidad <= max_nivel:
                        break
                    print(f"Error: La profundidad debe estar entre 0 y {max_nivel}")
                except ValueError:
                    print("Error: Debe ingresar un número válido")
            
            print(f"\n Buscando '{palabra_buscar}' hasta nivel {profundidad}...")
            
            resultado = arbol.busqueda_profundidad_limitada_ascii(palabra_buscar, profundidad)
            
            print("\n" + "="*50)
            print("           RESULTADO DE LA BÚSQUEDA")
            print("="*50)
            
            if resultado['encontrada']:
                print(f"\n ¡Palabra encontrada en el nivel {resultado['nivel']}!")
                print(f"\n Estadísticas:")
                print(f"   • Nivel: {resultado['nivel']}")
                print(f"   • Suma ASCII: {resultado['suma_ascii']}")
                print(f"   • Nodos visitados: {resultado['nodos_visitados']}")
                print(f"\n  Camino recorrido:")
                camino_texto = " → ".join(resultado['camino'])
                print(f"   {camino_texto}")
                print(f"\n Significado:")
                print(f"   {resultado['palabra'].capitalize()}: {resultado['significado']}")
                
                # Guardar resultado en session_state para mostrarlo en la interfaz
                st.session_state.resultado_busqueda = resultado
                st.session_state.mostrar_interfaz = True
                
                print("\nRecargando visualización del árbol...")
                st.rerun()
                
            else:
                print(f"\n {resultado['mensaje']}")
                print(f"\n Estadísticas:")
                print(f"   • Nodos visitados: {resultado['nodos_visitados']}")
                print(f"   • Suma ASCII buscada: {resultado.get('suma_ascii_buscada', 'N/A')}")
                
        elif opcion == "2":
            print("\n Chaos")
            print("="*50)
            break
        else:
            print("\n Opción inválida. Por favor seleccione 1 o 2.")


# ========== APLICACIÓN PRINCIPAL ==========
def main():
    st.set_page_config(page_title="Visualizador de Árbol BST", layout="wide")
    
    st.title(" Árbol Binario de Búsqueda (BST)")
    
    # Inicializar estado
    if 'arbol' not in st.session_state:
        # Cargar árbol desde archivo automáticamente
        ruta_archivo = "palabras2.txt"
        
        if os.path.exists(ruta_archivo):
            print(" Cargando árbol desde palabras2.txt...")
            arbol = construir_arbol_desde_archivo(ruta_archivo, semilla=42)
            
            if arbol:
                st.session_state.arbol = arbol
                print(f" Árbol construido correctamente con {arbol.contar_nodos()} palabras")
                
                # Iniciar menú por consola
                menu_consola(arbol)
            else:
                st.error("Error al construir el árbol")
                return
        else:
            st.error(f"No se encontró el archivo '{ruta_archivo}'")
            return
    
    if 'resultado_busqueda' not in st.session_state:
        st.session_state.resultado_busqueda = None
    
    if 'mostrar_interfaz' not in st.session_state:
        st.session_state.mostrar_interfaz = False

    # Si no hay árbol cargado, mostrar mensaje
    if st.session_state.arbol is None:
        st.info(" Esperando carga del árbol...")
        return
    
    arbol = st.session_state.arbol
    total_nodos = arbol.contar_nodos()
    
    st.metric("Total de Palabras", f"{total_nodos:,}")
    
    # Mostrar resultado de búsqueda si existe
    if st.session_state.resultado_busqueda is not None:
        resultado = st.session_state.resultado_busqueda
        
        if resultado['encontrada']:
            st.success(f" ¡Palabra encontrada en el nivel {resultado['nivel']}!")

            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Nivel", resultado['nivel'])
            
            with col2:
                st.metric("Suma ASCII", resultado['suma_ascii'])
            
            with col3:
                st.metric("Nodos visitados", resultado['nodos_visitados'])

            st.markdown("---")
            st.markdown("### Camino recorrido:")
            camino_texto = " → ".join(resultado['camino'])
            st.info(camino_texto)
            
            st.markdown("###  Significado:")
            st.success(f"**{resultado['palabra'].capitalize()}:** {resultado['significado']}")
    
    st.markdown("---")

    # VISUALIZACIÓN DEL ÁRBOL
    st.subheader("Visualización del Árbol BST")

    camino_a_mostrar = None
    if st.session_state.resultado_busqueda and st.session_state.resultado_busqueda.get('encontrada'):
        camino_a_mostrar = st.session_state.resultado_busqueda.get('camino', [])
        st.info(f"ℹ Visualizando {total_nodos} nodos del árbol con el camino destacado en verde")
    else:
        st.info(f"ℹ Visualizando TODOS los {total_nodos} nodos del árbol")
    
    with st.spinner("Generando visualización completa..."):
        G, pos, labels, colors, aristas_camino = crear_grafo_networkx(arbol, nivel_maximo=None, camino_destacado=camino_a_mostrar)
        
        if len(G.nodes()) > 0:

            ancho = max(20, total_nodos / 20)
            alto = max(12, total_nodos / 50)
            
            fig, ax = plt.subplots(figsize=(ancho, alto))

            node_size = max(300, 3000 / math.sqrt(total_nodos))
            font_size = max(4, 10 - math.log10(total_nodos))

            nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, 
                                  edge_color='gray', width=1, 
                                  arrowsize=10, arrowstyle='->')
            
            if aristas_camino:
                nx.draw_networkx_edges(G, pos, ax=ax, 
                                      edgelist=aristas_camino,
                                      edge_color='#e74c3c', 
                                      width=4, 
                                      arrows=True,
                                      arrowsize=15, 
                                      arrowstyle='->')

            nx.draw_networkx_nodes(G, pos, ax=ax, 
                                  node_color=colors, 
                                  node_size=node_size, 
                                  edgecolors='black', 
                                  linewidths=1)
            

            nx.draw_networkx_labels(G, pos, labels, ax=ax, 
                                   font_size=font_size, 
                                   font_weight='bold')
            
            ax.set_title(f"Árbol BST Completo - {total_nodos} nodos", 
                       fontsize=16, fontweight='bold', pad=20)
            ax.axis('off')
            plt.tight_layout()
            
            st.pyplot(fig)
            
            # Leyenda
            if camino_a_mostrar:
                st.success(f"Se visualizaron todos los {len(G.nodes())} nodos con el camino destacado")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown("🔵 **Nodos normales**")
                with col2:
                    st.markdown("🟢 **Nodos del camino**")
                with col3:
                    st.markdown("🔴 **Aristas del camino**")
            else:
                st.success(f"Se visualizaron todos los {len(G.nodes())} nodos correctamente")
        else:
            st.warning("No hay nodos para visualizar")
    
    st.markdown("---")

    # PALABRAS POR NIVEL
    st.subheader(" Palabras Organizadas por Nivel")
    
    niveles = arbol.obtener_por_niveles()
    
    for nivel, palabras in sorted(niveles.items()):
        with st.expander(f"**Nivel {nivel}** - {len(palabras)} palabras", expanded=(nivel < 3)):

            cols = st.columns(5)
            for i, palabra in enumerate(palabras):
                col_idx = i % 5
                cols[col_idx].write(f"• {palabra}")
    


if __name__ == "__main__":
    main()