# visualizer.py

import pandas as pd
import altair as alt
import matplotlib.pyplot as plt
from wordcloud import WordCloud # Ensure 'wordcloud' library is installed
import numpy as np # For potential numerical ops or creating dummy data if needed

def create_kpi_category_distribution_chart(esg_kpis_df: pd.DataFrame) -> alt.Chart:
    """
    Creates a bar chart showing the distribution of KPIs across E, S, G categories.

    Args:
        esg_kpis_df (pd.DataFrame): DataFrame of extracted KPIs, including a 'category' column.
                                   Expected columns: ['metric', 'category', ...]

    Returns:
        alt.Chart: An Altair bar chart.
    """
    if esg_kpis_df.empty or 'category' not in esg_kpis_df.columns:
        return alt.Chart(pd.DataFrame({'category': ['No Data'], 'count': [1]})).mark_text(text='No KPI data for chart').encode()

    # Clean category names for consistency
    esg_kpis_df['category'] = esg_kpis_df['category'].replace({
        'Environmental': 'E',
        'Social': 'S',
        'Governance': 'G'
    }).fillna('Unclassified') # Handle cases where category might be missing

    chart = alt.Chart(esg_kpis_df).mark_bar().encode(
        x=alt.X('count():Q', title='Number of KPIs'),
        y=alt.Y('category:N', sort='-x', title='ESG Category'),
        color=alt.Color('category:N', 
                        scale=alt.Scale(domain=['E', 'S', 'G', 'Unclassified'], range=['#4CAF50', '#2196F3', '#9C27B0', '#757575']),
                        legend=alt.Legend(title="Category")),
        tooltip=['category', 'count()']
    ).properties(
        title='KPI Category Distribution (E/S/G)'
    )
    return chart

def create_missing_reported_heatmap(esg_kpis_df: pd.DataFrame) -> alt.Chart:
    """
    Creates a heatmap showing the status (e.g., 'Missing', 'Reported') of KPIs.
    This chart is conceptual and depends on how 'flag' or 'status' is derived.
    A simpler version is implemented here based on the 'flag' column from AI output.

    Args:
        esg_kpis_df (pd.DataFrame): DataFrame of extracted KPIs, including 'metric' and 'flag' columns.

    Returns:
        alt.Chart: An Altair heatmap.
    """
    if esg_kpis_df.empty or 'flag' not in esg_kpis_df.columns or 'metric' not in esg_kpis_df.columns:
        return alt.Chart(pd.DataFrame({'text': ['No KPI data for chart']})).mark_text().encode()

    # Create a simplified status for the heatmap
    esg_kpis_df['display_status'] = esg_kpis_df['flag'].apply(
        lambda x: 'Missing/Vague' if 'missing' in x.lower() or 'vague' in x.lower() else 'Reported'
    )
    
    # Count metrics per category and status
    status_counts = esg_kpis_df.groupby(['category', 'display_status']).size().reset_index(name='count')

    chart = alt.Chart(status_counts).mark_rect().encode(
        x=alt.X('display_status:N', title='Status'),
        y=alt.Y('category:N', title='ESG Category'),
        color=alt.Color('count:Q', scale=alt.Scale(range='heatmap'), legend=alt.Legend(title="Number of KPIs")),
        tooltip=['category', 'display_status', 'count']
    ).properties(
        title='Missing vs. Reported KPI Status by Category'
    )
    return chart

def create_flagged_sentences_wordcloud(greenwashing_flags: list[dict]):
    """
    Generates a word cloud from the reasons for greenwashing flags.

    Args:
        greenwashing_flags (list[dict]): A list of greenwashing flag dictionaries,
                                       e.g., [{"flagged_text": "...", "reason": "..."}]

    Returns:
        matplotlib.figure.Figure: A Matplotlib Figure object containing the word cloud.
    """
    if not greenwashing_flags:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, 'No greenwashing flags to display.', 
                horizontalalignment='center', verticalalignment='center', 
                fontsize=12, color='gray', transform=ax.transAxes)
        ax.axis('off')
        return fig

    # Combine all reasons into a single string
    text = " ".join([flag.get("reason", "") for flag in greenwashing_flags])

    if not text.strip():
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, 'No reason text for word cloud.', 
                horizontalalignment='center', verticalalignment='center', 
                fontsize=12, color='gray', transform=ax.transAxes)
        ax.axis('off')
        return fig

    # Create a WordCloud object
    wordcloud = WordCloud(width=800, height=400, background_color='white', colormap='viridis').generate(text)

    # Plot the WordCloud image
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off') # Remove axes
    ax.set_title('Keywords from Greenwashing Flag Reasons')
    return fig