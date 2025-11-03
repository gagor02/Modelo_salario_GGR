"""
Salary Predictor Web Application
Flask + Dash implementation with PostgreSQL integration
"""
from flask import Flask
from dash import Dash, html, dcc, Input, Output, State
import plotly.graph_objs as go
import joblib
import numpy as np
import psycopg2
from datetime import datetime

# Database configuration
DB_CONFIG = {
    'dbname': 'predic_salario_db',
    'user': 'postgres',  
    'password': '0322103724', 
    'host': 'localhost',
    'port': '5432'
}

def get_db_connection():
    """Create a database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"⚠️ Error conectando a la base de datos: {e}")
        print("La aplicación funcionará sin guardar predicciones.")
        return None

def save_prediction(years_experience, predicted_salary):
    """Save prediction to database"""
    try:
        conn = get_db_connection()
        if conn is None:
            return False
        
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO predictions (years_experience, predicted_salary, prediction_date)
            VALUES (%s, %s, %s)
            """,
            (float(years_experience), float(predicted_salary), datetime.now())
        )
        conn.commit()
        cur.close()
        conn.close()
        print(f"✓ Predicción guardada: {years_experience} años -> ${predicted_salary:,.2f}")
        return True
    except Exception as e:
        print(f"⚠️ Error guardando predicción: {e}")
        return False

# Load the trained model
model = joblib.load('modelo_salario.pkl')

# Initialize Flask
server = Flask(__name__)

# Initialize Dash app
app = Dash(__name__, server=server, url_base_pathname='/')

app.layout = html.Div([
    # Barra superior tipo header
    html.Div([
        html.H2("Predicción de salario",
                style={
                    'color': 'white',
                    'fontWeight': '600',
                    'fontSize': '26px',
                    'margin': '0'
                }),
        html.Span("Regresión Lineal + PostgreSQL",
                  style={
                      'color': '#f5f5f5',
                      'fontSize': '14px'
                  })
    ], style={
        'backgroundColor': '#1f2937',
        'padding': '20px 40px',
        'display': 'flex',
        'flexDirection': 'column',
        'alignItems': 'center',
        'justifyContent': 'center',
        'boxShadow': '0 2px 10px rgba(0,0,0,0.3)',
        'borderBottom': '3px solid #f97316'
    }),

    # Contenido principal
    html.Div([
        html.Div([
            html.H3("Introduce tus datos",
                    style={
                        'textAlign': 'center',
                        'color': '#1f2937',
                        'marginBottom': '20px',
                        'fontWeight': '700'
                    }),

            html.Label("Años de experiencia:",
                       style={'fontWeight': '600', 'color': '#374151', 'display': 'block'}),
            dcc.Input(
                id='years-input',
                type='number',
                placeholder='Ejemplo: 4.5',
                value=5,
                min=0,
                max=40,
                step=0.1,
                style={
                    'width': '100%',
                    'padding': '12px',
                    'fontSize': '16px',
                    'border': '1px solid #d1d5db',
                    'borderRadius': '8px',
                    'marginTop': '8px',
                    'marginBottom': '20px',
                    'backgroundColor': '#f9fafb'
                }
            ),

            html.Button(
                '🔮 Calcular Salario Estimado',
                id='predict-button',
                n_clicks=0,
                style={
                    'width': '100%',
                    'padding': '12px',
                    'backgroundColor': '#f97316',
                    'color': 'white',
                    'border': 'none',
                    'borderRadius': '8px',
                    'fontSize': '16px',
                    'fontWeight': '600',
                    'cursor': 'pointer',
                    'transition': '0.3s'
                }
            ),

            html.Div(id='prediction-output',
                     style={
                         'textAlign': 'center',
                         'fontSize': '28px',
                         'fontWeight': '700',
                         'color': '#16a34a',
                         'marginTop': '25px',
                         'minHeight': '50px'
                     }),

            html.Div(id='db-status',
                     style={
                         'textAlign': 'center',
                         'fontSize': '13px',
                         'color': '#6b7280',
                         'marginTop': '5px'
                     }),

        ], style={
            'flex': '1',
            'padding': '30px',
            'backgroundColor': 'white',
            'borderRadius': '16px',
            'boxShadow': '0 6px 16px rgba(0,0,0,0.1)',
            'maxWidth': '420px',
            'margin': 'auto'
        }),

        html.Div([
            dcc.Graph(id='salary-graph',
                      style={'height': '420px'})
        ], style={
            'flex': '1',
            'padding': '20px',
            'backgroundColor': 'white',
            'borderRadius': '16px',
            'boxShadow': '0 6px 16px rgba(0,0,0,0.1)',
            'marginTop': '40px',
            'maxWidth': '900px',
            'marginLeft': 'auto',
            'marginRight': 'auto'
        }),

    ], style={
        'display': 'flex',
        'flexDirection': 'column',
        'gap': '30px',
        'padding': '40px',
        'fontFamily': "'Poppins', sans-serif"
    }),

    # Pie de página
    html.Footer([
        html.P("📊 ACT XI - Aplicación Web de Regresión Lineal con PostgreSQL",
               style={
                   'textAlign': 'center',
                   'color': '#e5e7eb',
                   'fontSize': '13px',
                   'margin': '0'
               })
    ], style={
        'backgroundColor': '#1f2937',
        'padding': '20px',
        'marginTop': '50px'
    })
], style={
    'background': 'linear-gradient(135deg, #f0f4f8, #e2e8f0)',
    'minHeight': '100vh'
})


# Callback for prediction
@app.callback(
    [Output('prediction-output', 'children'),
     Output('salary-graph', 'figure'),
     Output('db-status', 'children')],
    [Input('predict-button', 'n_clicks')],
    [State('years-input', 'value')]
)
def predict_salary(n_clicks, years):
    if years is None or years < 0:
        return "⚠️ Por favor ingrese un valor válido", {}, ""
    
    # Predict
    predicted_salary = model.predict([[years]])[0]
    
    # Save to database
    db_saved = save_prediction(years, predicted_salary)
    db_status = "✓ Guardado en base de datos" if db_saved else "⚠️ No se pudo guardar en BD (la app sigue funcionando)"
    
    # Create visualization
    years_range = np.linspace(0, 15, 100).reshape(-1, 1)
    salaries_range = model.predict(years_range)
    
    fig = go.Figure()
    
    # Regression line
    fig.add_trace(go.Scatter(
        x=years_range.flatten(),
        y=salaries_range,
        mode='lines',
        name='Modelo de Regresión',
        line=dict(color='#3498db', width=3)
    ))
    
    # Prediction point
    fig.add_trace(go.Scatter(
        x=[years],
        y=[predicted_salary],
        mode='markers',
        name='Tu Predicción',
        marker=dict(size=15, color='#e74c3c', symbol='star')
    ))
    
    fig.update_layout(
        title='Relación: Años de Experiencia vs Salario',
        xaxis_title='Años de Experiencia',
        yaxis_title='Salario ($)',
        hovermode='closest',
        template='plotly_white',
        height=400
    )
    
    output_text = f"Salario Predicho: ${predicted_salary:,.2f}"
    
    return output_text, fig, db_status

if __name__ == '__main__':
    print("\n🚀 Starting Salary Predictor Application...")
    print("📍 Access at: http://localhost:8050")
    print("🗄️  Database: predic_salario_db")
    
    # Test database connection
    conn = get_db_connection()
    if conn:
        print("✓ Conexión a PostgreSQL exitosa")
        conn.close()
    else:
        print("⚠️ No se pudo conectar a PostgreSQL (la app funcionará sin BD)")
    
    print("\n")
    app.run(debug=True, host='localhost', port=8050)
