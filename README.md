# DevSecOps Lab: CodeQL + GitHub Actions на учебном проекте

Учебный стенд к презентации «DevSecOps: безопасность в процессе разработки».
В `app/app.py` **намеренно** есть уязвимости. Не деплойте и не открывайте приложение в публичную сеть. Секрет в коде — фиктивный.

## Что внутри
| Путь | Назначение |
|---|---|
| `app/` | уязвимая версия (Flask) + `requirements.txt` с устаревшими версиями |
| `fix/` | исправленная версия (в первый коммит НЕ добавляется) |
| `tests/test_fix.py` | локальная проверка исправлений |
| `.github/workflows/codeql.yml` | SAST: CodeQL (Python, `security-extended`) |
| `.github/workflows/dependency-review.yml` | проверка зависимостей в PR |
| `.github/dependabot.yml` | Dependabot: обновления зависимостей |

## Требования
Аккаунт GitHub, `git`. Репозиторий — **личный и приватный или публичный**. Для CodeQL в приватных репозиториях нужна GitHub Code Security / Advanced Security; в публичных работает бесплатно. Dependency Review в приватных репозиториях тоже требует эту лицензию. Проверьте актуальные условия в документации GitHub.

## Шаги
1. Создайте пустой репозиторий на GitHub (без README), например `devsecops-lab`.
2. Первый коммит — только уязвимая версия:
   ```bash
   cd devsecops-lab
   git init -b main
   git add .github app .gitignore README.md
   git commit -m "Initial: vulnerable demo app"
   git remote add origin https://github.com/<вы>/devsecops-lab.git
   git push -u origin main
   ```
3. Откройте **Actions** → workflow **CodeQL** (запустится на push; можно вручную: *Run workflow*). Ждать 2–5 минут.
4. Откройте **Security → Code scanning**: изучите найденные алерты (файл, строка, путь данных source → sink).
5. Откройте **Security → Dependabot** (если включён Dependency graph/Dependabot alerts в Settings → Code security): алерты по `Flask==0.12.2`, `Werkzeug==0.14.1`.
6. Secrets: **Settings → Code security → Secret scanning**. Ключ `AKIAIOSFODNN7EXAMPLE` — публичный пример AWS, GitHub может его не пометить. Это нормально: зафиксируйте фактический результат.
7. Исправление через PR:
   ```bash
   git checkout -b fix/security
   cp fix/app.py app/app.py
   cp fix/requirements.txt app/requirements.txt
   git add app && git commit -m "Fix: parametrized SQL, escape output, no shell, debug off"
   git push -u origin fix/security
   ```
   Откройте Pull Request → проверьте статусы **CodeQL** и **Dependency Review** → смержите → в Security → Code scanning алерты должны перейти в *Closed (fixed)* после анализа `main`.
8. Локальная проверка исправлений (необязательно): `pip install -r fix/requirements.txt && python tests/test_fix.py`.

## Ожидаемые результаты (НЕ проверено на GitHub)
| Проблема | Ожидаемое правило CodeQL | Файл |
|---|---|---|
| SQL-инъекция | `py/sql-injection` | `app/app.py` (/user) |
| Reflected XSS | `py/reflective-xss` | `app/app.py` (/hello) |
| Внедрение команд | `py/command-line-injection` | `app/app.py` (/ping) |
| Flask debug | `py/flask-debug` | `app/app.py` (main) |

Точные ID, число алертов и severity зависят от версии CodeQL — сверяйтесь с интерфейсом. Заполните `RESULTS.md` вашими фактическими данными и приложите свои скриншоты.

## Проверено автором при подготовке
- ✅ `python tests/test_fix.py` — 3 теста исправленной версии проходят (Flask 3.1.3, локально).
- ✅ Уязвимая версия локально воспроизводимо уязвима к SQLi (запрос `x' OR '1'='1` возвращает все строки) и отражает `<script>` без экранирования.
- ❌ GitHub Actions / CodeQL / Dependabot **не запускались** (в среде подготовки нет доступа к GitHub).
