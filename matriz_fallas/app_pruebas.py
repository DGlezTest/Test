import streamlit as st
import pandas as pd
import os
import datetime

st.set_page_config(page_title="Reportes de bugs", layout="wide")
st.title("Bug Matrix Orchestrator")

# Archivos de persistencia de datos
archivo_csv = "matriz_bugs_mobig.csv"
archivo_proyectos = "proyectos_lista.csv"
carpeta_evidencias = "evidencias"

if not os.path.exists(carpeta_evidencias):
    os.makedirs(carpeta_evidencias)

# --- CARGAR O INICIALIZAR LISTA DE PROYECTOS DINÁMICOS ---
if os.path.exists(archivo_proyectos):
    df_proy_base = pd.read_csv(archivo_proyectos)
    lista_proyectos = df_proy_base["Proyecto"].dropna().unique().tolist()
else:
    lista_proyectos = ["Aeris", "Ember"]
    pd.DataFrame({"Proyecto": lista_proyectos}).to_csv(archivo_proyectos, index=False)

# --- GESTOR DE MODAL FLOTANTE PARA EVIDENCIA ---
# Usamos session_state para levantar un modal limpio en pantalla si se requiere inspección profunda
if "ver_evidencia_modal" not in st.session_state:
    st.session_state.ver_evidencia_modal = None

@st.dialog("👁️ Inspección de Evidencia")
def mostrar_modal_evidencia(ruta):
    if os.path.exists(str(ruta)):
        st.image(str(ruta), use_container_width=True)
        with open(str(ruta), "rb") as file:
            st.download_button(
                label="📥 Descargar Archivo",
                data=file,
                file_name=os.path.basename(ruta),
                mime="image/png" if str(ruta).endswith("png") else "image/jpeg",
                use_container_width=True
            )
    else:
        st.error("El archivo de evidencia ya no existe en el servidor.")

if st.session_state.ver_evidencia_modal:
    mostrar_modal_evidencia(st.session_state.ver_evidencia_modal)
    st.session_state.ver_evidencia_modal = None # Resetear tras cerrar

# --- SISTEMA DE PESTAÑAS PRINCIPALES ---
tab_registro, tab_proyectos, tab_admin_proy = st.tabs([
    "📋 Registrar Nuevo Bug", 
    "🗂️ Proyectos de Matrices", 
    "📁 Administrar Proyectos"
])

# =========================================================================
# PESTAÑA PRINCIPAL 1: FORMULARIO DE CAPTURA
# =========================================================================
with tab_registro:
    st.subheader("Captura de Incidencias")
    
    if "llave_formulario" not in st.session_state:
        st.session_state.llave_formulario = 0

    if "tabla_pasos" not in st.session_state:
        st.session_state.tabla_pasos = pd.DataFrame([
            {"Nº": 1, "Descripción": ""},
            {"Nº": 2, "Descripción": ""},
            {"Nº": 3, "Descripción": ""},
            {"Nº": 4, "Descripción": ""},
        ])

    with st.container():
        col1, col2 = st.columns(2)

        with col1:
            proyecto = st.selectbox("Proyecto / App", lista_proyectos, key=f"proy_{st.session_state.llave_formulario}")
            
            dispositivo = "N/A"
            if proyecto == "Aeris":
                dispositivo = st.selectbox(
                    "Dispositivo", 
                    ["Seleccionar...", "rut241", "rut x09", "raspberry pi", "peplink"],
                    key=f"disp_{st.session_state.llave_formulario}"
                )
            
            modulo = st.text_input("Módulo", placeholder="Ej. Splash / Inicio de la app", key=f"mod_{st.session_state.llave_formulario}")
            entorno = st.selectbox("Entorno", ["iOS", "Android", "Navegador Web", "Otro"], key=f"ent_{st.session_state.llave_formulario}")
            severidad = st.selectbox("Severidad", ["Seleccionar...", "Crítica", "Alta", "Media", "Baja"], key=f"sev_{st.session_state.llave_formulario}")
            
        with col2:
            titulo = st.text_input("Título del Bug (Qué, Dónde, Cuándo)", key=f"tit_{st.session_state.llave_formulario}")
            pantalla = st.text_input("Pantalla o URL del error", key=f"pan_{st.session_state.llave_formulario}")
            
            archivo_imagen = st.file_uploader(
                "Cargar Captura de Pantalla / Evidencia", 
                type=["png", "jpg", "jpeg"],
                help="Arrastra o selecciona la imagen del error (PNG, JPG)",
                key=f"file_{st.session_state.llave_formulario}"
            )
            
            if archivo_imagen is not None:
                st.markdown("###### 👁️ Vista previa de la evidencia:")
                st.image(archivo_imagen, caption="Captura cargada para el reporte", use_container_width=True)

        st.markdown("##### Pasos para Reproducir el Bug")
        st.caption("Escribe tus pasos. Las filas vacías se ignorarán automáticamente al guardar.")

        pasos_editados = st.data_editor(
            st.session_state.tabla_pasos,
            column_config={
                "Nº": st.column_config.NumberColumn("Nº", width=40, disabled=True, format="%d"),
                "Descripción": st.column_config.TextColumn("Acción / Instrucción del paso", required=True)
            },
            hide_index=True,
            num_rows="dynamic", 
            use_container_width=True,
            key=f"editor_pasos_{st.session_state.llave_formulario}"
        )

        col_res1, col_res2 = st.columns(2)
        with col_res1:
            resultado_actual = st.text_area("Resultado Actual", placeholder="La pantalla se congela y...", key=f"act_{st.session_state.llave_formulario}")
        with col_res2:
            resultado_esperado = st.text_area("Resultado Esperado", placeholder="Debería mostrar la animación de carga...", key=f"esp_{st.session_state.llave_formulario}")

        submitted = st.button("Guardar en Excel (CSV)", type="primary")

        if submitted:
            if severidad == "Seleccionar..." or not titulo:
                st.error("Por favor llena la Severidad y el Título del bug.")
            elif proyecto == "Aeris" and dispositivo == "Seleccionar...":
                st.error("Por favor selecciona un Dispositivo para el proyecto Aeris.")
            else:
                lista_pasos_texto = []
                contador = 1
                for index, row in pasos_editados.iterrows():
                    desc = str(row["Descripción"]).strip() if pd.notnull(row["Descripción"]) else ""
                    if desc and desc != "None" and desc != "nan" and desc != "":
                        lista_pasos_texto.append(f"{contador}. {desc}")
                        contador += 1
                
                pasos_formateados = "\n".join(lista_pasos_texto) if lista_pasos_texto else "No se especificaron pasos."

                ruta_evidencia_guardada = "Sin evidencia"
                if archivo_imagen is not None:
                    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    nombre_archivo = f"bug_{timestamp}_{archivo_imagen.name}"
                    ruta_completa = os.path.join(carpeta_evidencias, nombre_archivo)
                    
                    with open(ruta_completa, "wb") as f:
                        f.write(archivo_imagen.getbuffer())
                    ruta_evidencia_guardada = ruta_completa
                    
                nuevo_bug = {
                    "Proyecto": proyecto,
                    "Dispositivo": dispositivo,
                    "Módulo": modulo,
                    "Severidad": severidad,
                    "Título": titulo,
                    "Pantalla/URL": pantalla,
                    "Pasos": pasos_formateados,
                    "Resultado Actual": resultado_actual,
                    "Resultado Esperado": resultado_esperado,
                    "Entorno": entorno,
                    "Evidencia": ruta_evidencia_guardada,
                    "Estatus": "Activo"
                }
                
                df_nuevo = pd.DataFrame([nuevo_bug])
                
                if os.path.exists(archivo_csv):
                    df_existente = pd.read_csv(archivo_csv)
                    if "Dispositivo" not in df_existente.columns:
                        df_existente["Dispositivo"] = "N/A"
                    df_final = pd.concat([df_existente, df_nuevo], ignore_index=True)
                else:
                    df_final = df_nuevo
                    
                df_final.dropna(subset=["Título"], inplace=True)
                df_final = df_final[df_final["Título"].str.strip() != ""]
                df_final.to_csv(archivo_csv, index=False)
                
                if "tabla_pasos" in st.session_state:
                    del st.session_state.tabla_pasos
                st.session_state.llave_formulario += 1 
                
                st.success("¡Bug guardado exitosamente!")
                st.rerun()

# =========================================================================
# PESTAÑA PRINCIPAL 2: MATRICES DINÁMICAS E INSPECCIÓN FLOTANTE
# =========================================================================
with tab_proyectos:
    if os.path.exists(archivo_csv):
        df_base = pd.read_csv(archivo_csv)
        df_base.dropna(subset=["Título"], inplace=True)
        if "Dispositivo" not in df_base.columns:
            df_base["Dispositivo"] = "N/A"

        def mapear_estilo_estatus(val):
            if val == "Cerrado":
                return "color: #2fb155; font-weight: bold;"
            elif val == "Pendiente":
                return "color: #e09b19; font-weight: bold;"
            return "color: #1f77b4; font-weight: bold;"

        st.markdown("### Control de Matrices por Proyecto")
        st.caption("Modifica datos directo en la tabla. Para revisar una imagen rápido, usa el menú interactivo inferior de la tabla.")

        lista_iconos_pestañas = [f"📂 {p}" for p in lista_proyectos]
        subtabs_dinamicas = st.tabs(lista_iconos_pestañas)

        for i, proy_nombre in enumerate(lista_proyectos):
            with subtabs_dinamicas[i]:
                st.markdown(f"##### Matriz de Vulnerabilidades - {proy_nombre.upper()}")
                
                df_filtrado = df_base[df_base["Proyecto"] == proy_nombre].reset_index(drop=True)
                df_estilizado = df_filtrado.style.map(mapear_estilo_estatus, subset=["Estatus"])

                opciones_disp = ["rut241", "rut x09", "raspberry pi", "peplink"] if proy_nombre == "Aeris" else ["N/A"]

                # Renderizado del editor
                datos_editados = st.data_editor(
                    df_estilizado,
                    column_config={
                        "Pantalla/URL": st.column_config.LinkColumn("Pantalla/URL"),
                        "Proyecto": st.column_config.SelectboxColumn("Proyecto", options=[proy_nombre], required=True),
                        "Dispositivo": st.column_config.SelectboxColumn("Dispositivo", options=opciones_disp, required=True),
                        "Estatus": st.column_config.SelectboxColumn("Estatus", options=["Activo", "Pendiente", "Cerrado"], required=True),
                        # Mantenemos texto simple en el editor para evitar que rompa al editar filas libres
                        "Evidencia": st.column_config.TextColumn("Ruta Evidencia En Disco", disabled=True),
                        "Pasos": st.column_config.TextColumn("Pasos", width="medium")
                    },
                    hide_index=True,
                    num_rows="dynamic",
                    use_container_width=True,
                    key=f"editor_dinamico_{proy_nombre}"
                )
                
                # --- NUEVA BARRA DE ACCIÓN DIRECTA (REEMPLAZA AL SELECTBOX ANTERIOR) ---
                df_con_evidencia = df_filtrado[df_filtrado["Evidencia"] != "Sin evidencia"]
                
                if not df_con_evidencia.empty:
                    st.markdown("🔹 **Acceso Rápido a Evidencias de la tabla:**")
                    # Creamos columnas horizontales dinámicas (tipo botonera compacta) para no ocupar espacio vertical
                    lista_bugs_validos = df_con_evidencia["Título"].tolist()
                    
                    col_sel, col_btn = st.columns([3, 1])
                    with col_sel:
                        bug_a_ver = st.selectbox(
                            "Elegir bug activo:", 
                            options=lista_bugs_validos, 
                            key=f"sb_run_{proy_nombre}",
                            label_visibility="collapsed"
                        )
                    with col_btn:
                        if st.button("👁️ Lanzar Evidencia", key=f"btn_launch_{proy_nombre}", use_container_width=True):
                            # Buscamos la fila exacta que coincide con el título seleccionado
                            fila_img = df_con_evidencia[df_con_evidencia["Título"] == bug_a_ver].iloc[0]
                            st.session_state.ver_evidencia_modal = fila_img["Evidencia"]
                            st.rerun()
                else:
                    st.caption("No hay evidencias con archivos cargados en este proyecto.")

                st.markdown("---")
                
                # Botón de guardado
                if st.button(f"💾 Guardar Cambios en {proy_nombre}", key=f"btn_save_{proy_nombre}"):
                    df_resto_intacto = df_base[df_base["Proyecto"] != proy_nombre]
                    
                    df_editado_limpio = pd.DataFrame(datos_editados)
                    df_editado_limpio["Proyecto"] = proy_nombre
                    
                    df_final_guardar = pd.concat([df_resto_intacto, df_editado_limpio], ignore_index=True)
                    df_final_guardar.dropna(subset=["Título"], inplace=True)
                    df_final_guardar = df_final_guardar[df_final_guardar["Título"].str.strip() != ""]
                    
                    df_final_guardar.to_csv(archivo_csv, index=False)
                    st.success(f"¡Matriz de {proy_nombre} actualizada con éxito!")
                    st.rerun()
    else:
        st.info("No se ha detectado ninguna matriz de datos activa. Registra un bug para inicializar el archivo CSV.")

# =========================================================================
# NUEVA PESTAÑA PRINCIPAL 3: GESTIÓN Y ALTA DE NUEVOS PROYECTOS
# =========================================================================
with tab_admin_proy:
    st.subheader("Configuración del Ecosistema")
    st.markdown("##### Registrar Nuevo Proyecto")
    
    with st.form("form_alta_proyecto", clear_on_submit=True):
        nuevo_proyecto_input = st.text_input("Nombre del Proyecto / Aplicación", placeholder="Ej. Pegasus, Hydra, Ometra-App")
        btn_alta = st.form_submit_button("Añadir Proyecto")
        
        if btn_alta:
            nuevo_nombre_limpio = nuevo_proyecto_input.strip()
            if not nuevo_nombre_limpio:
                st.error("Por favor, ingresa un nombre válido.")
            elif nuevo_nombre_limpio in lista_proyectos:
                st.error("Este proyecto ya se encuentra registrado.")
            else:
                lista_proyectos.append(nuevo_nombre_limpio)
                df_nuevos_proy = pd.DataFrame({"Proyecto": lista_proyectos})
                df_nuevos_proy.to_csv(archivo_proyectos, index=False)
                
                st.success(f"¡Proyecto '{nuevo_nombre_limpio}' incorporado exitosamente!")
                st.rerun()
                
    st.markdown("---")
    st.markdown("##### Catálogo Actual de Proyectos")
    df_mostrar_proy = pd.DataFrame({"Proyectos Activos": lista_proyectos})
    st.dataframe(df_mostrar_proy, use_container_width=True, hide_index=True)