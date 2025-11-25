from flask import Flask, request, render_template
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

# Configurar el backend de Matplotlib a 'Agg' para evitar problemas de GUI
plt.switch_backend('Agg')

app = Flask(__name__)

# Cargar los datos del CSV
df = pd.read_csv('datos.csv')
df_F = pd.read_csv('datos_F.csv')
df_M = pd.read_csv('datos_M.csv')

# Obtener las categorías y DVP actuales únicos
categorias_unicas = df['Categoria'].unique()
dvp_actuales_unicos = df['DVP actual'].unique()
sexo_actuales = ['Femenino', 'Masculino']
largos_axiales = ['menor', 'normal', 'mayor']

@app.route('/', methods=['GET', 'POST'])
def index():
    # Valores por defecto
    selected_categoria = None
    selected_dvp_actual = None
    selected_sexo = None
    selected_largo_axial = None
    
    if request.method == 'POST':
        # Obtener los datos del formulario
        selected_categoria = request.form['categoria']
        selected_dvp_actual = int(request.form['dvp_actual'])
        selected_sexo = request.form['sexo']
        selected_largo_axial = request.form.get('largo_axial', 'normal')
        
        if selected_largo_axial != 'normal':
             return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, sexo_actuales=sexo_actuales, largos_axiales=largos_axiales,
                                   selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual, selected_sexo=selected_sexo, selected_largo_axial=selected_largo_axial,
                                   mensaje="Datos no disponibles para este largo axial por el momento.")

        # Seleccionar el DataFrame adecuado
        if selected_sexo == 'Femenino':
            current_df = df_F
        elif selected_sexo == 'Masculino':
            current_df = df_M
        else:
            current_df = df

        # Filtrar el DataFrame basado en la categoría y DVP actual
        resultados = current_df[(current_df['Categoria'] == selected_categoria) & (current_df['DVP actual'] == selected_dvp_actual)]
        
        # Si hay resultados, generar el gráfico de barras horizontales
        if not resultados.empty:
            # Ordenar los resultados de mayor a menor probabilidad
            resultados = resultados.sort_values(by='Probabilidad', ascending=True)

            # Datos para el gráfico
            labels = resultados['DVP siguiente'].astype(str)
            sizes = resultados['Probabilidad']

            # Crear el gráfico de barras horizontales
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Definir mapa de colores según severidad (Azulíneo)
            color_map = {
                '0': '#e0f2fe',      # Lightest Blue
                '1': '#bae6fd',      # Light Blue
                '2': '#7dd3fc',      # Medium Blue
                '3': '#38bdf8',      # Dark Blue
                '4': '#0284c7',      # Darkest Blue
                'Resto': '#9ca3af'   # Gray
            }
            
            # Asignar colores a cada barra
            bar_colors = [color_map.get(str(label), 'skyblue') for label in labels]
            
            bars = ax.barh(labels, sizes, color=bar_colors)

            # Añadir etiquetas con el porcentaje al final de cada barra
            for bar in bars:
                width = bar.get_width()
                label_x_pos = width + 0.01  # Un poco a la derecha de la barra
                ax.text(label_x_pos, bar.get_y() + bar.get_height()/2, f'{100*width:.2f}%', va='center')

            ax.set_xlabel('Probabilidad')
            ax.set_ylabel('Grado de DVP Siguiente')
            ax.set_title(f'Probabilidad de transición para categoría {selected_categoria} con DVP actual {selected_dvp_actual}')
            
            # Ajustar el límite x para que quepan las etiquetas
            ax.set_xlim(0, max(sizes) * 1.15)

            # Guardar el gráfico en un objeto BytesIO y convertirlo a base64
            img = io.BytesIO()
            plt.savefig(img, format='png', bbox_inches='tight')
            img.seek(0)
            plot_url = base64.b64encode(img.getvalue()).decode()

            # Renderizar la plantilla con los resultados y el gráfico
            return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, sexo_actuales=sexo_actuales, largos_axiales=largos_axiales,
                                   selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual, selected_sexo=selected_sexo, selected_largo_axial=selected_largo_axial,
                                   resultados=resultados.to_dict(orient='records'), plot_url=plot_url)
        else:
            return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, sexo_actuales=sexo_actuales, largos_axiales=largos_axiales,
                                   selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual, selected_sexo=selected_sexo, selected_largo_axial=selected_largo_axial,
                                   mensaje="No se encontraron datos para la categoría y DVP actual proporcionados.")
    
    return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, sexo_actuales=sexo_actuales, largos_axiales=largos_axiales,
                           selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual, selected_sexo=selected_sexo, selected_largo_axial=selected_largo_axial)

if __name__ == '__main__':
    app.run(debug=True)