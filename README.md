# LibTrack — Кітапхана қорын және оқырмандар берілімін талдау жүйесі

Django, Pandas және Matplotlib негізінде құрылған кітап берілімдерін есепке алу, CSV деректерді тазарту, визуализациялау және әкімшілік басқару веб-қосымшасы.

## Мүмкіндіктері
- **Басқару панелі (`/`):** жалпы берілімдер, мерзімі өткен кітаптар, айыппұл сомасы, бірегей оқырмандар және графиктер.
- **Берілімдер тізімі (`/loans/`):** жанр және мәртебе бойынша сүзгілеу, беттерге бөлу (pagination).
- **Pandas талдауы (`/analytics/`):** жанрлар, мәртебелер, кешіккен оқырмандар және ТОП-10 белсенді оқырмандар статистикасы.
- **Визуализация (`/charts/`):** Matplotlib арқылы статистикалық графиктерді PNG форматында генерациялау.
- **CSV жүктеу (`/upload/`):** жүктелген CSV файлдарды валидациялау, дубликаттарды сүзу және дерекқорға сақтау.
- **Django Admin (`/admin/`):** жазбаларды сүзу, іздеу және жаппай «тексерілді» деп белгілеу.

## Іске қосу
```bash
git clone [https://github.com/ErshatProgramming/libtrack.git](https://github.com/ErshatProgramming/libtrack.git)
cd libtrack
python -m venv .venv
.venv\Scripts\activate
pip install django pandas matplotlib
python manage.py migrate
python manage.py runserver