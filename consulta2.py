from flask import Flask, request, render_template
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

# Configurar el backend de Matplotlib a 'Agg' para evitar problemas de GUI
plt.switch_backend('Agg')

app = Flask(__name__)

# Cargar los datos del CSV
df_F = pd.read_csv('datos_F.csv')
df_M = pd.read_csv('datos_M.csv')
df = pd.concat([df_F, df_M], ignore_index=True)
# Obtener las categorías y DVP actuales únicos
categorias_unicas = df['Categoria'].unique()
dvp_actuales_unicos = df['DVP actual'].unique()
sexo_unico = ['F','M']

@app.route('/', methods=['GET', 'POST'])
def index():
    # Valores por defecto
    selected_categoria = None
    selected_dvp_actual = None
    selected_sexo = None
    
    if request.method == 'POST':
        # Obtener los datos del formulario
        selected_categoria = request.form['categoria']
        selected_dvp_actual = int(request.form['dvp_actual'])
        selected_sexo = request.form['sexo']
        
        # Filtrar el DataFrame basado en la categoría y DVP actual
        if selected_sexo == 'F':
            resultados = df_F[(df_F['Categoria'] == selected_categoria) & (df_F['DVP actual'] == selected_dvp_actual)]
        else:
            resultados = df_M[(df_M['Categoria'] == selected_categoria) & (df_M['DVP actual'] == selected_dvp_actual)]
        
        # Si hay resultados, generar el gráfico de torta
        if not resultados.empty:
            # Formatear probabilidades a 2 decimales
            resultados['Probabilidad'] = resultados['Probabilidad'].round(2)
            
            # Datos para el gráfico de torta
            labels = resultados['DVP siguiente']
            sizes = resultados['Probabilidad']
            
            # Crear la lista de 'explode' para separar los sectores (mayor para sectores pequeños)
            explode = [0.2 if size < 12 else 0 for size in sizes]

            # Crear el gráfico de torta
            fig, ax = plt.subplots()
            wedges, texts, autotexts = ax.pie(
                sizes, labels=None, explode=explode, startangle=140, autopct='%1.1f%%'
            )

            # Personalizar etiquetas y posiciones
            for i, (text, autotext) in enumerate(zip(texts, autotexts)):
                percentage = sizes.iloc[i]
                label = f"DVP = {labels.iloc[i]}, {percentage:.2f}%"
                
                # Decidir si poner la etiqueta adentro o afuera
                if percentage < 12:
                    text.set_text('')  # Vaciar texto dentro del gráfico
                    ax.text(
                        text.get_position()[0] * 1.2, 
                        text.get_position()[1] * 1.2, 
                        label, 
                        ha='center', 
                        va='center', 
                        fontsize=8
                    )
                else:
                    text.set_text(label)
                    text.set_fontsize(8)
                    autotext.set_text('')
                    autotext.set_fontsize(8)

            ax.axis('equal')  # Para que el gráfico sea circular
            
            # Guardar el gráfico en un objeto BytesIO y convertirlo a base64
            img = io.BytesIO()
            plt.savefig(img, format='png')
            img.seek(0)
            plot_url = base64.b64encode(img.getvalue()).decode()

            # Renderizar la plantilla con los resultados y el gráfico
            return render_template('index.html', categorias=categorias_unicas,
                                dvp_actuales=dvp_actuales_unicos, sexo_actuales = sexo_unico,
                                selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual,
                                selected_sexo = selected_sexo, resultados=resultados.to_dict(orient='records'), plot_url=plot_url)
        else:
            return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, 
                                sexo_actuales = sexo_unico, selected_sexo = selected_sexo,
                                selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual,
                                mensaje="No se encontraron datos para la categoría y DVP actual proporcionados.")
    
    return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos,
                           sexo_actuales = sexo_unico, selected_sexo = selected_sexo,
                           selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual)

if __name__ == '__main__':
    app.run(debug=True)