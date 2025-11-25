from flask import Flask, request, render_template, jsonify
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64

# Configurar el backend de Matplotlib a 'Agg' para evitar problemas de GUI
plt.switch_backend('Agg')

app = Flask(__name__)

# Cargar los datos del CSV
df = pd.read_csv('datos.csv')

# Obtener las categorías y DVP actuales únicos
categorias_unicas = df['Categoria'].unique()
dvp_actuales_unicos = df['DVP actual'].unique()

@app.route('/', methods=['GET', 'POST'])
def index():
    # Valores por defecto
    selected_categoria = request.form.get('categoria')
    selected_dvp_actual = request.form.get('dvp_actual')

    if selected_categoria and selected_dvp_actual:
        # Convertir el DVP actual a entero
        selected_dvp_actual = int(selected_dvp_actual)
        
        # Filtrar el DataFrame basado en la categoría y DVP actual
        resultados = df[(df['Categoria'] == selected_categoria) & (df['DVP actual'] == selected_dvp_actual)]
        
        # Si hay resultados, generar el gráfico de torta
        if not resultados.empty:
            # Formatear probabilidades a 2 decimales
            resultados['Probabilidad'] = resultados['Probabilidad'].round(2)
            
            # Identificar los sectores menores al 5% y crear el "Resto"
            threshold = 5
            small_values = resultados[resultados['Probabilidad'] < threshold]
            large_values = resultados[resultados['Probabilidad'] >= threshold]

            # Sumar los valores pequeños para el "Resto"
            resto = pd.DataFrame({
                'DVP siguiente': ['Resto'],
                'Probabilidad': [small_values['Probabilidad'].sum()]
            })

            # Combinar "Resto" con los valores grandes
            combined_values = pd.concat([large_values, resto])

            # Datos para el gráfico de torta
            labels = combined_values['DVP siguiente']
            sizes = combined_values['Probabilidad']
            
            # Crear la lista de 'explode' para separar los sectores (mayor para sectores pequeños)
            explode = [0.2 if label == 'Resto' else 0 for label in labels]

            # Crear el gráfico de torta
            fig, ax = plt.subplots()
            wedges, texts, autotexts = ax.pie(
                sizes, labels=None, explode=explode, startangle=140, autopct='%1.1f%%'
            )

            # Personalizar etiquetas y posiciones
            for i, text in enumerate(texts):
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

            ax.axis('equal')  # Para que el gráfico sea circular
            
            # Guardar el gráfico en un objeto BytesIO y convertirlo a base64
            img = io.BytesIO()
            plt.savefig(img, format='png')
            img.seek(0)
            plot_url = base64.b64encode(img.getvalue()).decode()

            # Renderizar la plantilla con los resultados y el gráfico
            return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, 
                                   selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual,
                                   resultados=resultados.to_dict(orient='records'), plot_url=plot_url)
        else:
            return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos, 
                                   selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual,
                                   mensaje="No se encontraron datos para la categoría y DVP actual proporcionados.")
    
    return render_template('index.html', categorias=categorias_unicas, dvp_actuales=dvp_actuales_unicos,
                           selected_categoria=selected_categoria, selected_dvp_actual=selected_dvp_actual)

if __name__ == '__main__':
    app.run(debug=True)