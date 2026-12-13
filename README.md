# Виджет расписания ТРИТ

1. На github.com создай репозиторий (Public), например `schedule`.
2. Загрузи в него файлы: `index.html`, `bells.json`, `fetch_schedule.py`, `.github/workflows/update.yml` (имя файла с папками вводится при создании файла: Add file → Create new file).
3. Settings → Pages → Source: Deploy from a branch → Branch: main, папка / (root) → Save.
4. Actions → «Обновить расписание» → Run workflow. Когда зелёная галочка, в репозитории появится `schedule.json`.
5. Открой `https://ТВОЙ_ЛОГИН.github.io/schedule/` и добавь страницу на главный экран.

Время звонков меняется в `bells.json`. Группа меняется в `update.yml` (строка GROUP).
