
import plotly.express as px
import pandas as pd

def line_trend(df: pd.DataFrame, x, y="registrations", color=None, title="Trend"):
    fig = px.line(df, x=x, y=y, color=color, markers=True, hover_data=df.columns)
    fig.update_layout(title=title, legend_title_text=color or "")
    return fig

def bar_change(df: pd.DataFrame, x, y, color=None, title="Change %"):
    fig = px.bar(df, x=x, y=y, color=color, text=y, hover_data=df.columns)
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(title=title, yaxis_title="%", legend_title_text=color or "", uniformtext_minsize=8, uniformtext_mode='hide')
    return fig
