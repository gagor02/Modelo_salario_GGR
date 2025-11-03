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

# App layout
app.layout = html.Div([
    html.Div([
        html.H1("💼 Predictor de Salario", 
                style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '10px'}),
        html.P("Modelo de Regresión Lineal Simple - Con Base de Datos", 
               style={'textAlign': 'center', 'color': '#7f8c8d', 'marginBottom': '30px'}),
    ]),
    
    html.Div([
        html.Div([
            html.Label("Años de Experiencia:", style={'fontWeight': 'bold', 'marginBottom': '10px'}),
            dcc.Input(
                id='years-input',
                type='number',
                placeholder='Ingrese años (ej: 5)',
                value=5,
                min=0,
                max=20,
                step=0.1,
                style={'width': '100%', 'padding': '10px', 'fontSize': '16px', 'marginBottom': '15px'}
            ),
            html.Button('Predecir Salario', id='predict-button', n_clicks=0,
                       style={'width': '100%', 'padding': '12px', 'backgroundColor': '#3498db', 
                              'color': 'white', 'border': 'none', 'borderRadius': '5px',
                              'fontSize': '16px', 'cursor': 'pointer', 'fontWeight': 'bold'}),
        ], style={'maxWidth': '400px', 'margin': '0 auto', 'padding': '20px', 
                  'backgroundColor': '#ecf0f1', 'borderRadius': '10px'}),
    ], style={'marginBottom': '30px'}),
    
    html.Div([
        html.Div(id='prediction-output', 
                style={'textAlign': 'center', 'fontSize': '24px', 'fontWeight': 'bold',
                       'color': '#27ae60', 'marginBottom': '20px', 'minHeight': '40px'}),
        html.Div(id='db-status', 
                style={'textAlign': 'center', 'fontSize': '12px', 'color': '#7f8c8d', 
                       'marginBottom': '10px'}),
    ]),
    
    html.Div([
        dcc.Graph(id='salary-graph')
    ], style={'maxWidth': '900px', 'margin': '0 auto'}),
    
    html.Div([
        html.P("📊 ACT XI - Implementación Web del Modelo de Regresión Lineal con PostgreSQL", 
               style={'textAlign': 'center', 'color': '#95a5a6', 'marginTop': '30px', 'fontSize': '12px'}),
    ])
], style={'padding': '20px', 'fontFamily': 'Arial, sans-serif', 'maxWidth': '1200px', 'margin': '0 auto'})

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
    print("🗄️  Database: salary_predictor_db")
    
    # Test database connection
    conn = get_db_connection()
    if conn:
        print("✓ Conexión a PostgreSQL exitosa")
        conn.close()
    else:
        print("⚠️ No se pudo conectar a PostgreSQL (la app funcionará sin BD)")
    
    print("\n")
    app.run_server(debug=True, host='0.0.0.0', port=8050)