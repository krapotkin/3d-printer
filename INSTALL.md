# INSTALL.md — Установка 3D Printer Model Generator

## Системные требования

| Компонент | Версия |
|---|---|
| ОС | Linux (Ubuntu/Debian), macOS, Windows (WSL) |
| Python | 3.11+ |
| pip | 24.0+ |

> **Примечание:** Если прямой доступ к PyPI отсутствует, настрой прокси-сервер
> через `pip config set global.index-url http://<прокси>:8081/repository/pypi_proxy/`
> или используйте переменную `PIP_INDEX_URL`.

---

## Пошаговая установка

### Шаг 1. Клонировать репозиторий

```bash
git clone https://github.com/krapotkin/3d-printer.git
cd 3d-printer
```

### Шаг 2. Создать виртуальное окружение

```bash
python3 -m venv .venv-env
source .venv-env/bin/activate
```

> **Примечание:** Имя `.venv-env` выбрано, чтобы не конфликтовать с файлом `.venv`
> (bash-скрипт для активации). Если хотите использовать свой путь — создайте файл
> `.venv` со строкой `source /путь/к/вашему/venv/bin/activate`.

### Шаг 3. Установить зависимости

```bash
pip install -r requirements.txt
```

**Что устанавливается:**

| Пакет | Назначение |
|---|---|
| `cadquery` | Параметрическое 3D-моделирование (OpenCASCADE) |
| `trimesh` | Валидация и анализ STL-сеток |
| `numpy`, `scipy`, `vtk` | Автозависимости |

Общий вес зависимостей ~300 МБ. Установка занимает 1–5 минут в зависимости от скорости сети.

### Шаг 4. Проверить установку

```bash
python3 -c "import cadquery; import trimesh; print('OK')"
```

Ожидаемый вывод: `OK`

### Шаг 5. Проверить генерацию модели

```bash
mkdir -p output
python3 -c "
import cadquery as cq
import trimesh

r = cq.Workplane('XY').box(10, 10, 5)
cq.exporters.export(r, 'output/test.stl')
m = trimesh.load_mesh('output/test.stl')
print(f'watertight={m.is_watertight}, faces={len(m.faces)}')
"
```

Ожидаемый вывод: `watertight=True, faces=12`

### Шаг 6. Проверить библиотеку моделей

```bash
python3 -c "
from models.bracket import create
from models.box import create as box_create
from models.adapter import create as adapter_create
from models.gear import create as gear_create
print('All model modules loaded successfully')
"
```

Ожидаемый вывод: `All model modules loaded successfully`

---

## Повторное развёртывание с нуля

```bash
# 1. Клонировать
git clone https://github.com/krapotkin/3d-printer.git
cd 3d-printer

# 2. Создать venv
python3 -m venv .venv-env
source .venv-env/bin/activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Проверить
python3 -c "import cadquery; import trimesh; print('OK')"
```

---

## Возможные проблемы

### `ModuleNotFoundError: No module named 'cadquery'`

Проверьте, что активирован правильный venv:

```bash
which python3
# Должно показать путь к вашему виртуальному окружению
```

### `OCP.OCP.StdFail.StdFail_NotDone: BRep_API: command not done`

Ошибка OpenCASCADE при сложных операциях (fillet после union). Решение:
- Уменьшите радиус скругления (`fillet_radius < 2`)
- Избегайте `fillet()` после `union()` — используйте простые формы
- Разбейте сложную модель на части

### `FileNotFoundError: output/*.stl`

CadQuery экспортирует в относительный путь от cwd. Убедитесь, что запускаете из корня проекта:

```bash
cd 3d-printer
python3 your_script.py
```

### Медленная установка pip

Если PyPI недоступен напрямую, настрой прокси:

```bash
pip install --index-url http://<ваш-прокси>:8081/repository/pypi_proxy/ -r requirements.txt
```
