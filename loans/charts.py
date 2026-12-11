import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Серверде графикалық интерфейссіз сурет салу үшін
import matplotlib.pyplot as plt


def build_all(df, output_dir):
    """
    Pandas DataFrame негізінде 4 түрлі график салып, PNG форматында сақтайды.
    """
    os.makedirs(output_dir, exist_ok=True)
    files = {}

    if df.empty:
        return files

    # 1. Жанр бойынша кітап берілімі (Bar Chart)
    plt.figure(figsize=(6, 4))
    genre_col = 'genre_label' if 'genre_label' in df.columns else 'genre'
    genre_data = df[genre_col].value_counts().sort_values()
    genre_data.plot(kind='bar', color='#4e73df')
    plt.title('Жанр бойынша кітап берілімі')
    plt.xlabel('Жанр')
    plt.ylabel('Берілім саны')
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    genre_path = os.path.join(output_dir, 'loans_by_genre.png')
    plt.savefig(genre_path)
    plt.close()
    files['by_genre'] = 'loans_by_genre.png'

    # 2. Берілім мәртебелерінің үлесі (Pie Chart)
    plt.figure(figsize=(6, 4))
    status_col = 'status_label' if 'status_label' in df.columns else 'status'
    status_data = df[status_col].value_counts()
    status_data.plot(kind='pie', autopct='%1.1f%%', startangle=90)
    plt.title('Берілім мәртебелерінің үлесі')
    plt.ylabel('')
    plt.tight_layout()
    status_path = os.path.join(output_dir, 'status_share.png')
    plt.savefig(status_path)
    plt.close()
    files['status_share'] = 'status_share.png'

    # 3. Күн сайынғы берілім динамикасы (Line Chart)
    plt.figure(figsize=(6, 4))
    daily_data = pd.to_datetime(df['issued_at']).dt.date.value_counts().sort_index()
    daily_data.plot(kind='line', marker='o', color='#1cc88a')
    plt.title('Күн сайынғы берілім графигі')
    plt.xlabel('Күні')
    plt.ylabel('Берілген кітап саны')
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    daily_path = os.path.join(output_dir, 'loans_per_day.png')
    plt.savefig(daily_path)
    plt.close()
    files['daily_loans'] = 'loans_per_day.png'

    # 4. ТОП-5 белсенді оқырмандар (Horizontal Bar Chart)
    plt.figure(figsize=(6, 4))
    top_readers = df['reader_code'].value_counts().head(5).sort_values()
    top_readers.plot(kind='barh', color='#f6c23e')
    plt.title('ТОП-5 белсенді оқырмандар')
    plt.xlabel('Берілім саны')
    plt.ylabel('Оқырман коды')
    plt.tight_layout()
    readers_path = os.path.join(output_dir, 'top_readers.png')
    plt.savefig(readers_path)
    plt.close()
    files['top_readers'] = 'top_readers.png'

    return files