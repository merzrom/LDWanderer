# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 merzrom — https://github.com/merzrom/LDWanderer
"""
Wanderer GUI — v69
Тёмная tkinter-обёртка: блуждание GPS вокруг домашней точки в LDPlayer
(через dnconsole locate).

Значок: icon.ico / icon.png рядом с программой (или внутри сборки),
иначе значок, вшитый в exe. Ставится в заголовок, на панель задач и (при
сборке) в проводник.

Сборка exe (PyInstaller; --onedir вместо --onefile — папка, мгновенный старт):
  pyinstaller --onefile --noconsole --name Wanderer --icon icon.ico wanderer_gui.py
Сборка exe (Nuitka; --standalone вместо --onefile — папка, мгновенный старт):
  python -m nuitka --onefile --enable-plugin=tk-inter --windows-console-mode=disable
    --windows-icon-from-ico=icon.ico --output-filename=Wanderer.exe wanderer_gui.py

Управление:
  - При запуске окно подхватывает домашнюю точку (lat,lon) из буфера обмена
    и сразу стартует движение.
  - Enter в поле координат — применить координаты из поля.
  - «1» / 🏠 — смена домашней точки (из буфера, иначе из поля). Если движение
    не запущено — запускает его.
  - «2» — пауза, Enter — продолжить. ▶/⏸ — то же кнопкой.
  - Цвет точки в статусе: зелёный — блуждание без OSRM, бирюзовый — по OSRM,
    синий — к дому / из дома, жёлтый — пауза/стоянка, пурпурный — переезд
    на новый дом, красный — стоп, серый — запуск.
  - Хоткеи не срабатывают, пока фокус в поле ввода.
  - Колёсико над 💨 меняет текущую скорость (Shift — шагом 10).
  - ⚙ — настройки: применяются сразу (без кнопки), «💾» — запись в файл.

История версий:
  v69 — поиск адресов и мест в поле координат (Photon, OSM): список под полем,
        выбор — метка на карте и сразу меню; Enter или 🏠 — найденное место домом.
  v68 — кнопка OSRM на панели: ЛКМ вкл/выкл, ПКМ — профиль (авто, байк, пешком),
        у каждого профиля свой цвет; в файл не пишет, состояние — из настроек.
  v67 — включение сбора из буфера сразу берёт уже скопированные координаты
        точкой 1 (кроме совпадающих с домом); предстоящий отрезок — белый пунктир
        с тёмной обводкой; кнопка старт/пауза бледнее.
  v66 — отдельная «Скорость по дорогам» для отрезков OSRM; прежняя «Скорость»
        стала «Скоростью без OSRM».
  v65 — с OSRM в «Домой»/«Из дома» части по дорогам идут с обычной скоростью,
        «Скорость у дома» — только на куске между домом и дорогой.
  v64 — с OSRM «⏪ Домой» и «⏩ Из дома» идут по дорогам: короткий кусок между
        домом и дорогой (по извилистости/переменчивости) + OSRM. Точка выхода на
        дорогу у дома — случайная из близких (OSRM nearest), по возможности не
        та же; точка на окружности привязывается к дороге. «Привязка к дороге»
        убрана. Если OSRM не ответил — как без OSRM.
  v63 — «Переменчивость» (без OSRM): отрезок строится из случайной цепочки
        «прямо / дуга влево / дуга вправо», повороты чаще чередуются змейкой.
        При включённом OSRM «Извилистость» и «Переменчивость» серые.
  v62 — выдача geo при старте: если первая попытка не прошла, сразу делается то
        же, что два нажатия ➤ (отзыв + закрытие dnconsole + выдача), до 3 раз.
  v61 — исправлено зависание выдачи geo при старте: ответ dnconsole читается из
        временного файла (раньше канал вывода держал поднятый adb-сервер, и
        скрипт ждал вечно). Попытки подключения к adb пишутся в лог.
  v60 — время в каждой строке лога; звуки geo-разрешения: выдано / отозвано /
        ошибка adb.
  v59 — повтор команд geo-разрешения и при «device offline» (свежий adb-сервер:
        сначала «not found», затем «offline», затем готов) — каждые 0.5 с, до 20 с.
  v58 — geo-разрешение: в лог пишется ответ adb при ошибке («НЕ выдано: …»)
        вместо безусловного «выдано»; вызов ограничен 15 с; кнопка ➤ работает
        в фоне (окно не подвисает).
  v57 — основа v54 (изменения v55–v56 откатаны). Команды geo-разрешения
        повторяются каждые 0.5 с (до 6 раз), если adb ответил «device not found»
        (свежезапущенный adb-сервер ещё не нашёл эмулятор). Версия в заголовке.
  v54 — эмулятор определяется один раз при запуске программы (найденные папка
        и индекс подставляются в настройки); проверка на лету и галка убраны.
  v53 — автоопределение запущенного LDPlayer по процессу dnplayer.exe.
  v52 — основа v49 («Бродить по дорожкам» из v50–v51 убрано: Overpass
        нестабилен). Точка из буфера вне видимой части — карта отдаляется.
        ПКМ по 🏠: показать дом на карте (50 м), показать/скрыть карту, поверх
        всех окон — кнопки 🗺 и 📌 убраны. В настройках вместо 📍⏸ — 📶 частота.
  v49 — стили карты: Схема → Тёмная CARTO → Тёмная OSM → OSM → Voyager
        (инвертированная OSM снова отдельным стилем; по умолчанию OSM);
        группы настроек сворачиваются кликом по заголовку.
  v48 — стиль карты CARTO Voyager (с ключом); «Крупные подписи CARTO» —
        тайлы @2x на уровень мельче, подписи и дороги вдвое крупнее;
        «Яркость тёмной CARTO» 0–3; приглушение 0–3 действует и на Voyager.
  v47 — «Тёмная» карта — CARTO Dark Matter по API-ключу (поле в настройках,
        группа «Карта»); без ключа — как раньше, инвертированная OSM.
  v46 — «📋 Собирать точки из буфера»: каждая новая скопированная координата
        (или ссылка Яндекс.Карт с pt=/ll=) становится следующей точкой маршрута;
        звук на каждую точку и на финиш (конец маршрута, новый дом).
  v45 — маршруты сохраняются отдельными GPX-файлами в папку routes;
        «Загрузить» открывает GPX и GeoJSON (маршрут, метки, треки, линии;
        длинные треки прореживаются). Пункт «Удалить» убран.
  v44 — меню карты без подменю «Смена домашней точки»: без точек —
        «Сюда маршрутом / мгновенно», с точками — маршрут по точкам (и для
        одной точки). Последняя точка маршрута доводится точно до места клика.
        Следы при смене дома с карты не стираются.
  v43 — сглаженные маркеры карты (Pillow, рисуются с запасом ×4 и
        уменьшаются): позиция, дом, точки маршрута; метка выбора ПКМ —
        красный прицел (кольцо с рисками).
  v42 — цвета следов: текущий — ярко-фиолетовый, этапы текущего цикла —
        бледно-синие, прошлые циклы — бледно-серые; точка позиции красная с
        белой обводкой, точка выбора ПКМ — красное кольцо; 📶 и 💨 поменяны.
  v41 — новые значения по умолчанию; авто-масштаб карты не крупнее уровня
        тайлов 17 (линейка ≈50 м); точки маршрута не запоминаются между
        запусками и очищаются после прохождения маршрута (нумерация с 1).
  v40 — значок окна/панели задач/exe как в остальных скриптах проекта
        (icon.ico/icon.png или вшитый в exe), команды сборки PyInstaller и
        Nuitka в шапке; папка программы для Nuitka onefile — рядом с exe.
  v39 — маршрут по точкам: точки ставятся ПКМ-меню или Ctrl+ЛКМ, двигаются
        перетаскиванием; «Пройти маршрутом» / «В первую точку мгновенно»,
        «По кругу»; правка точек на лету; последняя точка становится домом.
        Своя пауза в точках маршрута; сохранение/загрузка маршрутов по имени
        (wander_routes.json).
  v38 — смена дома из меню карты не меняет вид (тот же фрагмент и масштаб);
        исправлено: переезд на новый дом, начатый во время «⏪ Домой», шёл по
        прямой, а не по OSRM; маршрут переезда теперь доводится точно до дома.
  v37 — 📌 «поверх всех окон» перенесена в главное окно (из настроек убрана);
        ПКМ ставит красную точку в месте клика, меню открывается чуть ниже;
        пункты смены дома: «🧭 Маршрутом» / «⚡ Мгновенно».
  v36 — ПКМ по карте: «🏠 Смена домашней точки» → Ехать / Телепорт (в точку
        клика), «Очистить траектории» (остаются предпоследняя и текущая).
        В настройках кнопка 📌 — окно настроек поверх всех окон.
  v35 — CARTO требует API-ключ, поэтому «Тёмная» теперь строится из тех же
        тайлов OSM (инверсия + поворот оттенка); кэш tiles/dark удаляется.
        Колёсико — зум к курсору, ЛКМ — перетаскивание, «Авто» / двойной
        клик — вернуть автоподбор. Уровень приглушения OSM 0–3 в настройках.
  v34 — подложка мини-карты из тайлов: тёмная CARTO Dark Matter или
        приглушённая OpenStreetMap (переключатель в углу карты: схема / тёмная /
        OSM). Тайлы качаются в фоне и кэшируются на диск (папка tiles).
        Нужен Pillow (pip install pillow); без него остаётся схема.
        Версия убрана из заголовка окна (она в имени файла).
  v33 — имитация акселерометра через ldconsole call.gravity: шаги пешком
        (частота и сила от скорости), разгон/торможение/повороты для авто и
        байка, лёгкий дрейф позы на стоянке. Отдельный поток, своя частота.
  v32 — радиус: колёсико шаг 1 м (Shift — 5 м), допускается 0 м (стоянка
        на доме без спама вызовов dnconsole).
  v31 — след прошлого цикла приглушается поэтапно: когда этап повторяется
        в новом цикле, бледнеет только его предыдущий проход.
  v30 — след на карте: текущий отрезок фиолетовый, прошлые этапы текущего
        цикла синие, предыдущие циклы не стираются, а рисуются приглушённо;
        под скорость в статусе зарезервировано место (123/456).
  v29 — Enter в поле координат применяет их (старт или смена дома); поле
        короче; из статуса убран номер этапа; след на карте хранится по
        этапам и стирается, когда тот же этап начинается в следующем цикле.
  v28 — панель текущего отрезка над логом (этап, тип пути, фактическая длина
        с учётом изгибов, пройдено/осталось, полоса прогресса); из лога убраны
        консольные строки отрезков/циклов; в лог пишется, что изменилось при
        сохранении настроек; «Задержка geo» крутится с шагом 0.1.
  v27 — компактная шапка: фаза движения — цветом точки (текст убран), без
        общего счёта циклов, поле координат короче, убрана кнопка ⏹;
        окно настроек снова в один столбец.
  v26 — новый дизайн (ttk/clam, как в GrabberCombine/Get_number): шапка со
        статусом, мини-карта с радиусом/маршрутом/следом (перетаскиваемая
        граница с логом), настройки по группам с подсказками и live-применением.
        Движение переписано на модель «по времени»: позиция считается от
        реально прошедшего времени, поэтому заданная скорость соблюдается
        точно при любой задержке dnconsole; вызовы dnconsole не блокируют
        тайминг (пропуск тика, если предыдущий ещё не завершился).
        Вместо трёх конфликтующих параметров (шаг уплотнения, мин. задержка,
        частота запросов) — один: «Частота обновления GPS, Гц».
        Реализм: разгон/торможение, замедление в поворотах, скругление углов
        OSRM, плавные колебания скорости, коррелированный дрейф GPS.
        Без OSRM — извилистые траектории (параметр «Извилистость»).
        Пауза в точках, 0 циклов = бесконечно, кнопка ⏹, исправлен скачок
        позиции после прерванного возврата домой, «Скорость у дома» теперь
        действует на оба домашних отрезка (⏪ и ⏩). Убран неиспользуемый код.
"""

import io
import hashlib
import re
import ctypes
import os
import sys
import json
import math
import time
import random
import tempfile
import shutil
import queue
import bisect
import threading
import subprocess
from collections import deque
from pathlib import Path

import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, ttk, colorchooser

import psutil
import requests

try:
    from PIL import Image, ImageTk, ImageEnhance, ImageOps, ImageDraw
    HAVE_PIL = True
except Exception:                        # без Pillow мини-карта работает как схема
    HAVE_PIL = False

APP_VERSION = 69

# ------------------------------------------------------------------
# Пути, состояние окон
# ------------------------------------------------------------------

IS_WIN = sys.platform == "win32"
IS_NUITKA = "__compiled__" in globals()
FROZEN = bool(getattr(sys, "frozen", False)) or IS_NUITKA   # собран в exe (PyInstaller или Nuitka)
APP_USER_MODEL_ID = "litrom.WandererGUI"


def exe_path():
    """Путь к запущенному exe. Nuitka onefile работает из временной папки,
    а настоящий exe — в sys.argv[0] (или __compiled__.containing_dir)."""
    if getattr(sys, "frozen", False):
        return os.path.abspath(sys.executable)
    p = os.path.abspath(sys.argv[0])
    if IS_NUITKA and not os.path.exists(p) and os.path.exists(p + ".exe"):
        p += ".exe"
    return p


def app_dir():
    if IS_NUITKA:
        d = getattr(globals().get("__compiled__"), "containing_dir", None)
        if d:
            return d
    if FROZEN:
        return os.path.dirname(exe_path())
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = Path(app_dir())
CONFIG_PATH = BASE_DIR / 'wander_config.json'
WINDOW_STATE_PATH = BASE_DIR / 'wanderer_window_state.json'
TILE_CACHE_DIR = BASE_DIR / 'tiles'
ROUTES_DIR = BASE_DIR / 'routes'
SOUND_POINT = r"C:\Windows\Media\Windows Startup.wav"         # точка поймана из буфера
SOUND_FINISH = r"C:\Windows\Media\Windows Print complete.wav" # финиш маршрута / новый дом
SOUND_GEO_ON = r"C:\Windows\Media\Windows Hardware Insert.wav"   # geo-разрешение выдано
SOUND_GEO_OFF = r"C:\Windows\Media\Windows Hardware Remove.wav"  # geo-разрешение отозвано
SOUND_ADB_ERR = r"C:\Windows\Media\Windows Critical Stop.wav"    # adb не подключился


def play_sound(path):
    """Асинхронно проиграть wav (только Windows); нет файла — системный сигнал."""
    if sys.platform != "win32":
        return
    try:
        import winsound
        if os.path.isfile(path):
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        else:
            winsound.MessageBeep()
    except Exception:
        pass


_RE_YA_PARAM = re.compile(r'[?&](pt|ll)=(-?\d+(?:\.\d+)?)(?:,|%2C)(-?\d+(?:\.\d+)?)', re.I)
_RE_LATLON = re.compile(r'(-?\d{1,2}\.\d+)\s*[,;\s]\s*(-?\d{1,3}\.\d+)')


def parse_clip_coord(text):
    """Координата из буфера: «55.75, 37.61» (как копирует Яндекс.Карты) или ссылка
    Яндекс.Карт с pt=/ll= (там порядок долгота,широта). None — не координата."""
    if not text or len(text) > 2000:
        return None
    t = text.strip()
    found = {k.lower(): (float(a), float(b)) for k, a, b in _RE_YA_PARAM.findall(t)}
    if found:
        lon, lat = found.get('pt') or found['ll']
    else:
        m = _RE_LATLON.search(t)
        if not m:
            return None
        lat, lon = float(m.group(1)), float(m.group(2))
    if -90 <= lat <= 90 and -180 <= lon <= 180:
        return round(lat, 6), round(lon, 6)
    return None
CONFIG_WINDOW_STATE_PATH = BASE_DIR / 'wanderer_config_window_state.json'


def _read_json(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_json(path, data):
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        return True
    except Exception:
        return False


# ------------------------------------------------------------------
# Конфигурация
# ------------------------------------------------------------------

OSRM_PROFILE_URLS = {
    'car': "http://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson",
    'foot': "https://routing.openstreetmap.de/routed-foot/route/v1/foot/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson",
    'bike': "https://routing.openstreetmap.de/routed-bike/route/v1/bike/{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson",
}
OSRM_NEAREST_URLS = {
    'car': "http://router.project-osrm.org/nearest/v1/driving/{lon},{lat}?number={n}",
    'foot': "https://routing.openstreetmap.de/routed-foot/nearest/v1/foot/{lon},{lat}?number={n}",
    'bike': "https://routing.openstreetmap.de/routed-bike/nearest/v1/bike/{lon},{lat}?number={n}",
}
PROFILE_LABELS = {'car': 'Авто', 'foot': 'Пешком', 'bike': 'Байк'}
OSRM_ICONS = {'car': '🚗', 'bike': '🚲', 'foot': '🚶'}
OSRM_STYLES = {'car': 'OsrmCar.TButton', 'bike': 'OsrmBike.TButton', 'foot': 'OsrmFoot.TButton'}

# Динамика по профилю: разгон/торможение (м/с²), допустимое боковое
# ускорение в повороте (м/с²) и радиус скругления углов маршрута (м).
PROFILE_DYN = {
    'car':  {'acc': 1.8, 'dec': 2.6, 'lat': 2.2, 'corner': 8.0},
    'bike': {'acc': 0.9, 'dec': 1.6, 'lat': 1.6, 'corner': 4.0},
    'foot': {'acc': 0.7, 'dec': 1.0, 'lat': 1.2, 'corner': 1.5},
}

DEFAULT_CONFIG = {
    'dnconsole_path': str(BASE_DIR / 'dnconsole.exe'),
    'index': 0,
    'geo_permission_granted': 0,
    'geo_permission_delay_s': 0.0,
    'radius_m': 3.0,
    'visits_before_home': 5,
    'walk_cycles': 0,
    'visit_pause_s': 3.0,
    'home_pause_s': 10.0,
    'route_pause_s': 0.0,
    'speed_osrm': 60.0,
    'speed_kmph': 5.0,
    'speed_home': 5.0,
    'update_hz': 2.0,
    'dynamics': 1,
    'speed_jitter_pct': 20.0,
    'gps_jitter_m': 0.3,
    'sensor_enabled': 0,
    'sensor_hz': 20.0,
    'osm_dim': 0.0,
    'carto_key': '',
    'carto_retina': 1,
    'carto_bright': 0.0,
    'osrm_enabled': 0,
    'route_profile': 'car',
    'wiggle': 0.0,
    'variety': 0.0,
    'log_font_family': 'Consolas',
    'log_font_size': 11,
    'log_font_color': '#4e575c',
}

# key: (подпись, тип, мин, макс, шаг колёсика, подсказка)
FIELDS = {
    'dnconsole_path': ("dnconsole.exe", 'path', None, None, None,
                       "Путь к dnconsole.exe из папки LDPlayer. При запуске программы\n"
                       "подставляется папка запущенного эмулятора (dnplayer.exe)."),
    'index': ("Индекс инстанса", 'int', 0, 99, 1,
              "Номер окна LDPlayer (как в мультиоконном менеджере). При запуске\n"
              "подставляется индекс запущенного окна; если их несколько —\n"
              "остаётся этот, если он среди запущенных."),
    'geo_permission_delay_s': ("Задержка geo, с", 'float', 0, 600, 0.1,
                               "Если кнопка ➤ включена — через сколько секунд после старта\n"
                               "повторно выдать Яндекс.Картам права геолокации. 0 = не выдавать."),
    'osrm_enabled': ("Маршруты по дорогам (OSRM)", 'bool', None, None, None,
                     "Блуждание по реальным дорогам через публичный OSRM.\n"
                     "Отрезки «домой» и «из дома» всегда идут напрямую."),
    'route_profile': ("Профиль", 'choice', None, None, None,
                      "Тип маршрутов OSRM и динамика движения (разгон, повороты)."),
    'wiggle': ("Извилистость", 'float', 0, 1, 0.05,
               "Без OSRM — все отрезки; с OSRM — только короткий кусок между домом\n"
               "и ближайшей дорогой. 0 — прямые отрезки, 0.3–0.6 — плавные дуги,\n"
               "1 — заметно петляющий путь. Курс сохраняется между отрезками.\n"
               "С «Переменчивостью» > 0 — сила поворотов (крутизна, угол)."),
    'variety': ("Переменчивость", 'float', 0, 1, 0.05,
                "Без OSRM — все отрезки; с OSRM — только кусок между домом и дорогой.\n"
                "Отрезок собирается из случайной цепочки:\n"
                "прямо / дуга влево / дуга вправо (чаще чередуются змейкой).\n"
                "0 — как раньше (плавная дуга), 0.3–0.6 — 3–4 смены за отрезок,\n"
                "1 — до 6 смен и меньше прямых. Сила поворотов — «Извилистость»."),
    'radius_m': ("Радиус, м", 'float', 0, 50000, 1,
                 "Радиус блуждания вокруг домашней точки. 0 — стоять на доме.\n"
                 "Колёсико — шаг 1 м, с Shift — 5 м."),
    'visits_before_home': ("Точек за цикл", 'int', 0, 100, 1,
                           "Сколько случайных точек посетить, прежде чем вернуться домой."),
    'walk_cycles': ("Циклов (0 = ∞)", 'int', 0, 10000, 1,
                    "После стольких циклов эмулятор закрывается. 0 — без ограничения."),
    'visit_pause_s': ("Пауза в точке, с", 'float', 0, 3600, 1,
                      "Остановка в каждой точке (случайно ±40%). 0 — без остановки."),
    'home_pause_s': ("Пауза дома, с", 'float', 0, 36000, 1,
                     "Стоянка дома в конце каждого цикла."),
    'route_pause_s': ("Пауза в точке маршрута, с", 'float', 0, 3600, 1,
                      "Маршрут по точкам (ПКМ по карте): остановка в каждой точке.\n"
                      "0 — проходить точки без остановки."),
    'speed_osrm': ("Скорость по дорогам, км/ч", 'float', 1, 300, 1,
                   "Скорость на отрезках по дорогам OSRM (точки цикла, маршрут,\n"
                   "новый дом, дорожная часть «домой»/«из дома»). Меняется на лету."),
    'speed_kmph': ("Скорость без OSRM, км/ч", 'float', 1, 300, 1,
                   "Скорость отрезков без OSRM — и когда OSRM выключен,\n"
                   "и когда OSRM не ответил. Меняется на лету."),
    'speed_home': ("Скорость у дома, км/ч", 'float', 1, 300, 1,
                   "Скорость отрезков «⏪ домой» и «⏩ из дома» без OSRM;\n"
                   "с OSRM — только куска между домом и дорогой."),
    'update_hz': ("Частота GPS, Гц", 'float', 0.2, 10, 0.5,
                  "Сколько раз в секунду отправлять координату в эмулятор.\n"
                  "Скорость от частоты НЕ зависит — шаг подбирается сам.\n"
                  "1–2 Гц — как у реального GPS, 3–5 — плавнее маркер.\n"
                  "Если dnconsole не успевает, лишние тики пропускаются."),
    'dynamics': ("Реалистичная динамика", 'bool', None, None, None,
                 "Разгон со старта, торможение к точке и перед поворотами,\n"
                 "плавные колебания скорости. Выкл — постоянная скорость."),
    'speed_jitter_pct': ("Колебание скорости, %", 'float', 0, 50, 1,
                         "Плавное «дыхание» скорости вокруг заданной (при включённой динамике)."),
    'gps_jitter_m': ("Дрейф GPS, м", 'float', 0, 20, 0.1,
                     "Медленный коррелированный дрейф координаты, как у реального\n"
                     "приёмника. Работает и на стоянках. 0 — идеально ровно."),
    'sensor_enabled': ("Имитация акселерометра", 'bool', None, None, None,
                       "Через ldconsole call.gravity (ldconsole.exe рядом с dnconsole).\n"
                       "Пешком — шаги: частота и сила зависят от скорости.\n"
                       "Авто/байк — разгон, торможение, повороты, вибрация.\n"
                       "На стоянке и паузе — лёгкий дрейф позы «телефон в руке».\n"
                       "При выключении возвращается поза по умолчанию."),
    'sensor_hz': ("Частота датчика, Гц", 'float', 5, 50, 1,
                  "Сколько раз в секунду обновлять акселерометр в движении.\n"
                  "Шагомерам нужно ≥15–20. Каждое обновление — запуск ldconsole,\n"
                  "так что больше — выше нагрузка на ПК. На стоянке — раз в ~1.5 с."),
    'carto_key': ("CARTO API key", 'text', None, None, None,
                  "Ключ CARTO Basemaps (carto.com/basemaps/apikey) для стилей карты\n"
                  "«Тёмная CARTO» и «Voyager» (без ключа их нет в переключателе).\n"
                  "Применяется сразу."),
    'carto_retina': ("Крупные подписи CARTO", 'bool', None, None, None,
                     "Стили CARTO: тайлы высокой чёткости (@2x) на уровень мельче,\n"
                     "показанные вдвое крупнее — подписи и дороги в 2 раза крупнее и\n"
                     "чётче, застройка чуть менее подробная."),
    'carto_bright': ("Яркость тёмной CARTO", 'float', 0, 3, 0.5,
                     "Стиль «Тёмная CARTO»: 0 — как есть, 3 — заметно светлее\n"
                     "и контрастнее (дороги и дома лучше видны). Применяется сразу."),
    'osm_dim': ("Приглушение OSM / Voyager", 'float', 0, 3, 0.5,
                "Стили «OSM» и «Voyager»: 0 — как есть, 3 — сильно приглушённый\n"
                "под тёмную тему. Применяется сразу."),
    'log_font_family': ("Шрифт", 'font', None, None, None, "Шрифт лога."),
    'log_font_size': ("Размер", 'int', 6, 30, 1, "Размер шрифта лога."),
    'log_font_color': ("Цвет", 'color', None, None, None, "Основной цвет текста лога."),
}

# шаг колёсика с Shift (по умолчанию — шаг × 10)
SHIFT_STEP = {'radius_m': 5}

LAYOUT = [
    # (заголовок группы, ключи)
    ("Эмулятор", ['dnconsole_path', 'index', 'geo_permission_delay_s']),
    ("Маршрут", ['osrm_enabled', 'route_profile', 'wiggle', 'variety']),
    ("Блуждание", ['radius_m', 'visits_before_home', 'walk_cycles', 'visit_pause_s', 'home_pause_s',
                    'route_pause_s']),
    ("Движение", ['speed_osrm', 'speed_kmph', 'speed_home', 'update_hz', 'dynamics', 'speed_jitter_pct', 'gps_jitter_m']),
    ("Датчик", ['sensor_enabled', 'sensor_hz']),
    ("Карта", ['carto_key', 'carto_retina', 'carto_bright', 'osm_dim']),
    ("Лог", ['log_font_family', 'log_font_size', 'log_font_color']),
]


# ------------------------------------------------------------------
# Файлы маршрутов: запись GPX, чтение GPX / GeoJSON
# ------------------------------------------------------------------

ROUTE_MAX_PTS = 200


def _xml_esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def save_route_gpx(path, name, points, loop):
    """Маршрут — <rte>/<rtept>; «по кругу» — в стандартном поле <type>."""
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<gpx version="1.1" creator="Wanderer" xmlns="http://www.topografix.com/GPX/1/1">',
             '  <rte>', f'    <name>{_xml_esc(name)}</name>']
    if loop:
        lines.append('    <type>loop</type>')
    for i, (lat, lon) in enumerate(points, 1):
        lines.append(f'    <rtept lat="{lat:.7f}" lon="{lon:.7f}"><name>{i}</name></rtept>')
    lines += ['  </rte>', '</gpx>', '']
    Path(path).write_text('\n'.join(lines), encoding='utf-8')


def simplify_path(pts, tol=5.0, max_pts=ROUTE_MAX_PTS):
    """Дуглас–Пекер в метрах: остаются точки, где путь отклоняется больше tol.
    Если всё равно больше max_pts — допуск растёт."""
    if len(pts) < 3:
        return list(pts)
    proj = LocalProj(*pts[0])
    xy = [proj.to_xy(*p) for p in pts]

    def dp(tolerance):
        keep = [False] * len(xy)
        keep[0] = keep[-1] = True
        stack = [(0, len(xy) - 1)]
        while stack:
            i0, i1 = stack.pop()
            (x0, y0), (x1, y1) = xy[i0], xy[i1]
            dx, dy = x1 - x0, y1 - y0
            seg = math.hypot(dx, dy)
            best, bi = -1.0, None
            for i in range(i0 + 1, i1):
                px, py = xy[i]
                d = (abs(dy * (px - x0) - dx * (py - y0)) / seg) if seg > 1e-9 else math.hypot(px - x0, py - y0)
                if d > best:
                    best, bi = d, i
            if bi is not None and best > tolerance:
                keep[bi] = True
                stack += [(i0, bi), (bi, i1)]
        return [p for p, k in zip(pts, keep) if k]

    out = dp(tol)
    while len(out) > max_pts:
        tol *= 1.5
        out = dp(tol)
    return out


def _closed(pts):
    return len(pts) > 3 and haversine(*pts[0], *pts[-1]) < 1.0


def load_route_file(path):
    """→ (точки [(lat, lon)], по кругу, исходное число точек, прорежено ли)."""
    p = Path(path)
    text = p.read_text(encoding='utf-8-sig', errors='replace')
    if p.suffix.lower() == '.gpx' or text.lstrip().startswith('<'):
        return _load_gpx(text)
    return _load_geojson(json.loads(text))


def _load_gpx(text):
    import xml.etree.ElementTree as ET
    root = ET.fromstring(text)

    def tag(e):
        return e.tag.rsplit('}', 1)[-1]

    def ll(e):
        return float(e.get('lat')), float(e.get('lon'))

    for rte in (e for e in root.iter() if tag(e) == 'rte'):
        pts = [ll(e) for e in rte if tag(e) == 'rtept']
        if pts:
            loop = any(tag(e) == 'type' and (e.text or '').strip().lower() == 'loop' for e in rte)
            return pts, loop, len(pts), False
    wpts = [ll(e) for e in root if tag(e) == 'wpt']
    if wpts:
        return wpts, False, len(wpts), False
    trk = [ll(e) for e in root.iter() if tag(e) == 'trkpt']
    if trk:
        loop = _closed(trk)
        pts = simplify_path(trk[:-1] if loop else trk)
        return pts, loop, len(trk), True
    raise ValueError("в GPX нет точек маршрута, меток или трека")


def _load_geojson(data):
    geoms = []

    def walk(o):
        t = o.get('type') if isinstance(o, dict) else None
        if t == 'FeatureCollection':
            for f in o.get('features', []):
                walk(f)
        elif t == 'Feature':
            if o.get('geometry'):
                g = dict(o['geometry'])
                g['_loop'] = bool((o.get('properties') or {}).get('loop'))
                geoms.append(g)
        elif t == 'GeometryCollection':
            for g in o.get('geometries', []):
                walk(g)
        elif t:
            geoms.append(o)

    walk(data)
    for g in geoms:                                  # первая линия — это маршрут
        if g.get('type') in ('LineString', 'MultiLineString'):
            lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
            raw = [(float(c[1]), float(c[0])) for line in lines for c in line]
            if len(raw) < 1:
                continue
            loop = g.get('_loop', False) or _closed(raw)
            if _closed(raw):
                raw = raw[:-1]
            pts = simplify_path(raw)
            return pts, loop, len(raw), len(pts) < len(raw)
    pts = []
    for g in geoms:                                  # иначе — все точки по порядку
        if g.get('type') == 'Point':
            c = g['coordinates']
            pts.append((float(c[1]), float(c[0])))
        elif g.get('type') == 'MultiPoint':
            pts += [(float(c[1]), float(c[0])) for c in g['coordinates']]
    if pts:
        return pts, False, len(pts), False
    raise ValueError("в GeoJSON нет линий или точек")


def is_valid_dnconsole(p):
    try:
        return bool(p) and os.path.isfile(p) and p.lower().endswith('dnconsole.exe')
    except Exception:
        return False


def search_ldplayer_on_drives(prioritized=('G', 'D', 'E', 'H')):
    def scan(drive):
        for sub in ('LDPlayer64', 'LDPlayer9'):
            test = f"{drive}:\\LDPlayer\\{sub}\\dnconsole.exe"
            if os.path.isfile(test):
                return test
        base = f"{drive}:\\LDPlayer"
        if os.path.isdir(base):
            for root, _dirs, files in os.walk(base):
                if "dnconsole.exe" in files:
                    return os.path.join(root, "dnconsole.exe")
        return None

    order = list(prioritized) + [chr(c) for c in range(ord('C'), ord('Z') + 1) if chr(c) not in prioritized]
    for d in order:
        found = scan(d)
        if found:
            return found
    return None


def load_config():
    raw = _read_json(CONFIG_PATH)
    # миграция с v25: target_frequency -> update_hz
    if 'update_hz' not in raw and float(raw.get('target_frequency', 0) or 0) > 0:
        raw['update_hz'] = raw['target_frequency']
    # v66: новая скорость по дорогам — сначала равна прежней скорости
    if 'speed_osrm' not in raw and 'speed_kmph' in raw:
        raw['speed_osrm'] = raw['speed_kmph']

    cfg = {}
    for k, default in DEFAULT_CONFIG.items():
        v = raw.get(k, default)
        try:
            if isinstance(default, float):
                v = float(v)
            elif isinstance(default, int):
                v = int(float(v))
            else:
                v = str(v)
        except Exception:
            v = default
        cfg[k] = v

    if cfg['route_profile'] not in OSRM_PROFILE_URLS:
        cfg['route_profile'] = 'car'
    for k in ('osrm_enabled', 'dynamics', 'geo_permission_granted', 'sensor_enabled', 'carto_retina'):
        cfg[k] = 1 if cfg[k] else 0

    if not is_valid_dnconsole(cfg['dnconsole_path']):
        side = str(BASE_DIR / 'dnconsole.exe')
        if is_valid_dnconsole(side):
            cfg['dnconsole_path'] = side
        elif os.name == 'nt':
            found = search_ldplayer_on_drives()
            if found:
                cfg['dnconsole_path'] = found
    return cfg


def save_config(cfg):
    return _write_json(CONFIG_PATH, {k: cfg.get(k, v) for k, v in DEFAULT_CONFIG.items()})


# ------------------------------------------------------------------
# Геометрия
# ------------------------------------------------------------------

EARTH_R = 6371000.0
M_PER_DEG = math.pi / 180.0 * EARTH_R


def haversine(lat1, lon1, lat2, lon2):
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return EARTH_R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def wrap_angle(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class LocalProj:
    """Локальная плоская проекция (метры: x — восток, y — север) вокруг точки.
    На масштабах блуждания (до десятков км) погрешность пренебрежима."""

    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.ky = M_PER_DEG
        self.kx = M_PER_DEG * max(0.01, math.cos(math.radians(lat0)))

    def to_xy(self, lat, lon):
        return (lon - self.lon0) * self.kx, (lat - self.lat0) * self.ky

    def to_ll(self, x, y):
        return self.lat0 + y / self.ky, self.lon0 + x / self.kx


def path_len(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def round_corners(pts, r):
    """Скругляет углы ломаной дугами (квадратичная кривая Безье) радиусом ~r.
    Так «машина» не разворачивается мгновенно на перекрёстке."""
    if r <= 0 or len(pts) < 3:
        return list(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        ax, ay, bx, by = x1 - x0, y1 - y0, x2 - x1, y2 - y1
        l1, l2 = math.hypot(ax, ay), math.hypot(bx, by)
        if l1 < 1e-6 or l2 < 1e-6:
            continue
        ang = abs(wrap_angle(math.atan2(bx, by) - math.atan2(ax, ay)))
        cut = min(r * math.tan(min(ang, 2.8) / 2), l1 * 0.45, l2 * 0.45) if ang >= 0.2 else 0.0
        if cut < 0.3:
            out.append((x1, y1))
            continue
        sx, sy = x1 - ax / l1 * cut, y1 - ay / l1 * cut
        ex, ey = x1 + bx / l2 * cut, y1 + by / l2 * cut
        k = max(2, min(12, int(cut * ang) + 1))
        for j in range(k + 1):
            t = j / k
            u = 1 - t
            out.append((u * u * sx + 2 * u * t * x1 + t * t * ex,
                        u * u * sy + 2 * u * t * y1 + t * t * ey))
    out.append(pts[-1])
    return out


def wander_path(tx, ty, heading0, wiggle, center, radius, min_turn_r, rng, step=2.0, variety=0.0):
    """Извилистый путь из (0,0) в (tx,ty): «рулевая» модель.
    Курс плавно тянется к цели, на него накладывается случайная кривизна
    (процесс Орнштейна–Уленбека), радиус поворота ограничен снизу
    (min_turn_r — зависит от скорости, чтобы путь был «проезжаемым»).
    Если путь уходит за 1.1·радиус от дома — мягко заворачивает обратно.
    variety > 0: вместо плавной случайной кривизны — цепочка манёвров «прямо /
    дуга влево / дуга вправо» случайной длины; поворот чаще меняет сторону
    (змейка). Число манёвров на отрезок — 2…6 по variety, сила поворотов — wiggle."""
    d0 = math.hypot(tx, ty)
    w = max(0.0, min(1.0, wiggle))
    var = max(0.0, min(1.0, variety))
    if (w <= 0 and var <= 0) or d0 < 4:
        return [(0.0, 0.0), (tx, ty)]

    r_min = max(4.0 + 30.0 * (1.0 - w), min_turn_r)
    man = None
    if var > 0:
        step = max(0.5, min(step, d0 / 25.0))
        strength = max(w, 0.35)               # без извилистости повороты всё же заметны
        r_min = max(2.0, min_turn_r)
        n_mean = 2.0 + 4.0 * var
        man = {'left': 0.0, 'k': 0.0, 'side': 0,
               'len': max(d0 * 1.3 / n_mean, 3.0 * step)}

        def next_piece():
            L = man['len'] * rng.uniform(0.5, 1.5)
            man['left'] = L
            if rng.random() < 0.35 - 0.15 * var:          # прямой участок
                man['k'] = 0.0
                return
            side = man['side']
            if side == 0:
                side = rng.choice((-1, 1))
            elif rng.random() < 0.7:                      # чаще в другую сторону — змейка
                side = -side
            man['side'] = side
            ang = math.radians(rng.uniform(15.0, 15.0 + 75.0 * strength))
            man['k'] = side * min(ang / L, 0.8 / r_min)   # не круче, чем позволяет скорость
    tau = 20.0                                # м — «память» случайной кривизны
    om_std = 0.05 * w                         # рад/м — типичная случайная кривизна
    om_sigma = om_std * math.sqrt(2.0 / tau)
    base_pull = 0.012 + 0.05 * (1.0 - w) if man is None else 0.01

    if heading0 is None:
        h = math.atan2(tx, ty) + rng.gauss(0, 0.5 * w)
    else:
        h = heading0
    x = y = 0.0
    om = rng.gauss(0, om_std)
    pts = [(0.0, 0.0)]
    trav = 0.0
    # запас на разворот: при большой скорости радиус поворота r_min велик
    max_trav = d0 * (1.6 + 3.0 * max(w, var)) + 40.0 + 2.0 * math.pi * r_min
    cx, cy = center

    while True:
        dx, dy = tx - x, ty - y
        rem = math.hypot(dx, dy)
        if rem <= (step * 1.5 if man is None else max(step * 1.5, 1.5)) or trav > max_trav:
            break
        err = wrap_angle(math.atan2(dx, dy) - h)
        prog = trav / max_trav
        pull = base_pull * (1.0 + 4.0 * prog) + 1.2 / max(rem, 6.0 if man is None else 2.0)
        if man is None:
            om += -om * step / tau + om_sigma * math.sqrt(step) * rng.gauss(0, 1)
            if prog > 0.5:                    # путь затянулся — случайность гасится, курс к цели
                om *= max(0.0, 1.0 - (prog - 0.5) / 0.2)
        elif rem < max(man['len'], 4.0) or trav > d0 * (1.0 + var) + 10.0:
            om = 0.0                          # финиш отрезка — без манёвров, прямо к цели
        else:
            if man['left'] <= 0:
                next_piece()
            man['left'] -= step
            om = man['k']
        if radius > 0 and man is not None and math.hypot(x - cx, y - cy) > radius:
            om = 0.0                          # за радиусом манёвры не уводят дальше
        dh = (pull * err + om) * step

        if radius > 0:
            rc = math.hypot(x - cx, y - cy)
            lim = 1.1 if man is None else 1.0
            if rc > radius * lim:
                back = wrap_angle(math.atan2(cx - x, cy - y) - h)
                gain = 0.15 if man is None else 0.12 * radius / max(radius, 1.0) + 0.5 / max(radius, 1.0)
                dh += gain * (rc / radius - lim + 0.1 * (man is not None)) * back * step

        kmax = 1.0 / min(r_min, max(rem / 2.5, 2.0))
        dh = max(-kmax * step, min(kmax * step, dh))
        h = wrap_angle(h + dh)
        x += step * math.sin(h)
        y += step * math.cos(h)
        trav += step
        pts.append((x, y))
    pts.append((tx, ty))
    return pts


class Track:
    """Маршрут отрезка в локальных метрах: интерполяция по пройденной
    дистанции и ограничения скорости в вершинах (по кривизне)."""

    def __init__(self, proj, pts, a_lat, mode, fast=None):
        self.proj = proj
        self.mode = mode
        self.fast = fast                       # (s0, s1): участок по дорогам с обычной скоростью
        clean = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) >= 0.05:
                clean.append(p)
        if len(clean) == 1:
            clean.append(clean[0])
        self.x = [p[0] for p in clean]
        self.y = [p[1] for p in clean]
        n = len(clean)
        self.cum = [0.0]
        for i in range(1, n):
            self.cum.append(self.cum[-1] + math.hypot(self.x[i] - self.x[i - 1], self.y[i] - self.y[i - 1]))
        self.length = self.cum[-1]

        self.vlim = [float('inf')] * n
        for i in range(1, n - 1):
            lp = self.cum[i] - self.cum[i - 1]
            ln = self.cum[i + 1] - self.cum[i]
            if lp <= 0 or ln <= 0:
                continue
            a1 = math.atan2(self.x[i] - self.x[i - 1], self.y[i] - self.y[i - 1])
            a2 = math.atan2(self.x[i + 1] - self.x[i], self.y[i + 1] - self.y[i])
            ang = abs(wrap_angle(a2 - a1))
            if ang < 1e-3:
                continue
            rad = max((lp + ln) / 2.0, 0.5) / ang
            self.vlim[i] = math.sqrt(a_lat * rad)
        self.vlim[-1] = 0.0

    def _seg(self, s):
        return max(0, min(bisect.bisect_right(self.cum, s) - 1, len(self.cum) - 2))

    def at(self, s):
        i = self._seg(s)
        seg = self.cum[i + 1] - self.cum[i]
        if seg <= 0:
            return self.x[i], self.y[i], None
        f = max(0.0, min(1.0, (s - self.cum[i]) / seg))
        dx, dy = self.x[i + 1] - self.x[i], self.y[i + 1] - self.y[i]
        return self.x[i] + dx * f, self.y[i] + dy * f, math.atan2(dx, dy)

    def allowed_speed(self, s, vc, dec):
        """Максимальная скорость сейчас, чтобы успеть затормозить до всех
        ограничений впереди (повороты, конечная точка)."""
        v = vc
        reach = vc * vc / (2 * dec) + 3.0
        j = self._seg(s) + 1
        n = len(self.cum)
        while j < n:
            ds = self.cum[j] - s
            if ds > reach:
                break
            vl = self.vlim[j]
            if vl < v:
                v = min(v, math.sqrt(vl * vl + 2 * dec * max(ds, 0.0)))
            j += 1
        return v

    def latlon_preview(self, max_pts=400):
        n = len(self.x)
        step = max(1, math.ceil(n / max_pts))
        idx = list(range(0, n, step))
        if idx[-1] != n - 1:
            idx.append(n - 1)
        return [self.proj.to_ll(self.x[i], self.y[i]) for i in idx]


# ------------------------------------------------------------------
# Утилиты
# ------------------------------------------------------------------

def fmt_m(meters):
    return f"{meters:.0f} м" if meters < 1000 else f"{meters / 1000.0:.2f} км"


def fmt_time(seconds):
    secs = int(round(max(0.0, seconds)))
    if secs < 3600:
        return f"{secs // 60:02d}:{secs % 60:02d}"
    return f"{secs // 3600}:{secs % 3600 // 60:02d}:{secs % 60:02d}"


def digits_to_emoji(n):
    return {1: '➊', 2: '➋', 3: '➌', 4: '➍', 5: '➎', 6: '➏', 7: '➐', 8: '➑', 9: '➒', 10: '➓'}.get(n, str(n))


def photon_search(query, lat=None, lon=None, limit=8):
    """Поиск адресов и мест (Photon, данные OSM): [(подпись, (lat, lon), название)]."""
    params = {'q': query, 'limit': limit}
    if lat is not None:
        params.update(lat=lat, lon=lon)            # ближе к виду карты — выше в списке
    resp = requests.get("https://photon.komoot.io/api/", params=params,
                        headers={"User-Agent": "wanderer-gui/%d" % APP_VERSION}, timeout=6)
    resp.raise_for_status()
    out, seen = [], set()
    for ft in resp.json().get('features', []):
        p = ft.get('properties', {})
        lon_, lat_ = ft['geometry']['coordinates'][:2]
        street = " ".join(x for x in (p.get('street'), p.get('housenumber')) if x)
        name = p.get('name') or street or p.get('city') or "?"
        rest = [x for x in (street, p.get('district'), p.get('city') or p.get('county'), p.get('state'))
                if x and x != name]
        label = name + (" — " + ", ".join(dict.fromkeys(rest)) if rest else "")
        if label not in seen:
            seen.add(label)
            out.append((label, (round(lat_, 6), round(lon_, 6)), name))
    return out


def reverse_geocode(lat, lon):
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"format": "jsonv2", "lat": lat, "lon": lon, "addressdetails": 1, "accept-language": "ru"},
            headers={"User-Agent": "wanderer-gui/%d" % APP_VERSION}, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        addr = data.get("address", {})
        parts = []
        street = addr.get("road") or addr.get("pedestrian") or addr.get("footway")
        if street:
            house = addr.get("house_number")
            parts.append(f"{street} {house}" if house else street)
        city = addr.get("city") or addr.get("town") or addr.get("village") or addr.get("hamlet")
        if city:
            parts.append(city)
        return ", ".join(parts) if parts else data.get("display_name")
    except Exception:
        return None


def _hidden_kwargs():
    if os.name != 'nt':
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    return {'creationflags': subprocess.CREATE_NO_WINDOW, 'startupinfo': si}


def run_cmd(cmd, **kwargs):
    for k, v in _hidden_kwargs().items():
        kwargs.setdefault(k, v)
    return subprocess.run(cmd, **kwargs)


GEO_PERMISSION_PACKAGE = "ru.yandex.yandexmaps"
GEO_PERMISSIONS = ("android.permission.ACCESS_FINE_LOCATION", "android.permission.ACCESS_COARSE_LOCATION")


def find_emulators():
    """Запущенные окна LDPlayer: [(папка, индекс)] по процессам dnplayer.exe."""
    found = []
    for p in psutil.process_iter(["name", "exe", "cmdline"]):
        try:
            if (p.info["name"] or "").lower() == "dnplayer.exe" and p.info["exe"]:
                m = re.search(r"index=(\d+)", " ".join(p.info["cmdline"] or []))
                found.append((Path(p.info["exe"]).parent, int(m.group(1)) if m else 0))
        except Exception:
            continue
    return found


def detect_emulator(cfg):
    """Запущенный LDPlayer: (путь к консоли, индекс) или None. Из нескольких окон —
    окно с индексом из настроек, если оно запущено, иначе первое."""
    emus = find_emulators()
    if not emus:
        return None
    want = int(cfg.get('index', 0))
    folder, index = next((e for e in emus if e[1] == want), emus[0])
    console = next((folder / n for n in ("dnconsole.exe", "ldconsole.exe")
                    if (folder / n).exists()), None)
    return (str(console), index) if console else None


def _run_output(cmd, timeout=15):
    """Запуск с выводом во временный файл → (код или None при таймауте, вывод).
    Не через канал (PIPE): adb-сервер, поднятый dnconsole, наследует канал и держит его
    открытым — чтение ответа тогда ждёт вечно, хотя сама команда давно завершилась."""
    with tempfile.TemporaryFile() as f:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                             **_hidden_kwargs())
        try:
            code = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            code = None
        f.seek(0)
        return code, f.read().decode('utf-8', 'replace').strip()


def send_geo_permission_commands(dnconsole, index, grant, log=lambda *a: None, wait=20):
    """pm grant/revoke. Возвращает None при успехе (pm молчит) или текст ошибки adb.
    Свежий adb-сервер первые секунды отвечает «device not found», затем «device offline» —
    повторяем каждые 0.5 с, пока эмулятор не станет доступен (до wait с; 0 — без повторов)."""
    action = 'grant' if grant else 'revoke'
    for perm in GEO_PERMISSIONS:
        cmd = [str(dnconsole), 'adb', '--index', str(index), '--command',
               f'shell pm {action} {GEO_PERMISSION_PACKAGE} {perm}']
        t0 = time.monotonic()
        tries, last = 0, None
        while True:
            tries += 1
            code, out = _run_output(cmd)
            if code is None:
                return "adb не ответил за 15 с"
            waiting = 'not found' in out or 'offline' in out
            if waiting and out != last:
                log(f"   adb: {out}" + (f" — жду ({time.monotonic() - t0:.1f} с)" if wait else ""),
                    'muted')
            last = out
            if not waiting or time.monotonic() - t0 >= wait:
                break
            time.sleep(0.5)
        if tries > 1 and not waiting:
            log(f"   adb: эмулятор доступен ({tries} попыток, {time.monotonic() - t0:.1f} с)", 'muted')
        if out or code != 0:
            return out or f"код {code}"
    return None


def kill_dnconsole_processes():
    if os.name != 'nt':
        return
    ps_cmd = ('Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "dnconsole.exe" } | '
              'ForEach-Object { Stop-Process -Id $_.ProcessId -Force }')
    try:
        run_cmd(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps_cmd], capture_output=True)
    except Exception:
        pass


class LocateSender:
    """Отправка координат через dnconsole locate без блокировки тайминга.
    Одновременно выполняется не больше одного вызова: если предыдущий ещё
    не завершился, обычный тик пропускается (координата всё равно устареет
    к следующему), а «обязательный» (конец отрезка, телепорт) дожидается."""

    def __init__(self, dnconsole, index):
        self.base = [str(dnconsole), 'locate', '--index', str(index), '--LLI']
        self.proc = None
        self.t_start = 0.0
        self.latencies = deque(maxlen=20)
        self.sent = deque(maxlen=60)

    def _busy(self):
        if self.proc is None:
            return False
        if self.proc.poll() is None:
            return True
        self.latencies.append(time.monotonic() - self.t_start)
        self.proc = None
        return False

    def send(self, lat, lon, force=False):
        if self._busy():
            if not force:
                return False
            try:
                self.proc.wait(timeout=5)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self._busy()
        self.proc = subprocess.Popen(self.base + [f"{lon:.7f},{lat:.7f}"],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, **_hidden_kwargs())
        self.t_start = time.monotonic()
        self.sent.append(self.t_start)
        return True

    def rate(self, window=4.0):
        now = time.monotonic()
        recent = [t for t in self.sent if now - t <= window]
        if len(recent) < 2:
            return 0.0
        return (len(recent) - 1) / max(now - recent[0], 1e-3)

    def latency(self):
        if len(self.latencies) < 6:
            return None
        return sorted(self.latencies)[len(self.latencies) // 2]

    def close(self):
        if self.proc is not None:
            try:
                self.proc.wait(timeout=3)
            except Exception:
                pass


GRAVITY_BASE = (0.1, 9.5, 2.5)   # поза LDPlayer по умолчанию (телефон в руке с наклоном)


class SensorThread(threading.Thread):
    """Имитация акселерометра (ldconsole action --key call.gravity --value x,y,z).
    Оси устройства: x — вправо, y — вверх по экрану, z — из экрана.
    Показание = гравитация (вверх) + собственное ускорение телефона."""

    def __init__(self, worker, console, index):
        super().__init__(daemon=True)
        self.w = worker
        self.cmd = [str(console), 'action', '--index', str(index), '--key', 'call.gravity', '--value']
        self.proc = None
        self.rng = random.Random()
        self.pitch = self.roll = 0.0          # медленный дрейф позы, рад
        self.af = self.al = 0.0               # сглаженные продольное/боковое ускорения (авто)
        self.env = 0.0                        # огибающая шагов 0..1
        self.phi = 0.0                        # фаза шагов
        self.cad = 1.8                        # шагов в секунду

    def _send(self, vec, force=False):
        if self.proc is not None and self.proc.poll() is None:
            if not force:
                return
            try:
                self.proc.wait(timeout=3)
            except Exception:
                pass
        x, y, z = vec
        self.proc = subprocess.Popen(self.cmd + [f"{x:.2f},{y:.2f},{z:.2f}"],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, **_hidden_kwargs())

    def _pose(self):
        bx, by, bz = GRAVITY_BASE
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)       # наклон вокруг x
        y, z = by * cp - bz * sp, by * sp + bz * cp
        cr, sr = math.cos(self.roll), math.sin(self.roll)         # крен вокруг z
        return bx * cr - y * sr, bx * sr + y * cr, z

    def run(self):
        last = time.monotonic()
        next_still = 0.0
        announced = False
        while not self.w.stop_event.is_set():
            cfg = self.w.shared_cfg.get()
            if not cfg['sensor_enabled']:
                if announced:
                    self._send(GRAVITY_BASE, force=True)
                    self.w.log("📳 Имитация акселерометра выключена.", 'muted')
                    announced = False
                self.w.stop_event.wait(0.5)
                last = time.monotonic()
                continue
            if not announced:
                announced = True
                self.w.log(f"📳 Имитация акселерометра: {cfg['sensor_hz']:g} Гц.", 'muted')

            now = time.monotonic()
            dt = min(max(now - last, 0.0), 0.5)
            last = now
            hz = max(5.0, min(50.0, float(cfg['sensor_hz'])))

            m = self.w.motion
            fresh = m is not None and now - m[0] < max(1.5, 2.5 / max(0.2, float(cfg['update_hz'])))
            v, a, om = (m[1], m[2], m[3]) if fresh else (0.0, 0.0, 0.0)
            walking = cfg['route_profile'] == 'foot'
            moving = v > 0.2

            # дрейф позы (Орнштейн–Уленбек, ~2°, τ 5 с); в движении чуть сильнее
            sig = math.radians(3.0 if moving else 1.5)
            for attr in ('pitch', 'roll'):
                cur = getattr(self, attr)
                cur += -cur * dt / 5.0 + sig * math.sqrt(2 * dt / 5.0) * self.rng.gauss(0, 1)
                setattr(self, attr, cur)

            gx, gy, gz = self._pose()
            gn = math.sqrt(gx * gx + gy * gy + gz * gz)
            ux, uy, uz = gx / gn, gy / gn, gz / gn                   # «вверх» в осях телефона
            fx, fy, fz = 0.0, uz, -uy                                # «вперёд» (по ходу движения)

            k = min(1.0, dt / 0.6)
            if walking:
                self.af += (0.0 - self.af) * k
                self.al += (0.0 - self.al) * k
            else:
                self.af += (a - self.af) * k
                self.al += (v * om - self.al) * k                    # центростремительное, вправо = +x

            self.env += ((1.0 if walking and moving else 0.0) - self.env) * min(1.0, dt / 0.5)
            if walking and moving:
                self.cad = max(1.3, min(2.4, v / 0.72))
            self.phi = (self.phi + 2 * math.pi * self.cad * dt) % (4 * math.pi)
            amp = max(1.5, min(5.0, 1.2 + 1.6 * v)) * self.env
            a_up = amp * (math.sin(self.phi) + 0.35 * math.sin(2 * self.phi + 0.6))
            a_fw = 0.45 * amp * math.sin(self.phi + 1.3) + self.af
            a_rt = 0.3 * amp * math.sin(self.phi / 2) + self.al

            vib = (0.04 + 0.012 * v) if (moving and not walking) else 0.03
            vec = [g + a_up * u + a_fw * f + self.rng.gauss(0, vib)
                   for g, u, f in ((gx, ux, fx), (gy, uy, fy), (gz, uz, fz))]
            vec[0] += a_rt

            active = moving or self.env > 0.02 or abs(self.af) > 0.05 or abs(self.al) > 0.05
            if active:
                self._send(vec)
                self.w.stop_event.wait(1.0 / hz)
            else:
                if now >= next_still:
                    self._send(vec)
                    next_still = now + 1.5
                self.w.stop_event.wait(0.2)

        if announced:
            self._send(GRAVITY_BASE, force=True)
            try:
                self.proc.wait(timeout=3)
            except Exception:
                pass


class SharedConfig:
    def __init__(self, cfg):
        self._lock = threading.RLock()
        self._cfg = cfg.copy()

    def get(self):
        with self._lock:
            return self._cfg.copy()

    def update(self, **kwargs):
        with self._lock:
            self._cfg.update(kwargs)


# ------------------------------------------------------------------
# Рабочий поток движения
# ------------------------------------------------------------------

class WandererWorker(threading.Thread):
    def __init__(self, shared_cfg, home, msg_queue):
        super().__init__(daemon=True)
        self.shared_cfg = shared_cfg
        self.msg_queue = msg_queue
        self.home = tuple(home)               # меняется сразу по запросу «1»
        self.pos = tuple(home)                # истинная позиция (без дрейфа GPS)
        self.heading = None
        self.noise = [0.0, 0.0]
        self.speed_factor = 1.0
        self.rng = random.Random()
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.reloc_event = threading.Event()
        self.teleport_event = threading.Event()
        self.teleport_pause = True
        # маршрут по точкам
        self.route_lock = threading.Lock()
        self.route_pts = []
        self.route_loop = False
        self.route_instant = False
        self.route_event = threading.Event()       # запрошен (новый) маршрут
        self.route_cancel = threading.Event()      # прервать текущий маршрут
        self._route_exact = False
        self._access_key = None                 # точки выхода на дорогу у текущего дома
        self._access = []
        self._access_last = None
        self.start_time = time.monotonic()
        self.sender = None
        self.http = requests.Session()
        self.http.headers['User-Agent'] = "wanderer-gui/%d" % APP_VERSION
        self._announced_home = None
        self.cycle = 0
        self._leg_key = None
        self.motion = None                    # (время, v м/с, a м/с², ω рад/с) — для датчика
        self._latency_warned = False

    # -- связь с GUI --------------------------------------------------
    def log(self, text, tag='normal'):
        self.msg_queue.put({'type': 'log', 'text': text, 'tag': tag})

    def status(self, **kw):
        kw['type'] = 'status'
        kw.setdefault('elapsed', self.elapsed_str())
        self.msg_queue.put(kw)

    def stage(self, title, sub, total, unit, phase, key=None):
        """Данные для панели текущего отрезка над логом (key — этап для следа на карте)."""
        self.msg_queue.put({'type': 'stage', 'title': title, 'sub': sub, 'total': total,
                            'unit': unit, 'phase': phase, 'cycle': self.cycle, 'key': key})

    def elapsed_str(self):
        return fmt_time(time.monotonic() - self.start_time)

    # -- команды из GUI -------------------------------------------------
    def request_stop(self):
        self.stop_event.set()

    def request_relocation(self, lat, lon):
        self.home = (lat, lon)
        self.reloc_event.set()

    def request_route(self, points, loop, instant):
        with self.route_lock:
            self.route_pts = [tuple(p) for p in points]
            self.route_loop, self.route_instant = bool(loop), bool(instant)
        self.route_cancel.clear()
        self.route_event.set()

    def update_route(self, points, loop):
        """Правка точек во время прохождения: новые точки подхватываются на лету."""
        with self.route_lock:
            self.route_pts = [tuple(p) for p in points]
            self.route_loop = bool(loop)

    def cancel_route(self):
        self.route_cancel.set()

    def request_teleport_to(self, lat, lon):
        """Мгновенно перенести дом и GPS в точку и продолжить блуждание оттуда."""
        self.home = (lat, lon)
        self.reloc_event.clear()
        self.teleport_pause = False
        self.teleport_event.set()

    # -- служебное ------------------------------------------------------
    def _announce_home(self, keep_view=False):
        lat, lon = self.home
        self._announced_home = self.home
        self.log(f"🏠 {lat}, {lon}", 'home')
        self.msg_queue.put({'type': 'home', 'lat': lat, 'lon': lon, 'keep': keep_view})

        def _geo():
            addr = reverse_geocode(lat, lon)
            if addr:
                self.log(addr, 'success')
        threading.Thread(target=_geo, daemon=True).start()

    def _check_teleport(self):
        if not self.teleport_event.is_set():
            return False
        self.teleport_event.clear()
        self.pos = self.home
        self.noise = [0.0, 0.0]
        if self.sender:
            self.sender.send(*self.home, force=True)
        if self.teleport_pause:
            self.pause_event.set()
            self.log(f"📍 GPS мгновенно на доме: {self.home[0]}, {self.home[1]}. Пауза.", 'warning')
        else:
            self.log(f"⚡ Мгновенно на новую домашнюю точку: {self.home[0]}, {self.home[1]}", 'warning')
            self.msg_queue.put({'type': 'arrived'})
        self.status(paused=self.teleport_pause, speed=0.0, phase='pause', pos=(*self.home, self.heading))
        self.teleport_pause = True
        if self.home != self._announced_home:
            self._announce_home()
        return True

    def _wait_pause(self):
        while self.pause_event.is_set() and not self.stop_event.is_set():
            self._check_teleport()
            self.status(paused=True, speed=0.0, phase='pause')
            time.sleep(0.1)
        return not self.stop_event.is_set()

    def _schedule_geo_permission(self, dnconsole, index):
        cfg = self.shared_cfg.get()
        delay = float(cfg.get('geo_permission_delay_s', 0.0))
        if not cfg.get('geo_permission_granted', 0) or delay <= 0:
            return

        def _wait_and_send():
            if self.stop_event.wait(delay):
                return
            if self.shared_cfg.get().get('geo_permission_granted', 0):
                self.log("➤ Выдаю geo-разрешение…", 'muted')
                err = send_geo_permission_commands(dnconsole, index, True, self.log, wait=0)
                # не вышло — то же, что два нажатия ➤: отозвать (+ закрыть dnconsole) и выдать
                for attempt in range(1, 4):
                    if not err or self.stop_event.is_set() or \
                            not self.shared_cfg.get().get('geo_permission_granted', 0):
                        break
                    self.log(f"➤ авто ({attempt}/3): отзываю и выдаю заново…", 'muted')
                    send_geo_permission_commands(dnconsole, index, False, self.log, wait=0)
                    kill_dnconsole_processes()
                    err = send_geo_permission_commands(dnconsole, index, True, self.log, wait=0)
                if err:
                    self.log(f"➤ Geo-разрешение НЕ выдано: {err}", 'error')
                    play_sound(SOUND_ADB_ERR)
                else:
                    self.log("➤ Geo-разрешение выдано.", 'success')
                    play_sound(SOUND_GEO_ON)
        threading.Thread(target=_wait_and_send, daemon=True).start()

    def _noisy(self, proj, x, y, dt, sigma):
        if sigma <= 0:
            self.noise = [0.0, 0.0]
            return proj.to_ll(x, y)
        tau = 12.0
        a = min(1.0, dt / tau)
        b = sigma * math.sqrt(2.0 * min(dt, tau) / tau)
        for k in (0, 1):
            self.noise[k] += -self.noise[k] * a + b * self.rng.gauss(0, 1)
        return proj.to_ll(x + self.noise[0], y + self.noise[1])

    def _update_speed_factor(self, dt, pct):
        sig = max(0.0, pct) / 100.0
        if sig <= 0:
            self.speed_factor = 1.0
            return
        tau = 7.0
        f = self.speed_factor
        f += -(f - 1.0) * min(1.0, dt / tau) + sig * math.sqrt(2.0 * min(dt, tau) / tau) * self.rng.gauss(0, 1)
        self.speed_factor = max(1.0 - 2.5 * sig, min(1.0 + 2.5 * sig, f))

    def _latency_check(self, period):
        if self._latency_warned or not self.sender:
            return
        lat = self.sender.latency()
        if lat is not None and lat > period * 1.1:
            self._latency_warned = True
            self.log(f"ℹ dnconsole отвечает ≈{lat * 1000:.0f} мс — реальная частота ≈{1 / lat:.1f} Гц. "
                     f"Скорость при этом соблюдается.", 'muted')

    # -- маршруты -------------------------------------------------------
    def _osrm(self, a, b, profile):
        url = OSRM_PROFILE_URLS[profile].format(lon1=a[1], lat1=a[0], lon2=b[1], lat2=b[0])
        data = self.http.get(url, timeout=6).json()
        if data.get('code') != 'Ok' or not data.get('routes'):
            raise RuntimeError(data.get('message', 'OSRM error'))
        coords = [(lat, lon) for lon, lat in data['routes'][0]['geometry']['coordinates']]
        if len(coords) < 2:
            raise RuntimeError('пустой маршрут')
        return coords

    def _nearest(self, pt, profile, n=1):
        """Ближайшие к точке места на дорогах (OSRM nearest): [(lat, lon)], ближние первыми."""
        url = OSRM_NEAREST_URLS[profile].format(lon=pt[1], lat=pt[0], n=n)
        data = self.http.get(url, timeout=6).json()
        if data.get('code') != 'Ok' or not data.get('waypoints'):
            raise RuntimeError(data.get('message', 'OSRM nearest error'))
        return [(w['location'][1], w['location'][0]) for w in data['waypoints']]

    def _home_access(self, cfg):
        """Точка выхода на дорогу у дома: случайная из близких (не дальше ближайшей на 50%,
        но не больше чем на 30 м; минимум +10 м), по возможности не та же, что в прошлый раз.
        Список запрашивается один раз на дом. None — OSRM не ответил."""
        key = (round(self.home[0], 6), round(self.home[1], 6), cfg['route_profile'])
        if self._access_key != key:
            try:
                found = self._nearest(self.home, cfg['route_profile'], 10)
            except Exception as e:
                self.log(f"OSRM nearest: {e}", 'warning')
                return None
            pts = []
            for p in found:                        # соседние куски одной дороги — одна точка
                if all(haversine(*p, *q) > 5.0 for q in pts):
                    pts.append(p)
            d = [haversine(*self.home, *p) for p in pts]
            dmin = min(d)
            lim = dmin + max(10.0, min(0.5 * dmin, 30.0))
            self._access = [p for p, dd in zip(pts, d) if dd <= lim]
            self._access_key, self._access_last = key, None
        if not self._access:
            return None
        choices = [p for p in self._access if p != self._access_last] or self._access
        self._access_last = self.rng.choice(choices)
        return self._access_last

    def _short_piece(self, a, b, heading, cfg, speed_key, home_xy):
        """Кусок между домом и дорогой (локальные метры): по извилистости/переменчивости или прямо."""
        if cfg['wiggle'] > 0 or cfg['variety'] > 0:
            dyn = PROFILE_DYN.get(cfg['route_profile'], PROFILE_DYN['car'])
            v = float(cfg.get(speed_key, cfg['speed_kmph'])) / 3.6
            min_turn = v * v / dyn['lat'] * 1.1 if cfg['dynamics'] else 0.0
            path = wander_path(b[0] - a[0], b[1] - a[1], heading, cfg['wiggle'],
                               (home_xy[0] - a[0], home_xy[1] - a[1]), cfg['radius_m'], min_turn,
                               self.rng, variety=cfg['variety'])
            return [(x + a[0], y + a[1]) for x, y in path]
        return [a, b]

    def _plan_home_leg(self, target, kind, cfg, proj, dyn, speed_key):
        """«Домой» / «Из дома» с OSRM: дороги + короткий кусок между точкой дома и дорогой."""
        profile = cfg['route_profile']
        hx, hy = proj.to_xy(*self.home)
        acc = self._home_access(cfg)

        def road(a_ll, b_ll):
            pts = [proj.to_xy(la, lo) for la, lo in self._osrm(a_ll, b_ll, profile)]
            return round_corners(pts, dyn['corner'])

        if kind == 'home':
            if acc is None:                        # без точки выхода — дорогой к дому и напрямую
                pts = [(0.0, 0.0)] + road(self.pos, self.home)
                fast = (0.0, path_len(pts))
            else:
                pts = [(0.0, 0.0)] + road(self.pos, acc)
                fast = (0.0, path_len(pts))
                (x1, y1), (x2, y2) = pts[-2], pts[-1]
                hd = math.atan2(x2 - x1, y2 - y1) if (x1, y1) != (x2, y2) else None
                pts += self._short_piece(pts[-1], (hx, hy), hd, cfg, speed_key, (hx, hy))[1:]
            if math.hypot(pts[-1][0] - hx, pts[-1][1] - hy) > 0.3:
                pts.append((hx, hy))               # точно в координаты дома
        else:
            if acc is None:
                pts = [(0.0, 0.0)] + road(self.pos, target)
                fast = (0.0, float('inf'))
            else:
                ax, ay = proj.to_xy(*acc)
                pts = self._short_piece((0.0, 0.0), (ax, ay), self.heading, cfg, speed_key, (hx, hy))
                fast = (path_len(pts), float('inf'))
                pts += road(acc, target)
        return pts, fast

    def _plan(self, target, kind, speed_key):
        cfg = self.shared_cfg.get()
        profile = cfg['route_profile']
        dyn = PROFILE_DYN.get(profile, PROFILE_DYN['car'])
        proj = LocalProj(*self.pos)
        tx, ty = proj.to_xy(*target)
        pts, mode, fast = None, 'straight', None
        osrm_failed = False

        if cfg['osrm_enabled'] and kind in ('home', 'out'):
            try:
                pts, fast = self._plan_home_leg(target, kind, cfg, proj, dyn, speed_key)
                mode = 'osrm'
            except Exception as e:
                self.log(f"OSRM ошибка: {e}. Путь как без OSRM.", 'warning')
                pts, osrm_failed = None, True

        if cfg['osrm_enabled'] and kind in ('visit', 'reloc', 'route'):
            try:
                pts = [proj.to_xy(a, b) for a, b in self._osrm(self.pos, target, profile)]
                if math.hypot(*pts[0]) > 0.5:
                    pts.insert(0, (0.0, 0.0))     # без скачка на «прилипшую» к дороге точку
                exact = kind == 'reloc' or (kind == 'route' and self._route_exact)
                if exact and math.hypot(pts[-1][0] - tx, pts[-1][1] - ty) > 1.0:
                    pts.append((tx, ty))           # дорога кончилась — до дома напрямую
                pts = round_corners(pts, dyn['corner'])
                mode = 'osrm'
            except Exception as e:
                self.log(f"OSRM ошибка: {e}. Путь как без OSRM.", 'warning')
                pts, osrm_failed = None, True

        if pts is None:
            if (not cfg['osrm_enabled'] or osrm_failed) and (cfg['wiggle'] > 0 or cfg['variety'] > 0):
                v = float(cfg.get(speed_key, cfg['speed_kmph'])) / 3.6
                min_turn = v * v / dyn['lat'] * 1.1 if cfg['dynamics'] else 0.0
                pts = wander_path(tx, ty, self.heading, cfg['wiggle'], proj.to_xy(*self.home),
                                  cfg['radius_m'], min_turn, self.rng, variety=cfg['variety'])
                mode = 'wander'
            else:
                pts = [(0.0, 0.0), (tx, ty)]
        return Track(proj, pts, dyn['lat'], mode, fast)

    def _run_leg(self, track, kind, speed_key, label):
        """Движение по отрезку. Позиция считается от реального времени:
        s += v·dt, где dt — фактически прошедшее время. Поэтому скорость
        не зависит ни от частоты, ни от задержки dnconsole.
        Возвращает 'reached' | 'rebuild' | 'interrupt' | 'stop'."""
        c0 = self.shared_cfg.get()
        snap = (c0['osrm_enabled'], c0['route_profile'])
        # обычные отрезки: по дорогам — своя скорость; у дома — speed_home
        slow_key = 'speed_osrm' if speed_key == 'speed_kmph' and track.mode == 'osrm' else speed_key
        L = track.length
        self.msg_queue.put({'type': 'leg', 'pts': track.latlon_preview(),
                            'target': track.proj.to_ll(track.x[-1], track.y[-1])})

        if kind == 'reloc':
            phase = 'reloc'
        elif kind in ('home', 'out'):
            phase = 'home'
        else:
            phase = 'osrm' if track.mode == 'osrm' else 'wander'
        mode_txt = {'osrm': f"по дорогам ({PROFILE_LABELS.get(c0['route_profile'], '')})",
                    'wander': "извилисто", 'straight': "напрямую"}[track.mode]
        direct = math.hypot(track.x[-1] - track.x[0], track.y[-1] - track.y[0])
        self.stage(label, f"{mode_txt} · по прямой {fmt_m(direct)}", L, 'm', phase, self._leg_key)
        if L < 0.3:                                # нулевой отрезок (например, радиус 0 м)
            self.pos = track.proj.to_ll(track.x[-1], track.y[-1])
            self.sender.send(*self._noisy(track.proj, track.x[-1], track.y[-1], 1.0,
                                          float(c0['gps_jitter_m'])))
            hz = max(0.2, min(10.0, float(c0['update_hz'])))
            self.stop_event.wait(max(1.0, 1.0 / hz))   # не крутить цикл вхолостую
            return 'stop' if self.stop_event.is_set() else 'reached'
        s = v = 0.0
        last = next_tick = time.monotonic()
        while True:
            if self.stop_event.is_set():
                return 'stop'
            if self._check_teleport() or self.reloc_event.is_set() or self.route_event.is_set() \
                    or (kind == 'route' and self.route_cancel.is_set()):
                return 'interrupt'
            if self.pause_event.is_set():
                v = 0.0
                self.status(paused=True, speed=0.0, phase='pause')
                time.sleep(0.1)
                last = next_tick = time.monotonic()
                continue

            live = self.shared_cfg.get()
            if (live['osrm_enabled'], live['route_profile']) != snap \
                    or (kind == 'visit' and live['radius_m'] != c0['radius_m']) \
                    or (track.mode == 'wander' and (live['wiggle'], live['variety'])
                        != (c0['wiggle'], c0['variety'])):
                return 'rebuild'

            now = time.monotonic()
            dt = min(max(now - last, 0.0), 1.0)
            last = now
            v_slow = max(0.1, float(live[slow_key]) / 3.6)
            v_fast = max(0.1, float(live['speed_osrm']) / 3.6)
            fz = track.fast
            in_fast = fz is not None and fz[0] <= s < fz[1]
            cruise, cur_key = (v_fast, 'speed_osrm') if in_fast else (v_slow, slow_key)
            v_prev, hd_prev = v, self.heading
            if live['dynamics']:
                dyn = PROFILE_DYN.get(live['route_profile'], PROFILE_DYN['car'])
                self._update_speed_factor(dt, live['speed_jitter_pct'])
                v_allow = track.allowed_speed(s, cruise * self.speed_factor, dyn['dec'])
                if in_fast and fz[1] < L:          # к концу дороги — сбросить до скорости у дома
                    v_allow = min(v_allow, math.sqrt((v_slow * self.speed_factor) ** 2
                                                     + 2 * dyn['dec'] * max(0.0, fz[1] - s)))
                if v < v_allow:
                    v = min(v_allow, v + dyn['acc'] * dt)
                else:
                    v = max(v_allow, v - dyn['dec'] * 2.0 * dt)
                v = max(v, 0.35)
            else:
                v = cruise
            s = min(L, s + v * dt)
            done = s >= L

            x, y, hd = track.at(s)
            if hd is not None:
                self.heading = hd
            if dt > 1e-3:
                a_est = max(-4.0, min(4.0, (v - v_prev) / dt))
                om = 0.0
                if hd is not None and hd_prev is not None:
                    om = max(-1.5, min(1.5, wrap_angle(hd - hd_prev) / dt))
                self.motion = (time.monotonic(), v, a_est, om)
            self.pos = track.proj.to_ll(x, y)
            lat, lon = self._noisy(track.proj, x, y, dt, live['gps_jitter_m'])
            self.sender.send(lat, lon, force=done)

            if fz is None:
                remain = (L - s) / max(cruise * 0.9, 0.3)
            else:                                  # остаток: дорога и кусок у дома — каждый со своей скоростью
                rf = max(0.0, min(fz[1], L) - max(s, fz[0]))
                remain = rf / max(v_fast * 0.9, 0.3) + (L - s - rf) / max(v_slow * 0.9, 0.3)
            self.status(paused=False, phase=phase, progress=s, speed=v * 3.6, set_speed=cruise * 3.6, speed_key=cur_key,
                        segment_remaining=remain,
                        hz=self.sender.rate(), pos=(lat, lon, self.heading))
            if done:
                return 'reached'

            period = 1.0 / max(0.2, min(10.0, float(live['update_hz'])))
            self._latency_check(period)
            next_tick += period
            now = time.monotonic()
            if next_tick < now - period:
                next_tick = now
            if next_tick > now:
                self.stop_event.wait(next_tick - now)

    def _go(self, target_fn, kind, speed_key, label, must_reach):
        if kind not in ('visit', 'route'):
            self._leg_key = kind
        while True:
            if kind in ('home', 'reloc'):
                self.reloc_event.clear()          # всё равно едем к (новому) дому
            track = self._plan(target_fn(), kind, speed_key)
            r = self._run_leg(track, kind, speed_key, label)
            if r == 'reached' and kind in ('home', 'reloc') and self.home != self._announced_home:
                self.log("Новая домашняя точка установлена.", 'success')
                self.msg_queue.put({'type': 'arrived'})
                self._announce_home()
            if r in ('reached', 'stop') or not must_reach:
                return r
            if r == 'interrupt' and self.route_event.is_set():
                return r                           # маршрут по точкам важнее — его запустит _service
            if r == 'interrupt' and self.reloc_event.is_set():
                self.log("Смена домашней точки…", 'info')
                if kind == 'home':                 # был путь к старому дому — теперь это переезд
                    kind, speed_key, label = 'reloc', 'speed_kmph', "🏠 Новый дом"
                    self._leg_key = kind
            elif r == 'rebuild':
                self.log("↻ параметры изменились — маршрут перестроен", 'muted')
            if not self._wait_pause():
                return 'stop'

    def _dwell(self, seconds, title):
        remaining = seconds
        self.stage(title, "стоянка", seconds, 's', 'pause')
        last = time.monotonic()
        next_send = 0.0
        while True:
            if self.stop_event.is_set():
                return 'stop'
            if self._check_teleport():
                return 'interrupt'
            now = time.monotonic()
            dt, last = now - last, now
            if self.pause_event.is_set():
                self.status(paused=True, speed=0.0, phase='pause')
                time.sleep(0.1)
                continue
            if self.reloc_event.is_set() or self.route_event.is_set() or self.route_cancel.is_set():
                return 'interrupt'
            remaining -= dt
            if remaining <= 0:
                return 'done'
            sigma = float(self.shared_cfg.get()['gps_jitter_m'])
            if sigma > 0 and now >= next_send:
                proj = LocalProj(*self.pos)
                lat, lon = self._noisy(proj, 0.0, 0.0, 1.0, sigma)
                self.sender.send(lat, lon)
                next_send = now + 1.0
            self.status(paused=False, speed=0.0, segment_remaining=remaining, phase='pause',
                        progress=seconds - remaining,
                        hz=self.sender.rate())
            self.stop_event.wait(0.2)

    def _service(self):
        """Между отрезками: ждёт снятия паузы и выполняет переезд на новый дом."""
        while True:
            if not self._wait_pause():
                return False
            if self.route_event.is_set():
                if not self._run_route():
                    return False
                continue
            if not self.reloc_event.is_set():
                return True
            self.log("Смена домашней точки…", 'info')
            if self._go(lambda: self.home, 'reloc', 'speed_kmph', "🏠 Новый дом", True) == 'stop':
                return False

    def _run_route(self):
        """Маршрут по точкам. False — только если остановлен весь поток."""
        self.route_event.clear()
        self.route_cancel.clear()
        with self.route_lock:
            n0, instant = len(self.route_pts), self.route_instant
            first = self.route_pts[0] if self.route_pts else None
        if not n0:
            return True
        self.log(f"🧭 Маршрут по точкам: {n0} шт.", 'info')
        i = 0
        last_reached = None
        if instant:
            self.pos = first
            self.noise = [0.0, 0.0]
            self.heading = None
            self.sender.send(*first, force=True)
            self.log("⚡ Мгновенно в точку 1", 'warning')
            last_reached = first
            i = 1

        def finish(msg):
            self.log(msg, 'warning')
            self.route_cancel.clear()
            self.msg_queue.put({'type': 'route', 'active': False, 'idx': None})
            return True

        while True:
            with self.route_lock:
                pts, loop = list(self.route_pts), self.route_loop
            if i >= len(pts):
                if loop and len(pts) >= 2:
                    i = 0
                    continue
                break
            target = pts[i]
            self.msg_queue.put({'type': 'route', 'active': True, 'idx': i})
            self._leg_key = ('r', i)
            self._route_exact = i == len(pts) - 1 and not loop   # последняя станет домом — точно в неё
            r = self._go(lambda t=target: t, 'route', 'speed_kmph', f"🧭 Точка {i + 1}/{len(pts)}", False)
            if r == 'stop':
                return False
            if r == 'rebuild':
                continue
            if r == 'interrupt':
                return finish("🧭 Маршрут: новый маршрут." if self.route_event.is_set() else "🧭 Маршрут прерван.")
            last_reached = target
            pause = float(self.shared_cfg.get().get('route_pause_s', 0.0))
            if pause > 0:
                d = self._dwell(pause, f"⏸ Точка {i + 1}")
                if d == 'stop':
                    return False
                if d == 'interrupt':
                    return finish("🧭 Маршрут прерван.")
            i += 1
        self.route_cancel.clear()
        self.msg_queue.put({'type': 'route', 'active': False, 'idx': None, 'done': True})
        if last_reached is not None:
            self.home = tuple(last_reached)
            self.reloc_event.clear()
            self.log("🧭 Маршрут пройден — последняя точка стала домом.", 'success')
            self._announce_home(keep_view=True)
        return True

    def _pick_target(self, radius):
        proj = LocalProj(*self.home)
        cx, cy = proj.to_xy(*self.pos)
        best = None
        for _ in range(12):
            th = self.rng.uniform(0, 2 * math.pi)
            d = math.sqrt(self.rng.random()) * radius
            x, y = d * math.sin(th), d * math.cos(th)
            best = (x, y)
            if math.hypot(x - cx, y - cy) >= 0.35 * radius:
                break
        return proj.to_ll(*best)

    def _pick_departure(self, cfg):
        """Точка на окружности радиуса; с OSRM — сразу привязанная к ближайшей дороге."""
        theta = self.rng.uniform(0, 2 * math.pi)
        proj = LocalProj(*self.home)
        r = cfg['radius_m']
        pt = proj.to_ll(r * math.sin(theta), r * math.cos(theta))
        if cfg['osrm_enabled']:
            try:
                return self._nearest(pt, cfg['route_profile'], 1)[0]
            except Exception as e:
                self.log(f"OSRM nearest: {e}", 'warning')
        return pt

    # -- главный цикл ---------------------------------------------------
    def run(self):
        self.status(running=True, phase='start')
        try:
            self._run_loop()
        except Exception as e:
            self.log(f"Ошибка потока движения: {e}", 'error')
        finally:
            if self.sender:
                self.sender.close()
            self.status(running=False, speed=0.0, phase='stop')
            self.log("Поток движения остановлен.", 'warning')

    def _run_loop(self):
        cfg = self.shared_cfg.get()
        dnconsole, index = Path(cfg['dnconsole_path']), int(cfg['index'])
        if not os.path.isfile(str(dnconsole)):
            self.log(f"dnconsole.exe не найден: {dnconsole}", 'error')
            return
        self.sender = LocateSender(dnconsole, index)
        ldconsole = dnconsole.with_name('ldconsole.exe')
        SensorThread(self, ldconsole if ldconsole.is_file() else dnconsole, index).start()
        self._schedule_geo_permission(dnconsole, index)
        self.sender.send(*self.pos, force=True)
        self._announce_home()

        cycle = 0
        while not self.stop_event.is_set():
            cycle += 1
            cfg = self.shared_cfg.get()
            total = max(0, int(cfg['walk_cycles']))
            visits = max(0, int(cfg['visits_before_home']))
            self.cycle = cycle

            for i in range(1, visits + 1):
                if not self._service():
                    return
                cfg = self.shared_cfg.get()
                self.status(cycle=(cycle, total), visit=(i, visits))
                target = self._pick_target(cfg['radius_m'])
                self._leg_key = ('v', i)
                r = self._go(lambda t=target: t, 'visit', 'speed_kmph',
                           f"{digits_to_emoji(i)} Точка {i}/{visits}", False)
                if r == 'stop':
                    return
                if r == 'reached' and cfg['visit_pause_s'] > 0:
                    if self._dwell(cfg['visit_pause_s'] * self.rng.uniform(0.6, 1.4), "⏸ Пауза в точке") == 'stop':
                        return

            if not self._service():
                return
            self.status(cycle=(cycle, total), visit=None)
            if self._go(lambda: self.home, 'home', 'speed_home', "⏪ Домой", True) == 'stop':
                return

            cfg = self.shared_cfg.get()
            if self._dwell(cfg['home_pause_s'], "⏸ Дома") == 'stop':
                return

            if total and cycle >= total:
                self.log("Достигнуто число циклов. Останов эмулятора.", 'warning')
                run_cmd([str(dnconsole), 'quit', '--index', str(index)])
                return

            if not self._service():
                return
            point = self._pick_departure(self.shared_cfg.get())
            if self._go(lambda: point, 'out', 'speed_home', "⏩ Из дома", False) == 'stop':
                return


# ------------------------------------------------------------------
# Оформление
# ------------------------------------------------------------------

BG = "#1e1f22"
BG2 = "#2b2d31"
BG3 = "#35373c"
FIELD = "#26282c"
LOG_BG = "#17181a"
MAP_BG = "#141517"
BORDER = "#3a3c42"
FG = "#dcdde0"
FG_DIM = "#8b8e95"
ACCENT = "#4c8bf5"
SEL = "#2f5aa8"
OK_C = "#4cc38a"
WARN_C = "#e5b84a"
ERR_C = "#e5534b"
CYAN_C = "#3cc8dc"
MAGENTA_C = "#d070e0"
WP_C = "#ff9f43"             # точки маршрута
TRAIL_CUR = "#c724ff"       # текущий отрезок — ярко-фиолетовый
TRAIL_CYCLE = "#8aaee8"     # последний проход каждого этапа — бледно-синий
TRAIL_OLD_LIGHT = "#b3b6bc" # этап пройден заново — бледно-серый (на светлой OSM)
TRAIL_OLD_DARK = "#555a63"  # …то же на тёмной схеме/карте
POS_C = "#ff2a2a"           # текущая позиция
TRAIL_MAX_PTS = 25000       # общий лимит точек следа (старые отрезки уходят первыми)

# цвет точки статуса и подсказка к ней
PHASES = {
    'wander': (OK_C, "Блуждание (без OSRM)"),
    'osrm': (CYAN_C, "Блуждание по дорогам (OSRM)"),
    'home': (ACCENT, "Отрезок к дому / из дома"),
    'pause': (WARN_C, "Пауза / стоянка"),
    'reloc': (MAGENTA_C, "Переезд на новую домашнюю точку"),
    'start': (FG_DIM, "Запуск"),
    'stop': (ERR_C, "Остановлено"),
}

FONT_UI = ("Segoe UI", 9)
FONT_UI_B = ("Segoe UI", 9, "bold")
FONT_MONO = ("Consolas", 10)
FONT_EMOJI = ("Segoe UI Emoji", 10)

INPUT_CLASSES = ('Entry', 'TEntry', 'Spinbox', 'TSpinbox', 'TCombobox')


def setup_style(root):
    st = ttk.Style(root)
    st.theme_use('clam')
    st.configure('.', background=BG, foreground=FG, fieldbackground=FIELD, bordercolor=BORDER,
                 lightcolor=BG2, darkcolor=BG2, troughcolor=BG, selectbackground=SEL,
                 selectforeground="#ffffff", insertcolor=FG, focuscolor=BG, font=FONT_UI)
    st.configure('TFrame', background=BG)
    st.configure('Card.TFrame', background=BG2)
    st.configure('TLabel', background=BG, foreground=FG)
    st.configure('Card.TLabel', background=BG2, foreground=FG)
    st.configure('CardDim.TLabel', background=BG2, foreground=FG_DIM, font=FONT_EMOJI)
    st.configure('CardVal.TLabel', background=BG2, foreground=FG, font=FONT_UI_B)
    st.configure('Dim.TLabel', foreground=FG_DIM)
    st.configure('Err.TLabel', foreground=ERR_C)
    st.configure('Ok.TLabel', foreground=OK_C)
    st.configure('Warn.TLabel', foreground=WARN_C)
    st.configure('Big.TLabel', foreground=ACCENT, font=("Segoe UI", 11, "bold"))
    st.configure('TLabelframe', background=BG, bordercolor=BORDER, lightcolor=BG, darkcolor=BG)
    st.configure('TLabelframe.Label', background=BG, foreground=ACCENT, font=FONT_UI_B)

    st.configure('TButton', background=BG3, foreground=FG, bordercolor=BORDER,
                 lightcolor=BG3, darkcolor=BG3, padding=(10, 4))
    st.map('TButton',
           background=[('disabled', BG), ('pressed', SEL), ('active', '#44474e')],
           lightcolor=[('pressed', SEL), ('active', '#44474e')],
           darkcolor=[('pressed', SEL), ('active', '#44474e')],
           foreground=[('disabled', '#5c5e64')])
    st.configure('Icon.TButton', padding=(5, 1), font=FONT_EMOJI)
    for name, col, act, fg in (('Accent', ACCENT, '#5f9bff', '#ffffff'),
                               ('Play', OK_C, '#63d39c', '#0b0b0b'),
                               ('Pause', WARN_C, '#f0c865', '#1a1400'),
                               ('Warn', WARN_C, '#f0c865', '#1a1400'),
                               ('Run', '#263b33', '#2f4a3f', '#63c79a'),      # старт/пауза — тёмный фон,
                               ('Hold', '#3d3624', '#4b4330', '#e0bd55'),     # цветной значок
                               ('OsrmOff', BG3, '#44474e', '#8b8e95'),        # OSRM выкл — без цвета
                               ('OsrmCar', '#382a3c', '#45344a', '#c497d2'),  # авто — сливовый
                               ('OsrmBike', '#26324a', '#2f3d59', '#86aee8'), # байк — стальной синий
                               ('OsrmFoot', '#1f383b', '#27464a', '#5fbfc6')):# пешком — сине-зелёный
        small = name in ('Play', 'Pause', 'Run', 'Hold') or name.startswith('Osrm')
        font = FONT_EMOJI if small or name == 'Warn' else FONT_UI_B
        pad = (5, 1) if small else (10, 4)
        st.configure(f'{name}.TButton', background=col, foreground=fg, bordercolor=col,
                     lightcolor=col, darkcolor=col, font=font, padding=pad)
        st.map(f'{name}.TButton', background=[('pressed', col), ('active', act)],
               lightcolor=[('active', act)], darkcolor=[('active', act)])

    for w in ('TEntry', 'TSpinbox', 'TCombobox'):
        st.configure(w, fieldbackground=FIELD, foreground=FG, bordercolor=BORDER,
                     lightcolor=FIELD, darkcolor=FIELD, background=BG3, arrowcolor=FG_DIM,
                     insertcolor=FG, padding=(4, 2))
        st.map(w, bordercolor=[('focus', ACCENT)], lightcolor=[('focus', FIELD)],
               fieldbackground=[('readonly', FIELD)], foreground=[('readonly', FG)],
               arrowcolor=[('active', FG)], background=[('active', '#44474e')])
    st.map('TCombobox', selectbackground=[('readonly', FIELD)], selectforeground=[('readonly', FG)])
    root.option_add('*TCombobox*Listbox.background', FIELD)
    root.option_add('*TCombobox*Listbox.foreground', FG)
    root.option_add('*TCombobox*Listbox.selectBackground', SEL)
    root.option_add('*TCombobox*Listbox.font', FONT_UI)

    st.configure('TCheckbutton', background=BG, foreground=FG, indicatorbackground=FIELD,
                 indicatorforeground='#ffffff', indicatormargin=(0, 0, 6, 0), padding=2)
    st.map('TCheckbutton', background=[('active', BG)],
           indicatorbackground=[('selected', ACCENT), ('pressed', SEL)])

    st.configure('Horizontal.TScale', background=BG3, troughcolor=FIELD, bordercolor=BORDER,
                 lightcolor=BG3, darkcolor=BG3)
    st.map('Horizontal.TScale', background=[('active', ACCENT)])

    st.configure('Vertical.TScrollbar', background=BG2, troughcolor=LOG_BG, bordercolor=LOG_BG,
                 lightcolor=BG2, darkcolor=BG2, arrowcolor=FG_DIM, gripcount=0, arrowsize=12)
    st.map('Vertical.TScrollbar', background=[('pressed', ACCENT), ('active', '#44474e')],
           lightcolor=[('pressed', ACCENT), ('active', '#44474e')],
           darkcolor=[('pressed', ACCENT), ('active', '#44474e')])


def apply_dark_titlebar(widget):
    if os.name != 'nt':
        return
    try:
        import ctypes
        widget.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(widget.winfo_id())
        value = ctypes.c_int(1)
        for attr in (20, 19):
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(value),
                                                          ctypes.sizeof(value)) == 0:
                break
    except Exception:
        pass


def set_app_id():
    """Свой AppUserModelID только при запуске .py: на панели задач значок окна, а не python.exe.
    В exe не ставим — иначе панель задач берёт значок загрузчика."""
    if IS_WIN and not FROZEN:
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass


def hwnd_of(win):
    win.update_idletasks()
    return ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()


def set_window_icon(root):
    """icon.ico / icon.png рядом с программой или в сборке. Только iconphoto(False, …)
    и размеры ≤ 64 px: кадр 256 px Tk на Windows ставит пустым; .ico читаем через Pillow."""
    # рядом с exe, затем внутри сборки (PyInstaller _MEIPASS / распаковка Nuitka onefile)
    dirs = [app_dir(), getattr(sys, "_MEIPASS", None), os.path.dirname(os.path.abspath(__file__))]
    dirs = [d for i, d in enumerate(dirs) if d and d not in dirs[:i]]
    for d in dirs:
        for name in ("icon.ico", "icon.png"):
            path = os.path.join(d, name)
            if not os.path.exists(path):
                continue
            try:
                if HAVE_PIL:
                    img = Image.open(path)
                    if name.endswith(".ico") and hasattr(img, "ico"):
                        try:
                            img = img.ico.getimage(max(img.ico.sizes()))
                        except Exception:
                            pass
                    img = img.convert("RGBA")
                    sizes = [x for x in (64, 32, 16) if x <= max(img.size)] or [16]
                    root._app_icons = [ImageTk.PhotoImage(img.resize((x, x), Image.LANCZOS)) for x in sizes]
                elif name.endswith(".png"):
                    ph = tk.PhotoImage(file=path)
                    k = max(1, -(-ph.width() // 64))
                    root._app_icons = [ph.subsample(k, k) if k > 1 else ph]
                else:
                    continue  # .ico без Pillow не читается
                root.iconphoto(False, *root._app_icons)
                return True
            except Exception:
                pass
    return False


def set_exe_icon(win):
    """Собранный exe без файла значка: берём вшитый (--icon / --windows-icon-from-ico)
    и ставим окну и классу окна — в заголовок и на панель задач."""
    if not IS_WIN or not FROZEN:
        return
    try:
        from ctypes import wintypes
        user32, shell32 = ctypes.windll.user32, ctypes.windll.shell32
        HICON = wintypes.HANDLE
        shell32.ExtractIconExW.argtypes = [wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(HICON),
                                           ctypes.POINTER(HICON), wintypes.UINT]
        shell32.ExtractIconExW.restype = wintypes.UINT
        user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.SendMessageW.restype = wintypes.LPARAM
        big, small = HICON(), HICON()
        for path in dict.fromkeys((exe_path(), sys.executable)):  # Nuitka onefile: значок у внешнего exe
            if shell32.ExtractIconExW(path, 0, ctypes.byref(big), ctypes.byref(small), 1):
                break
        else:
            return
        hwnd = hwnd_of(win)
        if big.value:
            user32.SendMessageW(hwnd, 0x0080, 1, big.value)                   # WM_SETICON, ICON_BIG
        if small.value or big.value:
            user32.SendMessageW(hwnd, 0x0080, 0, small.value or big.value)    # ICON_SMALL
        try:
            set_cls = user32.SetClassLongPtrW
            set_cls.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            set_cls.restype = ctypes.c_size_t
            if big.value:
                set_cls(hwnd, -14, big.value)      # GCLP_HICON
            if small.value:
                set_cls(hwnd, -34, small.value)    # GCLP_HICONSM
        except Exception:
            pass
        win._exe_icons = (big, small)
    except Exception:
        pass


def apply_icon(win, root):
    """Дочерним окнам — тот же значок, что у главного."""
    icons = getattr(root, '_app_icons', None)
    if icons:
        try:
            win.iconphoto(False, *icons)
        except Exception:
            pass
    else:
        win.after(50, lambda: set_exe_icon(win))


def enable_dpi_awareness():
    if os.name != 'nt':
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def sync_tk_scaling(root):
    if os.name != 'nt':
        return
    try:
        import ctypes
        hdc = ctypes.windll.user32.GetDC(0)
        dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
        ctypes.windll.user32.ReleaseDC(0, hdc)
        if dpi:
            root.tk.call('tk', 'scaling', dpi / 72.0)
    except Exception:
        pass


def install_clipboard_fix(root):
    """Ctrl+V/C/X/A в любой раскладке (на русской Tk не узнаёт «Ctrl+м»)."""
    virt = {86: '<<Paste>>', 67: '<<Copy>>', 88: '<<Cut>>'}

    def handler(e):
        if e.keysym.lower() in ('v', 'c', 'x', 'a'):
            return None
        w = e.widget
        try:
            if e.keycode in virt:
                w.event_generate(virt[e.keycode])
                return 'break'
            if e.keycode == 65 and w.winfo_class() in INPUT_CLASSES:
                w.select_range(0, 'end')
                w.icursor('end')
                return 'break'
        except Exception:
            pass
        return None
    root.bind_all('<Control-KeyPress>', handler, add='+')


def wheel_dir(e):
    if getattr(e, 'delta', 0):
        return 1 if e.delta > 0 else -1
    return {4: 1, 5: -1}.get(getattr(e, 'num', None), 0)


class Tooltip:
    def __init__(self, widget, text, delay=550):
        self.widget, self.text, self.delay = widget, text, delay
        self.tw = None
        self.job = None
        widget.bind('<Enter>', self._schedule, add='+')
        widget.bind('<Leave>', self._hide, add='+')
        widget.bind('<ButtonPress>', self._hide, add='+')

    def _schedule(self, _e=None):
        self._hide()
        self.job = self.widget.after(self.delay, self._show)

    def _show(self):
        self.job = None
        try:
            x = self.widget.winfo_pointerx() + 14
            y = self.widget.winfo_pointery() + 16
        except Exception:
            return
        self.tw = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.attributes('-topmost', True)        # иначе прячется под окном с 📌 «поверх всех»
        tw.configure(bg=BORDER)
        tk.Label(tw, text=self.text, justify='left', bg="#111214", fg=FG, font=FONT_UI,
                 padx=8, pady=5).pack(padx=1, pady=1)
        tw.geometry(f"+{x}+{y}")

    def _hide(self, _e=None):
        if self.job:
            self.widget.after_cancel(self.job)
            self.job = None
        if self.tw:
            self.tw.destroy()
            self.tw = None


# ------------------------------------------------------------------
# Мини-карта
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# Тайлы карты
# ------------------------------------------------------------------

MAP_STYLES = ['scheme', 'carto_dark', 'dark', 'osm', 'voyager']
MAP_STYLE_LABELS = {'scheme': "Схема", 'carto_dark': "Тёмная CARTO", 'dark': "Тёмная OSM",
                    'osm': "OSM", 'voyager': "Voyager"}
CARTO_STYLES = ('carto_dark', 'voyager')       # в переключателе — только при введённом ключе
OSM_TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_MAX_Z = 19
CARTO_TILE_URL = "https://basemaps.cartocdn.com/rastertiles/{layer}/{z}/{x}/{y}{r}.png?key={key}"
CARTO_MAX_Z = 20
DEFAULT_VIEW = (55.7558, 37.6173)   # Москва — вид карты, пока не задан дом
DEFAULT_VIEW_Z = 10                 # уровень тайлов: линейка ≈5 км
AUTO_MAX_Z = 17                 # предел приближения в авто-режиме карты


def process_tile(img, style, dim):
    """Обработка исходного тайла OSM под выбранный стиль.
    dark — инверсия + поворот оттенка на 180° (цвета остаются узнаваемыми);
    osm  — приглушение уровня dim: 0 — как есть, 3 — сильно приглушённый."""
    if style == 'dark':
        img = ImageOps.invert(img)
        h, s, v = img.convert('HSV').split()
        h = h.point(lambda p: (p + 128) % 256)
        img = Image.merge('HSV', (h, s, v)).convert('RGB')
        img = ImageEnhance.Brightness(img).enhance(0.9)
        return ImageEnhance.Contrast(img).enhance(0.92)
    t = max(0.0, min(3.0, dim)) / 3.0
    if t <= 0:
        return img
    img = ImageEnhance.Color(img).enhance(1.0 - 0.55 * t)
    img = ImageEnhance.Brightness(img).enhance(1.0 - 0.52 * t)
    return ImageEnhance.Contrast(img).enhance(1.0 + 0.1 * t)


class TileLoader:
    """Фоновая загрузка тайлов OSM: память → диск (tiles/osm/z/x/y.png) → сеть.
    Оба стиля строятся из одних и тех же исходных тайлов. Свежие запросы
    обслуживаются первыми (LIFO). Готовность — флагом dirty, его опрашивает
    карта из главного потока (tkinter из потоков трогать нельзя)."""

    MEM_LIMIT = 400

    def __init__(self):
        self.mem = {}
        self.pending = set()
        self.failed = {}
        self.lock = threading.Lock()
        self.q = queue.LifoQueue()
        self.dirty = False
        self.http = requests.Session()
        self.http.headers['User-Agent'] = "wanderer-gui/%d (personal tkinter app)" % APP_VERSION
        # кэш CARTO из v34 содержит заглушки «API KEY REQUIRED» — убрать
        shutil.rmtree(TILE_CACHE_DIR / 'dark', ignore_errors=True)
        for _ in range(2):                      # правила OSM: не больше 2 соединений
            threading.Thread(target=self._work, daemon=True).start()

    def get(self, key):
        img = self.mem.get(key)
        if img is not None:
            return img
        with self.lock:
            if key in self.pending or time.monotonic() - self.failed.get(key, -1e9) < 30:
                return None
            self.pending.add(key)
        self.q.put(key)
        return None

    def _work(self):
        while True:
            key = self.q.get()
            src, z, x, y = key
            try:
                if src == 'osm':
                    folder = 'osm'
                    url = OSM_TILE_URL.format(z=z, x=x, y=y)
                else:                               # ('carto', слой, ключ, @2x): кэш по ключу — заглушки
                    _, layer, api_key, retina = src  # с неверным ключом не смешаются с нормальными
                    r2 = '@2x' if retina else ''
                    folder = (f"carto_{hashlib.sha1(api_key.encode()).hexdigest()[:8]}/{layer}{r2}")
                    url = CARTO_TILE_URL.format(layer=layer, z=z, x=x, y=y, r=r2, key=api_key)
                path = TILE_CACHE_DIR / folder / str(z) / str(x) / f"{y}.png"
                if path.is_file():
                    data = path.read_bytes()
                else:
                    r = self.http.get(url, timeout=8)
                    r.raise_for_status()
                    data = r.content
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
                img = Image.open(io.BytesIO(data)).convert('RGB')
                with self.lock:
                    self.mem[key] = img
                    while len(self.mem) > self.MEM_LIMIT:
                        self.mem.pop(next(iter(self.mem)))
                self.dirty = True
            except Exception:
                with self.lock:
                    self.failed[key] = time.monotonic()
            finally:
                with self.lock:
                    self.pending.discard(key)


class MiniMap(tk.Canvas):
    """Мини-карта. По умолчанию масштаб и центр подбираются сами (дом в центре).
    Колёсико — зум к курсору, ЛКМ — перетаскивание; после этого вид ручной,
    вернуть автоподбор — кнопка «Авто» или двойной клик."""

    def __init__(self, master, shared_cfg):
        super().__init__(master, bg=MAP_BG, highlightthickness=0, bd=0, height=180)
        self.shared_cfg = shared_cfg
        # пока дома нет — показываем Москву (линейка ≈5 км), без маркера дома и радиуса
        self.home = DEFAULT_VIEW
        self.home_default = True
        self.route = []
        self.target = None
        self.trails = []            # [{'key', 'cycle', 'pts'}] в порядке прохождения
        self.cur_key = None
        self.cycle = 0
        self.pos = None
        self.heading = None
        self._pending = False
        self.style = 'scheme'
        self.tiles = TileLoader() if HAVE_PIL else None
        self._photos = {}                       # (стиль, приглушение, z, x, y, f) -> PhotoImage
        self._sprites = {}                      # сглаженные маркеры -> PhotoImage
        self.man_sc = None                      # ручной масштаб, пикс/м (None — авто)
        self.pan = (0.0, 0.0)                   # центр вида относительно дома, м (восток, север)
        self._sc = 1.0
        self._drag = None
        self.keep_view_next = False             # следующая set_home не трогает вид (выбор с карты)
        self.keep_trails_next = False           # …и не стирает следы (конец маршрута по точкам)

        self.bind('<Configure>', lambda e: self.request())
        self.tag_bind('style_btn', '<Button-1>', self._cycle_style)
        self.tag_bind('auto_btn', '<Button-1>', self.reset_view)
        for tag in ('style_btn', 'auto_btn'):
            self.tag_bind(tag, '<Enter>', lambda e: self.configure(cursor='hand2'))
            self.tag_bind(tag, '<Leave>', lambda e: self.configure(cursor=''))
        self.bind('<ButtonPress-1>', self._on_press)
        self.bind('<B1-Motion>', self._on_drag)
        self.bind('<ButtonRelease-1>', self._on_release)
        self.bind('<Double-Button-1>', self.reset_view)
        self.bind('<Button-3>', self._on_menu)
        self.on_home_pick = None                # колбэк (lat, lon, 'go' | 'teleport') от приложения
        self._view = None                       # (proj, hx, hy, sc) последней отрисовки
        self.search_mark = None                 # ((lat, lon), название) — найденное поиском место
        mk = dict(tearoff=0, bg=BG2, fg=FG, activebackground=SEL, activeforeground='#ffffff',
                  bd=0, font=FONT_UI, selectcolor=FG, disabledforeground="#5c5e64")
        self.menu = tk.Menu(self, **mk)
        self.menu.bind('<Unmap>', lambda e: self.after(150, self._hide_pick_dot))
        # маршрут по точкам
        self.wps = []                           # [(lat, lon)] черновик/текущий маршрут
        self.loop_var = tk.BooleanVar(value=False)
        self.collect_var = tk.BooleanVar(value=False)   # сбор точек из буфера
        self.tag_bind('collect_btn', '<Button-1>', lambda e: (self.collect_var.set(False),
                                                             self._route_cmd('collect'), 'break')[-1])
        self.tag_bind('collect_btn', '<Enter>', lambda e: self.configure(cursor='hand2'))
        self.tag_bind('collect_btn', '<Leave>', lambda e: self.configure(cursor=''))
        self.route_active = False
        self.route_idx = None
        self.on_route_cmd = None                # колбэк (cmd, arg) от приложения
        self._drag_wp = None
        self.bind('<Control-Button-1>', self._on_ctrl_click)
        self._menu_ll = None
        self._pick_dot = None                   # (lat, lon) красной точки, пока открыто меню
        # колёсико ловим через bind_all: в Tk 8.6 под Windows оно идёт окну с фокусом
        for ev in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            self.bind_all(ev, self._on_wheel_all, add='+')
        self.man_sc = self._default_sc()      # стартовый вид — Москва
        self.after(300, self._poll_tiles)

    # -- стиль и тайлы ---------------------------------------------------
    def set_style(self, style):
        self.style = style if style in MAP_STYLES else 'osm'
        if self.style != 'scheme' and not HAVE_PIL:
            self.style = 'scheme'
        self.request()

    def _cycle_style(self, _e=None):
        if HAVE_PIL:
            has_key = bool(str(self.shared_cfg.get().get('carto_key', '')).strip())
            styles = [x for x in MAP_STYLES if x not in CARTO_STYLES or has_key]
            i = styles.index(self.style) if self.style in styles else 0
            self.set_style(styles[(i + 1) % len(styles)])
        return 'break'

    def refresh_tiles(self):
        self._photos.clear()
        self.request()

    def _poll_tiles(self):
        if self.tiles is not None and self.tiles.dirty:
            self.tiles.dirty = False
            self.request()
        self.after(300, self._poll_tiles)

    def _source(self):
        """Откуда тайлы. С ключом: «Тёмная CARTO» — Dark Matter, «Voyager» — CARTO Voyager;
        «OSM» и «Тёмная OSM» (инвертированная) — всегда OSM; без ключа стили CARTO тоже из OSM."""
        cfg = self.shared_cfg.get()
        key = str(cfg.get('carto_key', '')).strip()
        layer = {'carto_dark': 'dark_all', 'voyager': 'voyager'}.get(self.style)
        if key and layer:
            return ('carto', layer, key, bool(cfg.get('carto_retina', 1)))
        return 'osm'

    def _photo(self, src, z, x, y, d):
        """Тайл (z, x, y), показанный размером d×d px, с обработкой под стиль."""
        cfg = self.shared_cfg.get()
        if src == 'osm':
            look = ('osm', float(cfg.get('osm_dim', 0.0))) if self.style == 'osm' else ('dark', 0.0)
        elif src[1] == 'voyager':
            look = ('osm', float(cfg.get('osm_dim', 0.0)))           # Voyager приглушается как OSM
        else:
            look = ('bright', float(cfg.get('carto_bright', 0.0)))
        pk = (src, look, z, x, y, d)
        ph = self._photos.get(pk)
        if ph is None:
            img = self.tiles.get((src, z, x, y))
            if img is None:
                return None
            kind, lvl = look
            if kind == 'bright':
                t = max(0.0, min(3.0, lvl)) / 3.0
                if t > 0:
                    img = ImageEnhance.Brightness(img).enhance(1.0 + 0.7 * t)
                    img = ImageEnhance.Contrast(img).enhance(1.0 + 0.35 * t)
            else:
                img = process_tile(img, kind, lvl)
            if img.size[0] != d:
                img = img.resize((d, d), Image.LANCZOS if d < img.size[0] else Image.BILINEAR)
            ph = ImageTk.PhotoImage(img)
            self._photos[pk] = ph
            while len(self._photos) > 150:
                self._photos.pop(next(iter(self._photos)))
        return ph

    # -- сглаженные маркеры -------------------------------------------------
    SS = 4                                      # рисуем ×4 и уменьшаем — ровные края

    def _sprite(self, key, size, paint):
        ph = self._sprites.get(key)
        if ph is None:
            n = size * self.SS
            img = Image.new('RGBA', (n, n), (0, 0, 0, 0))
            paint(ImageDraw.Draw(img), n / 2, self.SS)
            ph = ImageTk.PhotoImage(img.resize((size, size), Image.LANCZOS))
            self._sprites[key] = ph
        return ph

    def _dot(self, x, y, r, fill, outline=None, ow=0):
        """Круг радиуса r с обводкой толщиной ow (обводка по краю, как у create_oval)."""
        if not HAVE_PIL:
            self.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline or '', width=ow)
            return

        def paint(d, c, k):
            ro = (r + ow / 2) * k
            if outline and ow:
                d.ellipse([c - ro, c - ro, c + ro, c + ro], fill=outline)
            ri = (r - ow / 2) * k if outline and ow else r * k
            d.ellipse([c - ri, c - ri, c + ri, c + ri], fill=fill)
        size = int(math.ceil(2 * (r + ow) + 4))
        self.create_image(x, y, image=self._sprite(('dot', r, fill, outline, ow), size, paint))

    def _reticle(self, x, y):
        """Метка выбора ПКМ: красное кольцо с рисками в белой окантовке."""
        rr, t0, t1 = 8, 5, 14                   # радиус кольца, риски от/до
        if not HAVE_PIL:
            for col, wd in (("#ffffff", 4), (POS_C, 2)):
                self.create_oval(x - rr, y - rr, x + rr, y + rr, outline=col, width=wd)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    self.create_line(x + dx * t0, y + dy * t0, x + dx * t1, y + dy * t1, fill=col, width=wd)
            return

        def paint(d, c, k):
            for col, wd in (("#ffffff", 4), (POS_C, 2)):
                ro = (rr + wd / 2) * k
                d.ellipse([c - ro, c - ro, c + ro, c + ro], outline=col, width=int(wd * k))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    d.line([c + dx * t0 * k, c + dy * t0 * k, c + dx * t1 * k, c + dy * t1 * k],
                           fill=col, width=int(wd * k))
                    ex, ey = c + dx * t1 * k, c + dy * t1 * k          # скруглённые концы рисок
                    h = wd * k / 2
                    d.ellipse([ex - h, ey - h, ex + h, ey + h], fill=col)
            h = 1.6 * k
            d.ellipse([c - h, c - h, c + h, c + h], fill=POS_C)
        self.create_image(x, y, image=self._sprite(('reticle',), 2 * t1 + 8, paint))

    def _draw_tiles(self, w, h, hx, hy, z):
        """Тайлы зума z (глубже максимума источника — увеличенные), дом — в точке (hx, hy)."""
        src = self._source()
        if src == 'osm':
            zt = min(z, OSM_MAX_Z)
        else:
            # крупные подписи: тайл @2x уровнем мельче, показанный вдвое крупнее
            zt = min(z - 1 if src[3] else z, CARTO_MAX_Z)
        zt = max(1, zt)
        d = 256 * 2 ** (z - zt)                    # размер тайла на экране, px
        n = 2 ** zt
        lat, lon = self.home
        world = 2 ** z * 256                       # пикселей мира на уровне карты z
        gx0 = (lon + 180.0) / 360.0 * world
        lr = math.radians(lat)
        gy0 = (1 - math.log(math.tan(lr) + 1 / math.cos(lr)) / math.pi) / 2 * world
        tx0 = int(math.floor((gx0 - hx) / d))
        tx1 = int(math.floor((gx0 + (w - hx)) / d))
        ty0 = int(math.floor((gy0 - hy) / d))
        ty1 = int(math.floor((gy0 + (h - hy)) / d))
        if (tx1 - tx0 + 1) * (ty1 - ty0 + 1) > 120:
            return                                 # слишком мелко — не грузим сотни тайлов
        for ty in range(max(0, ty0), min(n - 1, ty1) + 1):
            for tx in range(tx0, tx1 + 1):
                ph = self._photo(src, zt, tx % n, ty, d)
                if ph is not None:
                    self.create_image(hx + tx * d - gx0, hy + ty * d - gy0, image=ph, anchor='nw')
        credit = "© OpenStreetMap" if src == 'osm' else "© OpenStreetMap © CARTO"
        self.create_text(w - 4, h - 3, anchor='se', text=credit, fill="#6b6f78",
                         font=("Segoe UI", 7))

    def _button(self, x, y, text, tag):
        t = self.create_text(x, y, anchor='ne', text=text, fill=FG, font=("Segoe UI", 8), tags=(tag,))
        x0, y0, x1, y1 = self.bbox(t)
        bg = self.create_rectangle(x0 - 5, y0 - 2, x1 + 5, y1 + 2, fill=BG2, outline=BORDER, tags=(tag,))
        self.tag_lower(bg, t)
        return x0 - 5

    def _draw_buttons(self, w):
        x = w - 8
        if HAVE_PIL:
            x = self._button(x, 8, MAP_STYLE_LABELS[self.style], 'style_btn') - 6
        if self.man_sc is not None and not (self.home_default and self.man_sc == self._default_sc()
                                            and self.pan == (0.0, 0.0)):
            x = self._button(x, 8, "Авто", 'auto_btn') - 6
        if self.collect_var.get():                 # индикатор сбора; клик — выключить
            self._button(x, 8, f"📋 {len(self.wps)}", 'collect_btn')

    # -- контекстное меню ----------------------------------------------
    def _on_menu(self, e):
        if self._view is None:
            return
        proj, hx, hy, sc = self._view
        self._open_menu(tuple(round(v, 6) for v in proj.to_ll((e.x - hx) / sc, -(e.y - hy) / sc)),
                        e.x, e.y, e.x_root, e.y_root)

    def _open_menu(self, ll, x, y, x_root, y_root):
        self._menu_ll = ll
        self._pick_dot = self._menu_ll
        self._build_menu(self._hit_wp(x, y))
        self._draw()                               # точка видна сразу, до открытия меню
        self.update_idletasks()
        try:
            self.menu.tk_popup(x_root - 10, y_root + 14)   # чуть ниже точки
        finally:
            self.menu.grab_release()
        if os.name == 'nt':                        # на Windows tk_popup ждёт закрытия меню
            self.after(150, self._hide_pick_dot)

    def show_search(self, ll, name):
        """Найденное место: метка, вид на неё и текущее гео вместе (масштаб по расстоянию,
        не крупнее ≈50 м на линейке) и сразу меню в этой точке."""
        self.search_mark = (tuple(ll), name)
        if self.home is None:
            self.home = tuple(ll)
        me = self.pos or (None if self.home_default else self.home)
        self.fit_points([tuple(ll), tuple(me)] if me else [tuple(ll)])
        m0 = self._m_per_px0()                     # целый уровень тайлов вниз — оба точно влезут
        self.man_sc = 2 ** min(AUTO_MAX_Z, math.floor(math.log2(self.man_sc * m0))) / m0
        self._draw()
        if self._view is None:
            return
        proj, hx, hy, sc = self._view
        px, py = proj.to_xy(*ll)
        x, y = hx + px * sc, hy - py * sc
        self._open_menu(tuple(ll), x, y, self.winfo_rootx() + int(x), self.winfo_rooty() + int(y))

    def _build_menu(self, near):
        """Без точек — «сюда» (смена дома); с точками — маршрут по точкам (и для одной)."""
        m = self.menu
        m.delete(0, 'end')
        n = len(self.wps)

        def cmd(name, arg=None):
            return lambda: (self._hide_pick_dot(), self._route_cmd(name, arg))

        m.add_command(label="➕ Добавить точку здесь", command=cmd('add'))
        m.add_separator()
        if n == 0:
            m.add_command(label="🧭 Сюда маршрутом", command=lambda: self._pick('go'))
            m.add_command(label="⚡ Сюда мгновенно", command=lambda: self._pick('teleport'))
            m.add_checkbutton(label="📋 Собирать точки из буфера", variable=self.collect_var,
                              command=lambda: self._route_cmd('collect'))
            m.add_command(label="📂 Загрузить маршрут…", command=cmd('load'))
        else:
            if self.route_active:
                m.add_command(label="⏹ Прервать маршрут", command=cmd('cancel'))
            m.add_command(label="🧭 Пройти маршрутом", command=cmd('start'))
            m.add_command(label="⚡ В точку 1 мгновенно, дальше маршрутом", command=cmd('instant'))
            m.add_checkbutton(label="🔁 По кругу", variable=self.loop_var,
                              command=lambda: self._route_cmd('changed'),
                              state='normal' if n >= 2 else 'disabled')
            m.add_command(label="↩ Убрать последнюю", command=cmd('pop'))
            if near is not None:
                m.add_command(label=f"✖ Убрать точку {near + 1}", command=cmd('remove', near))
            m.add_command(label="🗑 Очистить точки", command=cmd('clear'))
            if self.collect_var.get():             # только чтобы выключить идущий сбор
                m.add_checkbutton(label="📋 Собирать точки из буфера", variable=self.collect_var,
                                  command=lambda: self._route_cmd('collect'))
            m.add_command(label="💾 Сохранить маршрут…", command=cmd('save'))
        m.add_separator()
        m.add_command(label="🧹 Очистить траектории",
                      command=lambda: (self._hide_pick_dot(), self.clear_trails()))

    # -- точки маршрута ---------------------------------------------------
    def _route_cmd(self, name, arg=None):
        """Правки точек — здесь, запуск/сохранение — в приложении."""
        if name == 'add' and self._menu_ll:
            self.wps.append(self._menu_ll)
            name = 'changed'
        elif name == 'remove' and arg is not None and arg < len(self.wps):
            del self.wps[arg]
            name = 'changed'
        elif name == 'pop' and self.wps:
            self.wps.pop()
            name = 'changed'
        elif name == 'clear':
            self.wps.clear()
        self.request()
        if self.on_route_cmd:
            self.on_route_cmd(name, arg)

    def set_waypoints(self, pts, loop, fit=True):
        self.wps = [tuple(p) for p in pts]
        self.loop_var.set(bool(loop))
        if fit and self.wps:
            self.fit_points(self.wps)
        self.request()

    def fit_points(self, pts):
        if self.home is None:
            self.home = tuple(pts[0])
        w, h = max(self.winfo_width(), 50), max(self.winfo_height(), 50)
        proj = LocalProj(*self.home)
        xy = [proj.to_xy(*p) for p in pts]
        xs, ys = [p[0] for p in xy], [p[1] for p in xy]
        ext = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 * 1.15 + 15
        self.man_sc = (min(w, h) / 2 - 12) / ext
        self.pan = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)

    def ensure_visible(self, ll, margin=24):
        """Точка вне видимой части — отдалить карту (центр на месте); слишком далеко —
        перевести вид на точку."""
        if self._view is None:
            return
        proj, hx, hy, sc = self._view
        w, h = self.winfo_width(), self.winfo_height()
        cx, cy = w / 2, h / 2
        px, py = proj.to_xy(*ll)
        dx, dy = hx + px * sc - cx, hy - py * sc - cy       # смещение точки от центра, px
        half_w, half_h = max(1.0, cx - margin), max(1.0, cy - margin)
        if abs(dx) <= half_w and abs(dy) <= half_h:
            return
        k = math.ceil(math.log2(max(abs(dx) / half_w, abs(dy) / half_h)))
        if self.man_sc is None:
            self.man_sc = sc
        if k <= 8:
            self.man_sc = sc / 2 ** k
        else:                                      # очень далеко — центр на точку, масштаб тот же
            self.pan = (px, py)
        self.request()

    def show_home(self):
        """Вид на дом в масштабе уровня тайлов AUTO_MAX_Z (линейка ≈50 м)."""
        if self.home_default:
            return False
        self.pan = (0.0, 0.0)
        self.man_sc = 2 ** AUTO_MAX_Z / self._m_per_px0()
        self.request()
        return True

    def _ll_at(self, x, y):
        proj, hx, hy, sc = self._view
        return tuple(round(v, 6) for v in proj.to_ll((x - hx) / sc, -(y - hy) / sc))

    def _hit_wp(self, x, y, r=9):
        if self._view is None:
            return None
        proj, hx, hy, sc = self._view
        best, bd = None, r
        for i, p in enumerate(self.wps):
            px, py = proj.to_xy(*p)
            d = math.hypot(hx + px * sc - x, hy - py * sc - y)
            if d <= bd:
                best, bd = i, d
        return best

    def _on_ctrl_click(self, e):
        self._drag = None
        if self._view is not None:
            self._menu_ll = self._ll_at(e.x, e.y)
            self._route_cmd('add')
        return 'break'

    def _hide_pick_dot(self):
        if self._pick_dot is not None:
            self._pick_dot = None
            self.request()

    def _pick(self, mode):
        self._hide_pick_dot()
        if self._menu_ll and self.on_home_pick:
            self.on_home_pick(*self._menu_ll, mode)

    def clear_trails(self):
        """Оставить только предпоследнюю и текущую траектории."""
        self.trails = self.trails[-2:]
        self.request()

    # -- зум и перетаскивание --------------------------------------------
    def reset_view(self, _e=None):
        self.man_sc = self._default_sc() if self.home_default else None
        self.pan = (0.0, 0.0)
        self.request()
        return 'break'

    def _over_button(self):
        tags = self.gettags('current')
        return 'style_btn' in tags or 'auto_btn' in tags or 'collect_btn' in tags

    def _on_press(self, e):
        self._drag_wp = None
        if self.home is None or self._over_button():
            self._drag = None
            return
        hit = self._hit_wp(e.x, e.y)
        if hit is not None:                        # схватили точку маршрута — двигаем её
            self._drag_wp = hit
            self._drag = None
            return
        self._drag = (e.x, e.y, self.pan)

    def _on_drag(self, e):
        if self._drag_wp is not None and self._view is not None:
            self.configure(cursor='fleur')
            self.wps[self._drag_wp] = self._ll_at(e.x, e.y)
            self.request()
            return
        if not self._drag:
            return
        x0, y0, (px, py) = self._drag
        if self.man_sc is None:
            self.man_sc = self._sc
        self.configure(cursor='fleur')
        self.pan = (px - (e.x - x0) / self._sc, py + (e.y - y0) / self._sc)
        self.request()

    def _on_release(self, _e):
        if self._drag or self._drag_wp is not None:
            self.configure(cursor='')
        if self._drag_wp is not None:
            self._drag_wp = None
            self._route_cmd('changed')
        self._drag = None

    def _on_wheel_all(self, e):
        try:
            if self.home is None or self.winfo_containing(e.x_root, e.y_root) is not self:
                return None
        except Exception:
            return None
        d = wheel_dir(e)
        if not d:
            return None
        sc = self._sc
        factor = 2.0 if self.style != 'scheme' else 1.25
        new = sc * (factor if d > 0 else 1 / factor)
        m0 = self._m_per_px0()
        new = max(2 ** 3 / m0, min(2 ** 21 / m0, new))
        # точка под курсором остаётся на месте
        mx, my = e.x_root - self.winfo_rootx(), e.y_root - self.winfo_rooty()
        cx, cy = self.winfo_width() / 2, self.winfo_height() / 2
        wx, wy = self.pan[0] + (mx - cx) / sc, self.pan[1] - (my - cy) / sc
        self.pan = (wx - (mx - cx) / new, wy + (my - cy) / new)
        self.man_sc = new
        self.request()
        return 'break'

    def _default_sc(self):
        return 2 ** DEFAULT_VIEW_Z / (2 * math.pi * EARTH_R * math.cos(math.radians(DEFAULT_VIEW[0])) / 256)

    def _m_per_px0(self):
        """Метров на пиксель тайла уровня 0 на широте дома."""
        return 2 * math.pi * EARTH_R * math.cos(math.radians(self.home[0])) / 256

    def set_home(self, lat, lon):
        keep, self.keep_view_next = self.keep_view_next, False
        keep_tr, self.keep_trails_next = self.keep_trails_next, False
        was_default, self.home_default = self.home_default, False
        if self.home is None or was_default or haversine(*self.home, lat, lon) > 1.0:
            if not keep_tr:
                self.trails.clear()
                self.cur_key = None
                self.cycle = 0
                self.route, self.target = [], None
            if keep and self.home is not None:
                # тот же фрагмент карты: центр вида остаётся на месте, масштаб фиксируется
                center = LocalProj(*self.home).to_ll(*self.pan)
                self.man_sc = self._sc
                self.pan = LocalProj(lat, lon).to_xy(*center)
            else:
                self.man_sc, self.pan = None, (0.0, 0.0)
        self.home = (lat, lon)
        self.request()

    def set_leg(self, pts, target):
        self.route, self.target = pts, target
        self.request()

    def start_trail(self, key, cycle):
        if (key, cycle) == (self.cur_key, self.cycle) and self.trails:
            return                               # перестройка того же отрезка — след продолжается
        if self.trails:
            self.trails[-1]['pts'] = self._thin(self.trails[-1]['pts'])
        self.trails.append({'key': key, 'cycle': cycle, 'pts': []})
        self.cur_key, self.cycle = key, cycle
        total = sum(len(t['pts']) for t in self.trails)
        while len(self.trails) > 1 and total > TRAIL_MAX_PTS:
            total -= len(self.trails.pop(0)['pts'])
        self.request()

    def _thin(self, pts, min_m=1.0):
        """Прореживание законченного следа: точки ближе min_m друг к другу не нужны."""
        if len(pts) < 3:
            return pts
        out = [pts[0]]
        for p in pts[1:-1]:
            if haversine(*out[-1], *p) >= min_m:
                out.append(p)
        out.append(pts[-1])
        return out

    def set_pos(self, lat, lon, heading):
        self.pos, self.heading = (lat, lon), heading
        if self.trails and self.cur_key is not None:
            self.trails[-1]['pts'].append((lat, lon))
        self.request()

    def request(self):
        if not self._pending:
            self._pending = True
            self.after(80, self._draw)

    def _draw(self):
        self._pending = False
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 20:
            return
        if self.home is None:
            self.create_text(w / 2, h / 2, text="нет домашней точки", fill=FG_DIM, font=FONT_UI)
            self._draw_buttons(w)
            return
        proj = LocalProj(*self.home)
        radius = float(self.shared_cfg.get().get('radius_m', 100.0))
        ext = radius * 1.15
        for p in self.route[::4] + ([self.target] if self.target else []) + ([self.pos] if self.pos else []):
            ext = max(ext, math.hypot(*proj.to_xy(*p)) * 1.08)
        if self.man_sc is None:
            # авто: вписать радиус и маршрут, но не крупнее уровня тайлов AUTO_MAX_Z (≈50 м на линейке)
            sc = min((min(w, h) / 2 - 12) / max(ext, 5.0), 2 ** AUTO_MAX_Z / self._m_per_px0())
        else:
            sc = self.man_sc
        cx, cy = w / 2, h / 2
        hx, hy = cx - self.pan[0] * sc, cy + self.pan[1] * sc     # дом на экране
        if self.style != 'scheme':
            # масштаб привязан к целому уровню зума тайлов (авто — не крупнее подобранного)
            m0 = self._m_per_px0()
            lz = math.log2(sc * m0)
            z = max(1, min(22, int(math.floor(lz)) if self.man_sc is None else int(round(lz))))
            sc = 2 ** z / m0
            hx, hy = cx - self.pan[0] * sc, cy + self.pan[1] * sc
            self._draw_tiles(w, h, hx, hy, z)
        self._sc = sc
        self._view = (proj, hx, hy, sc)

        def scr(lat, lon):
            x, y = proj.to_xy(lat, lon)
            return hx + x * sc, hy - y * sc

        r = radius * sc
        if not self.home_default:
            self.create_oval(hx - r, hy - r, hx + r, hy + r, outline="#3d4250", dash=(4, 4))
            self.create_line(hx - 6, hy, hx + 6, hy, fill="#3d4250")
            self.create_line(hx, hy - 6, hx, hy + 6, fill="#3d4250")

        if len(self.route) > 1:                     # предстоящий отрезок: белый пунктир с тёмной обводкой
            line = [c for p in self.route for c in scr(*p)]
            self.create_line(*line, fill="#0b0d10", width=5, capstyle='round', joinstyle='round')
            self.create_line(*line, fill="#ffffff", width=2, dash=(6, 4))
        # Отрезок бледнеет, только когда тот же этап пройден заново (в следующем цикле).
        # Точки, которых в новом цикле уже нет (уменьшили «Точек за цикл»), бледнеют на «Домой».
        kinds, seen, home_cycle = [], set(), None
        for i in range(len(self.trails) - 1, -1, -1):
            tr = self.trails[i]
            key = tr['key']
            gone = isinstance(key, tuple) and home_cycle is not None and home_cycle > tr['cycle']
            kinds.append('cur' if i == len(self.trails) - 1 else ('old' if key in seen or gone else 'cycle'))
            seen.add(key)
            if key == 'home' and home_cycle is None:
                home_cycle = tr['cycle']
        kinds.reverse()
        for layer in ('old', 'cycle', 'cur'):         # снизу вверх: старое под новым
            for tr, kind in zip(self.trails, kinds):
                if kind != layer or len(tr['pts']) < 2:
                    continue
                old = TRAIL_OLD_LIGHT if self.style == 'osm' else TRAIL_OLD_DARK
                color, width = {'cur': (TRAIL_CUR, 3), 'cycle': (TRAIL_CYCLE, 2),
                                'old': (old, 1.5)}[kind]
                self.create_line(*[c for p in tr['pts'] for c in scr(*p)], fill=color, width=width)
        if self.wps:
            ptsc = [scr(*p) for p in self.wps]
            if len(ptsc) > 1:
                line = [c for p in ptsc for c in p]
                if self.loop_var.get() and len(ptsc) > 2:
                    line += list(ptsc[0])
                self.create_line(*line, fill=WP_C, width=1.5, dash=(5, 4))
            for i, (px, py) in enumerate(ptsc):
                cur = self.route_active and i == self.route_idx
                rr = 9 if cur else 7
                self._dot(px, py, rr, WP_C, "#ffffff" if cur else "#3a2a10", 2 if cur else 1)
                self.create_text(px, py, text=str(i + 1), fill="#1a1205", font=("Segoe UI", 7, 'bold'))
        if self.target:
            tx, ty = scr(*self.target)
            self.create_line(tx - 4, ty - 4, tx + 4, ty + 4, fill=WARN_C, width=2)
            self.create_line(tx - 4, ty + 4, tx + 4, ty - 4, fill=WARN_C, width=2)
        if not self.home_default:
            self._dot(hx, hy, 5, BG3, OK_C, 2)

        if self.pos:
            px, py = scr(*self.pos)
            if self.heading is not None:
                ax, ay = math.sin(self.heading), -math.cos(self.heading)
                self.create_line(px, py, px + ax * 14, py + ay * 14, fill="#ffffff", width=2, arrow='last',
                                 arrowshape=(6, 7, 3))
            self._dot(px, py, 6, POS_C, "#ffffff", 2)
            dist = haversine(*self.home, *self.pos)
            self.create_text(8, 8, anchor='nw', text=f"🏠 {dist:.0f} м", fill=FG_DIM, font=FONT_UI)

        # масштабная линейка
        target_px = min(100, w * 0.3)
        raw = target_px / sc
        mag = 10 ** math.floor(math.log10(max(raw, 1e-6)))
        nice = next(m * mag for m in (5, 2, 1) if m * mag <= raw) if raw >= mag else mag
        bar = nice * sc
        y0 = h - 10
        self.create_line(10, y0, 10 + bar, y0, fill=FG_DIM, width=2)
        self.create_line(10, y0 - 3, 10, y0 + 1, fill=FG_DIM)
        self.create_line(10 + bar, y0 - 3, 10 + bar, y0 + 1, fill=FG_DIM)
        label = f"{nice / 1000:g} км" if nice >= 1000 else f"{nice:g} м"
        self.create_text(16 + bar, y0, anchor='w', text=label, fill=FG_DIM, font=FONT_UI)
        if self.search_mark is not None:           # найденное место: белое кольцо и название
            (sl, name) = self.search_mark
            px, py = scr(*sl)
            self.create_oval(px - 7, py - 7, px + 7, py + 7, outline="#0b0d10", width=4)
            self.create_oval(px - 7, py - 7, px + 7, py + 7, outline="#ffffff", width=2)
            self.create_oval(px - 2, py - 2, px + 2, py + 2, fill="#ffffff", outline="")
            short = name if len(name) <= 32 else name[:31] + "…"
            self.create_text(px + 11, py - 9, anchor='sw', text=short, fill="#0b0d10", font=FONT_UI)
            self.create_text(px + 10, py - 10, anchor='sw', text=short, fill="#ffffff", font=FONT_UI)
        if self._pick_dot is not None:
            px, py = scr(*self._pick_dot)
            self._reticle(px, py)               # прицел — не путать с красной точкой позиции
        self._draw_buttons(w)


# ------------------------------------------------------------------
# Окно настроек
# ------------------------------------------------------------------

class ConfigWindow(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.shared_cfg = app.shared_cfg
        self.title("Настройки")
        self.configure(bg=BG)
        self.resizable(False, True)
        self.vars, self.labels, self.kinds = {}, {}, {}
        self.widgets = {}
        self._apply_job = None
        self._suspend = False
        self._saved = load_config()
        self.after(60, lambda: apply_dark_titlebar(self))
        apply_icon(self, app.root)
        self.protocol('WM_DELETE_WINDOW', self.close)

        cfg = self.shared_cfg.get()

        # нижняя строка кнопок закреплена, всё остальное прокручивается
        btns = ttk.Frame(self, padding=(12, 8, 12, 10))
        btns.pack(side='bottom', fill='x')
        tk.Frame(self, bg=BORDER, height=1).pack(side='bottom', fill='x')
        holder = ttk.Frame(self)
        holder.pack(side='top', fill='both', expand=True)
        self.vsb = ttk.Scrollbar(holder, orient='vertical')
        self.canvas = tk.Canvas(holder, bg=BG, highlightthickness=0, bd=0,
                                yscrollcommand=self._on_yscroll)
        self.canvas.pack(side='left', fill='both', expand=True)
        self.vsb.configure(command=self.canvas.yview)
        body = ttk.Frame(self.canvas, padding=(12, 12, 12, 4))
        self._body_id = self.canvas.create_window(0, 0, window=body, anchor='nw')
        body.bind('<Configure>', self._on_body_configure)
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfigure(self._body_id, width=e.width))
        for ev in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
            self.bind(ev, self._on_scroll_wheel)
        self._body = body
        self._btns = btns
        self._sections = {}
        body.columnconfigure(0, weight=1)
        for row, (title, keys) in enumerate(LAYOUT):
            lf = self._section(body, row, title)
            for r, key in enumerate(keys):
                self._field(lf, r, key, cfg)

        # большой ползунок скорости
        sp = self._section(body, len(LAYOUT), "Скорость блуждания")
        sp.columnconfigure(1, weight=0)
        sp.columnconfigure(0, weight=1)
        self.speed_var = tk.DoubleVar(value=cfg['speed_kmph'])
        self.scale = ttk.Scale(sp, from_=1, to=300, variable=self.speed_var, command=self._on_scale)
        self.scale.grid(row=0, column=0, sticky='ew')
        self.scale_lbl = ttk.Label(sp, text=f"{cfg['speed_kmph']:.1f} км/ч", style='Big.TLabel', width=10, anchor='e')
        self.scale_lbl.grid(row=0, column=1, padx=(10, 0))
        self.scale.bind('<MouseWheel>', self._on_scale_wheel)
        self.scale.bind('<Button-4>', self._on_scale_wheel)
        self.scale.bind('<Button-5>', self._on_scale_wheel)
        self.scale_title = self._sections["Скорость блуждания"]['lbl']
        self._sync_scale()

        sv = ttk.Button(btns, text="💾", style='Accent.TButton', command=self.save, width=3)
        sv.pack(side='left')
        Tooltip(sv, "Сохранить настройки в wander_config.json")
        self.geo_btn = ttk.Button(btns, text="➤", command=self._toggle_geo, width=3)
        self.geo_btn.pack(side='left', padx=(8, 0))
        Tooltip(self.geo_btn, "Выдать/отозвать Яндекс.Картам права геолокации.\n"
                              "Состояние запоминается сразу.")
        hz = ttk.Label(btns, textvariable=app.hz_var, foreground=FG_DIM)
        hz.pack(side='left', padx=(12, 0))
        hz_ic = ttk.Label(btns, text="📶", foreground=FG_DIM, font=FONT_EMOJI)
        hz_ic.pack(side='left', padx=(10, 0), before=hz)
        for w_ in (hz, hz_ic):
            Tooltip(w_, "Фактическая частота отправки координат")
        self.state_lbl = ttk.Label(btns, text="")
        self.state_lbl.pack(side='right')
        self._update_geo_btn()
        self._update_dirty()

        # ширина — по содержимому со всеми раскрытыми группами, высота — сохранённая
        self.update_idletasks()
        self._full_w = body.winfo_reqwidth() + self.vsb.winfo_reqwidth()
        pos = _read_json(CONFIG_WINDOW_STATE_PATH)
        for title in pos.get('collapsed', []):
            if title in self._sections:
                self._set_section(self._sections[title], False, relayout=False)
        self.update_idletasks()
        self._full_h = body.winfo_reqheight() + btns.winfo_reqheight() + 1
        h = int(pos.get('h', self._full_h))
        h = max(150, min(h, self._full_h))
        geo = f"{self._full_w}x{h}"
        if 'x' in pos and 'y' in pos:
            geo += f"+{int(pos['x'])}+{int(pos['y'])}"
        self.geometry(geo)
        self.minsize(self._full_w, min(150, self._full_h))
        self.maxsize(self._full_w, self._full_h)

    # -- сворачиваемые группы ---------------------------------------------
    def _section(self, parent, row, title):
        """Группа настроек: заголовок на всю ширину (× — свернуть, – — свёрнуто) и рамка.
        Свёрнутую открывает клик по любой части строки, раскрытую закрывает клик
        по правой половине."""
        wrap = ttk.Frame(parent)
        wrap.grid(row=row, column=0, sticky='ew', pady=(0, 6))
        wrap.columnconfigure(0, weight=1)
        head = tk.Frame(wrap, bg=BG, cursor='hand2')
        head.grid(row=0, column=0, sticky='ew')
        lbl = tk.Label(head, text=title, bg=BG, fg=ACCENT, font=FONT_UI_B, cursor='hand2')
        lbl.pack(side='left')
        sym = tk.Label(head, text="×", bg=BG, fg=FG_DIM, font=("Segoe UI", 11), cursor='hand2', width=2)
        sym.pack(side='right')
        box = tk.Frame(wrap, bg=BG, highlightthickness=1, highlightbackground=BORDER, highlightcolor=BORDER)
        box.grid(row=1, column=0, sticky='ew', pady=(2, 0))
        inner = ttk.Frame(box, padding=(10, 4, 10, 6))
        inner.pack(fill='x')
        inner.columnconfigure(1, weight=1)
        sec = {'title': title, 'head': head, 'box': box, 'sym': sym, 'open': True, 'lbl': lbl}
        for w in (head, lbl, sym):
            w.bind('<Button-1>', lambda e, s=sec: self._on_section_click(e, s))
            w.bind('<Enter>', lambda e, s=sec: s['sym'].configure(fg=FG))
            w.bind('<Leave>', lambda e, s=sec: s['sym'].configure(fg=FG_DIM))
        self._sections[title] = sec
        return inner

    def _on_section_click(self, e, sec):
        if not sec['open']:
            self._set_section(sec, True)
        elif e.x_root - sec['head'].winfo_rootx() > sec['head'].winfo_width() / 2:
            self._set_section(sec, False)

    def _set_section(self, sec, opened, relayout=True):
        sec['open'] = opened
        if opened:
            sec['box'].grid()
        else:
            sec['box'].grid_remove()
        sec['sym'].configure(text="×" if opened else "–")
        if relayout:
            self._relayout_height()

    def _relayout_height(self):
        """После свёртки/развёртки: окно показывало всё — подгоняем по новой высоте,
        иначе оставляем высоту (не больше полной)."""
        self.update_idletasks()
        old_full = self._full_h
        self._full_h = self._body.winfo_reqheight() + self._btns.winfo_reqheight() + 1
        cur = self.winfo_height()
        new_h = self._full_h if cur >= old_full - 2 else min(cur, self._full_h)
        self.minsize(self._full_w, min(150, self._full_h))
        self.maxsize(self._full_w, self._full_h)
        self.geometry(f"{self._full_w}x{new_h}")
        self._on_body_configure()

    # -- прокрутка ------------------------------------------------------
    def _on_body_configure(self, _e=None):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))

    def _on_yscroll(self, first, last):
        """Полоса прокрутки видна, только когда содержимое не помещается."""
        self.vsb.set(first, last)
        if float(first) <= 0.0 and float(last) >= 1.0:
            self.vsb.pack_forget()
        elif not self.vsb.winfo_ismapped():
            self.vsb.pack(side='right', fill='y', before=self.canvas)

    def _on_scroll_wheel(self, e):
        if self.vsb.winfo_ismapped():
            self.canvas.yview_scroll(-wheel_dir(e) * 3, 'units')

    # -- построение полей -----------------------------------------------
    def _field(self, parent, row, key, cfg):
        label, kind, lo, hi, step, tip = FIELDS[key]
        self.kinds[key] = kind
        if kind == 'bool':
            var = tk.BooleanVar(value=bool(cfg[key]))
            w = ttk.Checkbutton(parent, text=label, variable=var)
            w.grid(row=row, column=0, columnspan=2, sticky='w', pady=2)
            self.labels[key] = None
        else:
            lbl = ttk.Label(parent, text=label)
            lbl.grid(row=row, column=0, sticky='w', pady=2, padx=(0, 10))
            self.labels[key] = lbl
            if kind == 'path':
                var = tk.StringVar(value=str(cfg[key]))
                fr = ttk.Frame(parent)
                fr.grid(row=row, column=1, sticky='e')
                w = ttk.Entry(fr, textvariable=var, width=16)
                w.pack(side='left')
                ttk.Button(fr, text="📂", style='Icon.TButton',
                           command=lambda v=var: self._browse(v)).pack(side='left', padx=(4, 0))
            elif kind == 'text':
                var = tk.StringVar(value=str(cfg[key]))
                w = ttk.Entry(parent, textvariable=var, width=22)
                w.grid(row=row, column=1, sticky='e')
            elif kind == 'choice':
                var = tk.StringVar(value=PROFILE_LABELS.get(cfg[key], 'Авто'))
                w = ttk.Combobox(parent, textvariable=var, values=list(PROFILE_LABELS.values()),
                                 state='readonly', width=9)
                w.grid(row=row, column=1, sticky='e')
            elif kind == 'font':
                var = tk.StringVar(value=str(cfg[key]))
                fams = sorted({f for f in tkfont.families(self) if not f.startswith('@')})
                w = ttk.Combobox(parent, textvariable=var, values=fams, width=16)
                w.grid(row=row, column=1, sticky='e')
            elif kind == 'color':
                var = tk.StringVar(value=str(cfg[key]))
                w = tk.Button(parent, textvariable=var, relief='flat', bd=0, width=9, font=FONT_UI,
                              cursor='hand2')
                w.configure(command=lambda v=var, b=w: self._pick_color(v, b))
                self._paint_swatch(w, var.get())
                w.grid(row=row, column=1, sticky='e')
            else:
                var = tk.StringVar(value=self._fmt(cfg[key], step, kind))
                w = ttk.Spinbox(parent, textvariable=var, from_=lo, to=hi, increment=step, width=8)
                w.grid(row=row, column=1, sticky='e')
                for ev in ('<MouseWheel>', '<Button-4>', '<Button-5>'):
                    w.bind(ev, lambda e, k=key: self._wheel(e, k))
            if tip:
                Tooltip(lbl, tip)
        if tip:
            Tooltip(w, tip)
        self.vars[key] = var
        self.widgets[key] = w
        var.trace_add('write', lambda *_: self._schedule_apply())

    @staticmethod
    def _fmt(value, step, kind):
        if kind == 'int':
            return str(int(value))
        dec = 0 if step >= 1 else len(f"{step:g}".split('.')[-1])
        return f"{float(value):.{dec}f}" if dec else f"{float(value):g}"

    def _wheel(self, e, key):
        _label, kind, lo, hi, base, _tip = FIELDS[key]
        if key in self.widgets and self.widgets[key].instate(['disabled']):
            return 'break'                       # серое поле колёсиком не меняется
        step = SHIFT_STEP.get(key, base * 10) if e.state & 0x0001 else base
        try:
            cur = float(self.vars[key].get().replace(',', '.'))
        except Exception:
            cur = float(self.shared_cfg.get()[key])
        new = max(lo, min(hi, cur + wheel_dir(e) * step))
        self.vars[key].set(self._fmt(round(new, 4), base, kind))
        return 'break'

    def _browse(self, var):
        path = filedialog.askopenfilename(parent=self, title="Выберите dnconsole.exe",
                                          filetypes=[("dnconsole.exe", "dnconsole.exe"), ("Все файлы", "*.*")])
        if path:
            var.set(path)

    @staticmethod
    def _contrast(hex_color):
        try:
            h = hex_color.lstrip('#')
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return "#000000" if (r * 299 + g * 587 + b * 114) / 1000 > 140 else "#ffffff"
        except Exception:
            return "#ffffff"

    def _paint_swatch(self, btn, color):
        try:
            btn.configure(bg=color, activebackground=color, fg=self._contrast(color))
        except tk.TclError:
            pass

    def _pick_color(self, var, btn):
        res = colorchooser.askcolor(color=var.get(), title="Цвет текста лога", parent=self)
        if res and res[1]:
            var.set(res[1])
            self._paint_swatch(btn, res[1])

    # -- применение -----------------------------------------------------
    def _schedule_apply(self):
        if self._suspend:
            return
        if self._apply_job:
            self.after_cancel(self._apply_job)
        self._apply_job = self.after(350, self._apply_now)

    def _apply_now(self):
        self._apply_job = None
        parsed = {}
        for key, var in self.vars.items():
            label, kind, lo, hi, _step, _tip = FIELDS[key]
            ok = True
            try:
                if kind == 'bool':
                    parsed[key] = 1 if var.get() else 0
                elif kind == 'choice':
                    parsed[key] = {v: k for k, v in PROFILE_LABELS.items()}.get(var.get(), 'car')
                elif kind in ('int', 'float'):
                    val = float(var.get().replace(',', '.'))
                    val = max(lo, min(hi, val))
                    parsed[key] = int(round(val)) if kind == 'int' else val
                elif kind == 'color':
                    self.winfo_rgb(var.get())
                    parsed[key] = var.get()
                else:
                    parsed[key] = var.get().strip()
            except Exception:
                ok = False
            if self.labels.get(key) is not None:
                self.labels[key].configure(style='TLabel' if ok else 'Err.TLabel')
        if not parsed:
            return
        changed = {k: v for k, v in parsed.items() if self.shared_cfg.get().get(k) != v}
        if not changed:
            return
        self.shared_cfg.update(**changed)
        if self._scale_key() in changed or 'osrm_enabled' in changed:
            self._sync_scale()
        self.app.on_config_applied(changed)
        self._update_dirty()

    def _scale_key(self):
        """Ползунок — скорость по дорогам при включённом OSRM, иначе без OSRM."""
        return 'speed_osrm' if self.shared_cfg.get()['osrm_enabled'] else 'speed_kmph'

    def _sync_scale(self):
        key = self._scale_key()
        v = self.shared_cfg.get()[key]
        self.speed_var.set(v)
        self.scale_lbl.configure(text=f"{v:.1f} км/ч")
        self.scale_title.configure(text="Скорость по дорогам" if key == 'speed_osrm' else "Скорость без OSRM")

    def _on_scale(self, val):
        v = round(float(val) * 2) / 2
        key = self._scale_key()
        self.shared_cfg.update(**{key: v})
        self.scale_lbl.configure(text=f"{v:.1f} км/ч")
        self.sync_from_cfg([key])
        self._update_dirty()

    def _on_scale_wheel(self, e):
        v = max(1.0, min(300.0, self.speed_var.get() + wheel_dir(e) * (10 if e.state & 1 else 1)))
        self.speed_var.set(v)
        self._on_scale(v)
        return 'break'

    def sync_from_cfg(self, keys):
        cfg = self.shared_cfg.get()
        self._suspend = True
        try:
            for k in keys:
                if k in self.vars:
                    _l, kind, _lo, _hi, step, _t = FIELDS[k]
                    if kind in ('int', 'float'):
                        self.vars[k].set(self._fmt(cfg[k], step, kind))
                    elif kind == 'bool':
                        self.vars[k].set(bool(cfg[k]))
                    elif kind == 'choice':
                        self.vars[k].set(PROFILE_LABELS.get(cfg[k], 'Авто'))
                if k in ('speed_kmph', 'speed_osrm', 'osrm_enabled'):
                    self._sync_scale()
        finally:
            self._suspend = False
        self._update_dirty()

    def _update_dirty(self):
        cfg = self.shared_cfg.get()
        dirty = any(cfg.get(k) != self._saved.get(k) for k in DEFAULT_CONFIG
                    if k not in ('geo_permission_granted', 'dnconsole_path'))
        self.state_lbl.configure(text="● изменено" if dirty else "✓ сохранено",
                                 style='Warn.TLabel' if dirty else 'Ok.TLabel')

    def save(self):
        if self._apply_job:
            self.after_cancel(self._apply_job)
            self._apply_now()
        cur = self.shared_cfg.get()
        if save_config(cur):
            self._log_changes(self._saved, cur)
            self._saved = cur
            self._update_dirty()
        else:
            self.state_lbl.configure(text="✖ ошибка", style='Err.TLabel')

    @staticmethod
    def _show(key, value):
        kind = FIELDS[key][1]
        if key == 'carto_key':                     # ключ в лог целиком не пишем
            return ("…" + str(value)[-4:]) if value else "—"
        if kind == 'bool':
            return "вкл" if value else "выкл"
        if kind == 'choice':
            return PROFILE_LABELS.get(value, value)
        if kind == 'float':
            return f"{float(value):g}"
        return str(value)

    def _log_changes(self, old, new):
        lines = [f"   {FIELDS[k][0]}: {self._show(k, old.get(k))} → {self._show(k, new[k])}"
                 for k in DEFAULT_CONFIG
                 if k in FIELDS and old.get(k) != new.get(k)]
        if lines:
            self.app.log("💾 Настройки сохранены:", 'success')
            for ln in lines:
                self.app.log(ln, 'muted')
        else:
            self.app.log("💾 Настройки сохранены (без изменений).", 'success')

    def _update_geo_btn(self):
        on = bool(self.shared_cfg.get().get('geo_permission_granted', 0))
        self.geo_btn.configure(style='Play.TButton' if on else 'TButton')

    def _toggle_geo(self):
        cfg = self.shared_cfg.get()
        new_state = 0 if cfg.get('geo_permission_granted', 0) else 1
        self.shared_cfg.update(geo_permission_granted=new_state)
        self._update_geo_btn()
        if is_valid_dnconsole(cfg.get('dnconsole_path', '')):
            def work(path=cfg['dnconsole_path'], index=int(cfg.get('index', 0)), grant=bool(new_state)):
                def log(text, tag='normal'):
                    self.app.msg_queue.put({'type': 'log', 'text': text, 'tag': tag})
                err = send_geo_permission_commands(path, index, grant, log)
                if not grant:
                    kill_dnconsole_processes()
                word = 'выдано' if grant else 'отозвано'
                text, tag = (f"Geo-разрешение НЕ {word}: {err}", 'error') if err else \
                            (f"Geo-разрешение {word}.", 'success')
                play_sound(SOUND_ADB_ERR if err else SOUND_GEO_ON if grant else SOUND_GEO_OFF)
                self.app.msg_queue.put({'type': 'log', 'text': text, 'tag': tag})
            threading.Thread(target=work, daemon=True).start()
        # состояние запоминается в файле сразу, не трогая остальные несохранённые поля
        saved = load_config()
        saved['geo_permission_granted'] = new_state
        save_config(saved)
        self._saved['geo_permission_granted'] = new_state

    def close(self):
        if self._apply_job:
            self.after_cancel(self._apply_job)
            self._apply_now()
        _write_json(CONFIG_WINDOW_STATE_PATH, {'x': self.winfo_x(), 'y': self.winfo_y(),
                                               'h': self.winfo_height(),
                                               'collapsed': [t for t, s in self._sections.items()
                                                             if not s['open']]})
        self.app.config_window = None
        self.destroy()


# ------------------------------------------------------------------
# Главное окно
# ------------------------------------------------------------------

class WandererApp:
    def __init__(self, root):
        self.root = root
        root.title(f"Wanderer v{APP_VERSION}")
        root.configure(bg=BG)
        root.minsize(50, 20)
        self.wstate = _read_json(WINDOW_STATE_PATH)
        try:
            ws = self.wstate
            root.geometry(f"{max(50, int(ws['width']))}x{max(20, int(ws['height']))}+{int(ws['x'])}+{int(ws['y'])}")
        except Exception:
            root.geometry("520x560")
        root.protocol('WM_DELETE_WINDOW', self._on_close)

        self.shared_cfg = SharedConfig(load_config())
        self._emu_found = detect_emulator(self.shared_cfg.get())   # один раз при запуске
        if self._emu_found:
            self.shared_cfg.update(dnconsole_path=self._emu_found[0], index=self._emu_found[1])
        setup_style(root)
        self.worker = None
        self.config_window = None
        self._search_job, self._search_seq, self._search_res = None, 0, []
        self._search_pop = self._search_lb = None
        self._search_ll, self._search_last_text = None, ''
        self.msg_queue = queue.Queue()
        self.running = False
        self.paused = False
        self.speed_key = 'speed_kmph'

        self.home_var = tk.StringVar()
        self.phase = 'stop'
        self.timer_var = tk.StringVar(value="00:00")
        self.segment_var = tk.StringVar(value="—")
        self.speed_var = tk.StringVar(value="—")
        self.hz_var = tk.StringVar(value="—")

        self._build_ui()
        root.after(80, lambda: apply_dark_titlebar(root))
        if not set_window_icon(root):              # нет файла значка — берём вшитый в exe
            root.after(50, lambda: set_exe_icon(root))
            root.after(600, lambda: set_exe_icon(root))
        self._apply_log_font()
        install_clipboard_fix(root)

        root.bind_all('<Key-1>', self._on_key_1)
        root.bind_all('<Key-2>', self._on_key_2)
        root.bind_all('<Return>', self._on_key_enter)

        if self._emu_found:
            self.log(f"📱 Эмулятор: {Path(self._emu_found[0]).parent}, индекс {self._emu_found[1]}", 'muted')
        else:
            self.log("📱 Запущенный LDPlayer не найден — путь и индекс из настроек.", 'muted')
        self._try_autofill_home_from_clipboard()
        root.after(200, self._autostart)
        root.after(100, self._poll_queue)
        root.focus_set()

    # -- интерфейс ------------------------------------------------------
    def _build_ui(self):
        head = ttk.Frame(self.root, style='Card.TFrame', padding=(10, 8, 10, 6))
        head.pack(fill='x', side='top')

        r1 = ttk.Frame(head, style='Card.TFrame')
        r1.pack(fill='x')
        self.home_entry = ttk.Entry(r1, textvariable=self.home_var, width=22, font=FONT_MONO)
        self.home_entry.pack(side='left', ipady=1)
        self.home_entry.bind('<Return>', self._on_entry_enter)
        self.home_entry.bind('<KP_Enter>', self._on_entry_enter)
        self.home_entry.bind('<KeyRelease>', self._on_entry_key, add='+')
        self.home_entry.bind('<Down>', lambda e: self._search_move(1))
        self.home_entry.bind('<Up>', lambda e: self._search_move(-1))
        self.home_entry.bind('<Escape>', lambda e: (self._search_close(), 'break')[1])
        self.home_entry.bind('<FocusOut>', lambda e: self.root.after(250, self._search_close_if_unfocused), add='+')
        Tooltip(self.home_entry, "lat, lon — Enter: новый дом\n"
                                 "Текст — поиск адреса или места (OSM); выбор — метка и меню на карте,\n"
                                 "сразу Enter или 🏠 — найденное место станет домом")
        buttons = [
            ("🏠", 'Icon.TButton', self._on_key_1, "ЛКМ — новая домашняя точка из буфера (клавиша 1)\n"
                                                    "ПКМ — показать дом на карте, карта, поверх всех окон"),
            ("▶", 'Run.TButton', self._on_play_pause_click, "Старт / пауза (2 — пауза, Enter — дальше)"),
            ("🚗", 'OsrmOff.TButton', self._on_osrm_click, "ЛКМ — маршруты по дорогам (OSRM) вкл / выкл\n"
                                                         "ПКМ — профиль: авто, байк, пешком\n"
                                                         "Не сохраняется — при запуске берётся из настроек"),
            ("⚙", 'Icon.TButton', self._open_config_window, "Настройки"),
        ]
        for text, style, cmd, tip in buttons:
            b = ttk.Button(r1, text=text, style=style, command=cmd, width=3, takefocus=0)
            b.pack(side='left', padx=(4, 0))
            Tooltip(b, tip)
            if text == "▶":
                self.play_btn = b
            elif text == "🏠":
                self.home_btn = b
            elif text == "🚗":
                self.osrm_btn = b
        self.pin_var = tk.BooleanVar(value=False)
        self._set_pin(bool(self.wstate.get('topmost', 0)))
        mk = dict(tearoff=0, bg=BG2, fg=FG, activebackground=SEL, activeforeground='#ffffff',
                  bd=0, font=FONT_UI, selectcolor=FG)
        self.home_menu = tk.Menu(self.root, **mk)
        self.home_menu.add_command(label="🏠 Показать дом на карте", command=self._show_home_on_map)
        self.map_var = tk.BooleanVar(value=True)     # уточняется ниже, после map_shown
        self.home_menu.add_checkbutton(label="🗺 Показать карту", variable=self.map_var,
                                       command=lambda: self._set_map(bool(self.map_var.get())))
        self.home_menu.add_checkbutton(label="📌 Поверх всех окон", variable=self.pin_var,
                                       command=lambda: self._set_pin(bool(self.pin_var.get())))
        self.home_btn.bind('<Button-3>', lambda e: self.home_menu.tk_popup(e.x_root, e.y_root))
        self.profile_var = tk.StringVar(value=self.shared_cfg.get()['route_profile'])
        self.osrm_menu = tk.Menu(self.root, **mk)
        for prof in ('car', 'bike', 'foot'):
            self.osrm_menu.add_radiobutton(label=f"{OSRM_ICONS[prof]}  {PROFILE_LABELS[prof]}",
                                           variable=self.profile_var, value=prof,
                                           command=self._on_profile_pick)
        self.osrm_btn.bind('<Button-3>', lambda e: self.osrm_menu.tk_popup(e.x_root, e.y_root))
        self._update_osrm_btn()

        r2 = ttk.Frame(head, style='Card.TFrame')
        r2.pack(fill='x', pady=(6, 0))
        self.status_dot = tk.Label(r2, text="●", fg=ERR_C, bg=BG2, font=("Segoe UI", 11))
        self.status_dot.pack(side='left', padx=(0, 8))
        self.dot_tip = Tooltip(self.status_dot, PHASES['stop'][1])

        def item(icon, var, color, tip, width=None):
            ws = []
            if icon:
                ic = ttk.Label(r2, text=icon, style='CardDim.TLabel')
                ic.pack(side='left', padx=(0, 2))
                ws.append(ic)
            val = tk.Label(r2, textvariable=var, fg=color, bg=BG2, font=FONT_UI_B,
                           width=width or 0, anchor='w')
            val.pack(side='left', padx=(0, 10))
            ws.append(val)
            for w in ws:
                Tooltip(w, tip)
            return ws

        item("⏱", self.timer_var, OK_C, "Время с начала движения")
        item("⏳", self.segment_var, WARN_C, "Осталось на текущем отрезке / стоянке")
        sp = item("💨", self.speed_var, ACCENT, "Текущая / заданная скорость, км/ч.\n"
                                                "Колёсико — изменить заданную (Shift — шаг 10).",
                  width=7)                                # место под «123/456»
        for w in sp:
            w.bind('<MouseWheel>', self._on_speed_wheel)
            w.bind('<Button-4>', self._on_speed_wheel)
            w.bind('<Button-5>', self._on_speed_wheel)

        self.paned = tk.PanedWindow(self.root, orient='vertical', bg=BG2, sashwidth=5, bd=0,
                                    sashrelief='flat', opaqueresize=True)
        self.paned.pack(fill='both', expand=True)
        self.map = MiniMap(self.paned, self.shared_cfg)
        self.map.set_style(self.wstate.get('map_style', 'osm'))
        self.map.on_home_pick = self._on_map_home_pick
        self.map.on_route_cmd = self._on_route_cmd

        log_frame = ttk.Frame(self.paned)
        self._build_stage_panel(log_frame)
        sb = ttk.Scrollbar(log_frame, orient='vertical')
        sb.pack(side='right', fill='y')
        self.log_text = tk.Text(log_frame, bg=LOG_BG, fg=FG, insertbackground=FG, relief='flat', bd=0,
                                wrap='word', takefocus=0, yscrollcommand=sb.set, state='disabled',
                                padx=10, pady=8, selectbackground=SEL, highlightthickness=0)
        self.log_text.pack(fill='both', expand=True)
        sb.configure(command=self.log_text.yview)
        self.log_frame = log_frame

        menu = tk.Menu(self.root, tearoff=0, bg=BG2, fg=FG, activebackground=SEL, activeforeground='#fff', bd=0)
        menu.add_command(label="Копировать", command=lambda: self.log_text.event_generate('<<Copy>>'))
        menu.add_command(label="Очистить лог", command=self._clear_log)
        self.log_text.bind('<Button-3>', lambda e: menu.tk_popup(e.x_root, e.y_root))

        self.map_shown = bool(self.wstate.get('show_map', 1))
        self.map_var.set(self.map_shown)
        if self.map_shown:
            self.paned.add(self.map, height=int(self.wstate.get('map_h', 200)), minsize=60, stretch='never')
        self.paned.add(log_frame, minsize=30, stretch='always')

    def _build_stage_panel(self, parent):
        """Невысокая панель над логом: что за отрезок сейчас проходится."""
        pan = tk.Frame(parent, bg=BG2, padx=10, pady=5)
        pan.pack(side='top', fill='x')
        tk.Frame(parent, bg=BORDER, height=1).pack(side='top', fill='x')
        r1 = tk.Frame(pan, bg=BG2)
        r1.pack(fill='x')
        self.st_title = tk.Label(r1, text="—", bg=BG2, fg=FG, font=FONT_UI_B, anchor='w')
        self.st_title.pack(side='left')
        self.st_cycle = tk.Label(r1, text="", bg=BG2, fg=FG_DIM, font=FONT_UI)
        self.st_cycle.pack(side='right')
        r2 = tk.Frame(pan, bg=BG2)
        r2.pack(fill='x')
        self.st_sub = tk.Label(r2, text="", bg=BG2, fg=FG_DIM, font=FONT_UI, anchor='w')
        self.st_sub.pack(side='left')
        self.st_prog = tk.Label(r2, text="", bg=BG2, fg=FG, font=FONT_UI_B)
        self.st_prog.pack(side='right')
        self.st_bar = tk.Canvas(pan, height=4, bg=FIELD, highlightthickness=0, bd=0)
        self.st_bar.pack(fill='x', pady=(4, 0))
        self.st_bar.bind('<Configure>', lambda e: self._draw_stage_bar())
        self.stage_info = None
        self.stage_done = 0.0

    def _set_stage(self, m):
        if m.get('key') is not None:
            self.map.start_trail(m['key'], m.get('cycle', 0))
        self.stage_info = m
        self.stage_done = 0.0
        color = PHASES.get(m['phase'], (FG, ''))[0]
        self.st_title.configure(text=m['title'], fg=color)
        self.st_sub.configure(text=m['sub'])
        self.st_cycle.configure(text=f"цикл {m['cycle']}" if m.get('cycle') else "")
        self._update_stage_progress(0.0)

    def _update_stage_progress(self, done):
        m = self.stage_info
        if not m:
            return
        self.stage_done = done
        if m['unit'] == 'm':
            self.st_prog.configure(text=f"{fmt_m(done)} / {fmt_m(m['total'])}")
        else:
            self.st_prog.configure(text=f"{fmt_time(done)} / {fmt_time(m['total'])}")
        self._draw_stage_bar()

    def _draw_stage_bar(self):
        c = self.st_bar
        c.delete('all')
        m = self.stage_info
        if not m or m['total'] <= 0:
            return
        frac = max(0.0, min(1.0, self.stage_done / m['total']))
        color = PHASES.get(m['phase'], (ACCENT, ''))[0]
        c.create_rectangle(0, 0, c.winfo_width() * frac, 4, fill=color, width=0)

    def _apply_log_font(self):
        cfg = self.shared_cfg.get()
        family = cfg.get('log_font_family') or 'Consolas'
        size = int(cfg.get('log_font_size', 9))
        color = cfg.get('log_font_color') or FG
        base, bold = (family, size), (family, size, 'bold')
        self.log_text.configure(font=base, fg=color)
        for tag, fg in (('normal', color), ('accent', color), ('muted', FG_DIM), ('success', OK_C),
                        ('warning', WARN_C), ('error', ERR_C), ('info', ACCENT),
                        ('hint', MAGENTA_C)):
            self.log_text.tag_configure(tag, foreground=fg, font=base)
        self.log_text.tag_configure('home', foreground=ACCENT, font=bold)

    def _set_pin(self, on):
        self.pinned = on
        self.pin_var.set(on)
        self.root.attributes('-topmost', on)

    def _show_home_on_map(self):
        if not self.map_shown:
            self._toggle_map()
        if not self.map.show_home():
            self.log("Домашняя точка ещё не задана.", 'hint')

    def _set_map(self, show):
        if show != self.map_shown:
            self._toggle_map()

    def _toggle_map(self):
        if self.map_shown:
            self.wstate['map_h'] = self.map.winfo_height()
            self.paned.forget(self.map)
        else:
            self.paned.add(self.map, before=self.log_frame, height=int(self.wstate.get('map_h', 200)),
                           minsize=60, stretch='never')
        self.map_shown = not self.map_shown
        if hasattr(self, 'map_var'):
            self.map_var.set(self.map_shown)

    # -- координаты -----------------------------------------------------
    @staticmethod
    def _parse_latlon(s):
        lat, lon = map(float, s.strip().replace(' ', '').split(','))
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError
        return lat, lon

    def _try_autofill_home_from_clipboard(self):
        try:
            lat, lon = self._parse_latlon(self.root.clipboard_get())
            self.home_var.set(f"{lat}, {lon}")
        except Exception:
            pass

    # -- запуск / управление --------------------------------------------
    def _worker_alive(self):
        return self.worker is not None and self.worker.is_alive()

    def _autostart(self):
        if self._worker_alive():
            return
        try:
            lat, lon = self._parse_latlon(self.home_var.get())
        except Exception:
            self.log("Скопируйте координаты (lat,lon) и нажмите «🏠» или клавишу «1». "
                     "Или укажите точку на карте (ПКМ → «Сюда маршрутом / мгновенно»).", 'hint')
            return
        self._begin_worker(lat, lon)

    def _begin_worker(self, lat, lon):
        cfg = self.shared_cfg.get()
        if not is_valid_dnconsole(cfg['dnconsole_path']):
            self.log(f"dnconsole.exe не найден: {cfg['dnconsole_path']}. Укажите путь в настройках ⚙.", 'error')
            return
        self.map.set_home(lat, lon)
        self.worker = WandererWorker(self.shared_cfg, (lat, lon), self.msg_queue)
        self.worker.start()
        self.running, self.paused = True, False
        self._set_play_pause_icon()

    def _on_play_pause_click(self):
        if not self._worker_alive():
            try:
                lat, lon = self._parse_latlon(self.home_var.get())
            except Exception:
                self.log("Нет корректных координат в поле — вставьте их (🏠) и повторите.", 'error')
                return
            self.log(f"▶ Старт: {lat}, {lon}", 'info')
            self._begin_worker(lat, lon)
        elif self.worker.pause_event.is_set():
            self._resume()
        else:
            self._pause()

    def _pause(self):
        if self._worker_alive() and not self.worker.pause_event.is_set():
            self.worker.pause_event.set()
            self.log("⏸ Пауза", 'warning')
            self.paused = True
            self._set_play_pause_icon()

    def _resume(self):
        if self._worker_alive() and self.worker.pause_event.is_set():
            self.worker.pause_event.clear()
            self.log("⏩ Движение", 'success')
            self.paused = False
            self._set_play_pause_icon()

    # -- кнопка OSRM (в файл не пишет; 💾 в настройках сохранит текущее) --
    def _update_osrm_btn(self):
        cfg = self.shared_cfg.get()
        prof = cfg['route_profile']
        self.profile_var.set(prof)
        self.osrm_btn.configure(text=OSRM_ICONS.get(prof, '🚗'),
                                style=OSRM_STYLES.get(prof, 'OsrmCar.TButton') if cfg['osrm_enabled']
                                else 'OsrmOff.TButton')

    def _set_osrm(self, **kw):
        self.shared_cfg.update(**kw)
        self._update_osrm_btn()
        if self.config_window is not None:
            self.config_window.sync_from_cfg(list(kw))
        cfg = self.shared_cfg.get()
        label = PROFILE_LABELS.get(cfg['route_profile'], '')
        self.log(f"🛣 Маршруты по дорогам: {label}" if cfg['osrm_enabled'] else "🛣 Маршруты по дорогам выключены",
                 'muted')

    def _on_osrm_click(self):
        self._set_osrm(osrm_enabled=0 if self.shared_cfg.get()['osrm_enabled'] else 1)

    def _on_profile_pick(self):
        prof = self.profile_var.get()
        if prof != self.shared_cfg.get()['route_profile']:
            self._set_osrm(route_profile=prof)

    def _set_play_pause_icon(self):
        moving = self.running and not self.paused
        self.play_btn.configure(text="⏸" if moving else "▶", style='Hold.TButton' if moving else 'Run.TButton')
        if not self.running:
            key = 'stop'
        elif self.paused:
            key = 'pause'
        else:
            key = self.phase if self.phase != 'stop' else 'start'
        color, tip = PHASES[key]
        self.status_dot.configure(fg=color)
        self.dot_tip.text = tip

    def _focus_is_input(self):
        try:
            w = self.root.focus_get()
            return w is not None and w.winfo_class() in INPUT_CLASSES
        except Exception:
            return False

    def _on_key_1(self, event=None):
        if event is not None and self._focus_is_input():
            return
        coords = None
        try:
            if self._search_ll is not None:        # только что выбрано место из поиска
                coords = self._parse_latlon(self.home_var.get())
            else:
                coords = self._parse_latlon(self.root.clipboard_get())
        except Exception:
            try:
                coords = self._parse_latlon(self.home_var.get())
            except Exception:
                self.log("[1] Нет корректных координат ни в буфере, ни в поле.", 'error')
                return
        self._apply_home(*coords, "[1]")

    # -- поиск в поле координат (Photon) --------------------------------
    def _on_entry_key(self, e):
        if e.keysym in ('Up', 'Down', 'Return', 'KP_Enter', 'Escape', 'Left', 'Right', 'Home', 'End',
                        'Shift_L', 'Shift_R', 'Control_L', 'Control_R', 'Alt_L', 'Alt_R'):
            return
        text = self.home_var.get().strip()
        if text == self._search_last_text:
            return
        self._search_last_text = text
        self._search_ll = None                     # поле правят — найденное место уже не «сразу»
        if self._search_job:
            self.root.after_cancel(self._search_job)
            self._search_job = None
        if len(text) >= 3 and re.search(r'[A-Za-zА-Яа-яЁё]', text):
            self._search_job = self.root.after(450, lambda: self._search_start(text))
        else:
            self._search_close()

    def _search_start(self, text):
        self._search_job = None
        self._search_seq += 1
        seq = self._search_seq
        bias = None
        m = self.map
        if self.map_shown and m._view is not None and m.winfo_width() > 20:
            bias = m._ll_at(m.winfo_width() / 2, m.winfo_height() / 2)
        elif m.home is not None:
            bias = m.home

        def job():
            try:
                res, err = photon_search(text, *(bias or (None, None))), None
            except Exception as ex:
                res, err = [], str(ex)
            self.msg_queue.put({'type': 'search', 'seq': seq, 'res': res, 'err': err})
        threading.Thread(target=job, daemon=True).start()

    def _search_result(self, m):
        if m['seq'] != self._search_seq:
            return                                 # устаревший ответ
        if m['err']:
            self.log(f"🔎 Поиск: ошибка ({m['err'][:80]})", 'error')
            return
        self._search_res = m['res']
        if not self._search_res:
            self._search_close()
            self.log("🔎 Поиск: ничего не найдено.", 'hint')
            return
        self._search_show()

    def _search_show(self):
        if self._search_pop is None or not self._search_pop.winfo_exists():
            pop = tk.Toplevel(self.root)
            pop.withdraw()
            pop.overrideredirect(True)
            pop.attributes('-topmost', True)       # и над окном «поверх всех»
            pop.configure(bg=BORDER)
            lb = tk.Listbox(pop, bg=FIELD, fg=FG, selectbackground=SEL, selectforeground='#ffffff',
                            activestyle='none', bd=0, highlightthickness=0, font=FONT_UI,
                            exportselection=False)
            lb.pack(fill='both', expand=True, padx=1, pady=1)
            lb.bind('<ButtonRelease-1>', lambda e: self._search_choose(lb.nearest(e.y)))
            self._search_pop, self._search_lb = pop, lb
        lb = self._search_lb
        lb.delete(0, 'end')
        for label, _ll, _n in self._search_res:
            lb.insert('end', label)
        lb.configure(height=len(self._search_res))
        lb.selection_clear(0, 'end')
        lb.selection_set(0)
        f = tkfont.Font(font=FONT_UI)
        e = self.home_entry
        w = max(e.winfo_width(), min(640, max(f.measure(r[0]) for r in self._search_res) + 16))
        self._search_pop.update_idletasks()
        h = lb.winfo_reqheight() + 2
        self._search_pop.geometry(f"{w}x{h}+{e.winfo_rootx()}+{e.winfo_rooty() + e.winfo_height() + 1}")
        self._search_pop.deiconify()
        self._search_pop.lift()

    def _search_open(self):
        return self._search_pop is not None and self._search_pop.winfo_exists() \
            and self._search_pop.winfo_viewable()

    def _search_move(self, d):
        if not self._search_open():
            return None
        lb = self._search_lb
        cur = lb.curselection()
        i = max(0, min(lb.size() - 1, (cur[0] if cur else -1) + d))
        lb.selection_clear(0, 'end')
        lb.selection_set(i)
        lb.see(i)
        return 'break'

    def _search_close(self):
        if self._search_pop is not None and self._search_pop.winfo_exists():
            self._search_pop.withdraw()

    def _search_close_if_unfocused(self):
        try:
            w = self.root.focus_get()
        except Exception:
            w = None
        if w is None or (w is not self.home_entry and str(w) != str(self._search_lb)):
            self._search_close()

    def _search_choose(self, i):
        if not (0 <= i < len(self._search_res)):
            return
        label, ll, name = self._search_res[i]
        self._search_close()
        self.home_var.set(f"{ll[0]}, {ll[1]}")
        self._search_last_text = self.home_var.get().strip()
        self._search_ll = ll                       # сразу Enter или 🏠 — это место домом
        self.home_entry.focus_set()
        self.home_entry.icursor('end')
        self.log(f"🔎 {label}  ({ll[0]}, {ll[1]})", 'info')
        if not self.map_shown:
            self._toggle_map()
        self.root.update_idletasks()
        self.root.after(30, lambda: self.map.show_search(ll, name))

    def _on_entry_enter(self, event=None):
        if self._search_open():                    # открыт список — выбрать отмеченное
            cur = self._search_lb.curselection()
            self._search_choose(cur[0] if cur else 0)
            return 'break'
        text = self.home_var.get().strip()
        if re.search(r'[A-Za-zА-Яа-яЁё]', text):  # текст — искать сразу
            if self._search_job:
                self.root.after_cancel(self._search_job)
                self._search_job = None
            self._search_start(text)
            return 'break'
        try:
            lat, lon = self._parse_latlon(self.home_var.get())
        except Exception:
            self.log("[Enter] В поле нет корректных координат (lat, lon).", 'error')
            return 'break'
        self._apply_home(lat, lon, "[Enter]")
        self.root.focus_set()                    # чтобы снова работали хоткеи 1/2/Enter
        return 'break'

    def _on_route_cmd(self, cmd, arg=None):
        m = self.map
        alive = self._worker_alive()
        loop = bool(m.loop_var.get())
        if cmd in ('changed', 'clear'):
            if alive and m.route_active:
                if cmd == 'clear':
                    self.worker.cancel_route()
                else:
                    self.worker.update_route(m.wps, loop)
        elif cmd == 'collect':
            self._set_collect(bool(m.collect_var.get()))
            return
        elif cmd in ('start', 'instant') and m.wps:
            self._set_collect(False)                # запуск маршрута выключает сбор
            if not alive:                          # движение не идёт — стартуем с первой точки
                self.map.keep_view_next = True
                self._apply_home(*m.wps[0], "[маршрут]")
                if not self._worker_alive():
                    return
                self.worker.request_route(m.wps, loop, False)
            else:
                self.worker.request_route(m.wps, loop, cmd == 'instant')
        elif cmd == 'cancel' and alive:
            self.worker.cancel_route()
        elif cmd == 'save' and m.wps:
            ROUTES_DIR.mkdir(parents=True, exist_ok=True)
            path = filedialog.asksaveasfilename(parent=self.root, title="Сохранить маршрут",
                                                initialdir=str(ROUTES_DIR), defaultextension=".gpx",
                                                filetypes=[("GPX", "*.gpx")])
            if path:
                try:
                    save_route_gpx(path, Path(path).stem, m.wps, loop)
                    self.log(f"💾 Маршрут «{Path(path).stem}» сохранён ({len(m.wps)} точек).", 'success')
                except Exception as e:
                    self.log(f"Не удалось сохранить маршрут: {e}", 'error')
        elif cmd == 'load':
            ROUTES_DIR.mkdir(parents=True, exist_ok=True)
            path = filedialog.askopenfilename(parent=self.root, title="Загрузить маршрут",
                                              initialdir=str(ROUTES_DIR),
                                              filetypes=[("Маршруты", "*.gpx *.geojson *.json"),
                                                         ("GPX", "*.gpx"), ("GeoJSON", "*.geojson *.json"),
                                                         ("Все файлы", "*.*")])
            if not path:
                return
            try:
                pts, rloop, n_raw, thinned = load_route_file(path)
            except Exception as e:
                self.log(f"Не удалось прочитать маршрут: {e}", 'error')
                return
            m.set_waypoints(pts, rloop, fit=True)
            extra = f" (трек {n_raw} точек прорежен)" if thinned else ""
            self.log(f"📂 Маршрут «{Path(path).stem}»: {len(pts)} точек{extra}"
                     f"{', по кругу' if rloop else ''}.", 'info')
            if alive and m.route_active:
                self.worker.update_route(m.wps, rloop)

    # -- сбор точек из буфера ------------------------------------------
    def _set_collect(self, on):
        was = getattr(self, '_collecting', False)
        self._collecting = on
        self.map.collect_var.set(on)
        self.map.request()
        if on and not was:
            self._clip_last = None
            try:
                text = self.root.clipboard_get()
            except Exception:
                text = None
            ll = parse_clip_coord(text) if text else None
            try:
                home = self._parse_latlon(self.home_var.get())   # поле дома
            except Exception:
                home = None
            if ll and home and haversine(*home, *ll) < 0.5:
                self._clip_last = text                # это дом (автозаполнение при запуске) — не берём
            self.log("📋 Сбор точек из буфера: копируй координаты одну за другой.", 'info')
            self._poll_clipboard()                    # уже скопированные координаты — сразу точкой
        elif was and not on:
            self.log(f"📋 Сбор точек выключен ({len(self.map.wps)} точек).", 'muted')

    def _poll_clipboard(self):
        if not getattr(self, '_collecting', False):
            return
        try:
            text = self.root.clipboard_get()
        except Exception:
            text = None
        if text and text != self._clip_last:
            self._clip_last = text
            ll = parse_clip_coord(text)
            m = self.map
            if ll and not (m.wps and haversine(*m.wps[-1], *ll) < 0.5):
                if m.home is None:
                    m.home = ll
                m.wps.append(ll)
                m.request()
                self.log(f"📋 Точка {len(m.wps)}: {ll[0]}, {ll[1]}", 'success')
                m.ensure_visible(ll)
                play_sound(SOUND_POINT)
                self._on_route_cmd('changed')
        self.root.after(400, self._poll_clipboard)

    def _on_map_home_pick(self, lat, lon, mode):
        self.map.keep_view_next = self.map.keep_trails_next = True
        if mode == 'go' or not self._worker_alive():
            self._apply_home(lat, lon, "[карта]")
            return
        self.home_var.set(f"{lat}, {lon}")
        self.map.set_home(lat, lon)
        self.worker.request_teleport_to(lat, lon)

    def _apply_home(self, lat, lon, src):
        self._search_ll = None
        self.home_var.set(f"{lat}, {lon}")
        self._search_last_text = self.home_var.get().strip()
        if self._worker_alive():
            self.worker.request_relocation(lat, lon)
            self.map.set_home(lat, lon)
            self.log(f"{src} Смена домашней точки: {lat}, {lon}", 'info')
        else:
            self.log(f"{src} Старт", 'info')
            self._begin_worker(lat, lon)

    def _on_key_2(self, event=None):
        if not self._focus_is_input():
            self._pause()

    def _on_key_enter(self, event=None):
        if not self._focus_is_input():
            self._resume()

    def _on_speed_wheel(self, e):
        if self._worker_alive():
            key = self.speed_key
        else:
            key = 'speed_osrm' if self.shared_cfg.get()['osrm_enabled'] else 'speed_kmph'
        cur = float(self.shared_cfg.get()[key])
        new = max(1.0, min(300.0, cur + wheel_dir(e) * (10 if e.state & 1 else 1)))
        self.shared_cfg.update(**{key: new})
        if self.config_window is not None:
            self.config_window.sync_from_cfg([key])
        self.speed_var.set(f"{new:.0f} ✎")
        return 'break'

    def _open_config_window(self):
        if self.config_window is not None and self.config_window.winfo_exists():
            self.config_window.close()
        else:
            self.config_window = ConfigWindow(self)

    def on_config_applied(self, changed):
        if 'osrm_enabled' in changed or 'route_profile' in changed:
            self._update_osrm_btn()
        if any(k.startswith('log_font') for k in changed):
            self._apply_log_font()
        if 'radius_m' in changed:
            self.map.request()
        if any(k in changed for k in ('osm_dim', 'carto_key', 'carto_retina', 'carto_bright')):
            self.map.refresh_tiles()

    def _on_close(self):
        if self.config_window is not None:
            self.config_window.close()
        try:
            self.wstate.update(x=self.root.winfo_x(), y=self.root.winfo_y(),
                               width=self.root.winfo_width(), height=self.root.winfo_height(),
                               show_map=1 if self.map_shown else 0, map_style=self.map.style,
                               topmost=1 if self.pinned else 0)
            for k in ('route_draft', 'route_loop'):     # из прежних версий
                self.wstate.pop(k, None)
            if self.map_shown:
                self.wstate['map_h'] = self.map.winfo_height()
            _write_json(WINDOW_STATE_PATH, self.wstate)
        except Exception:
            pass
        if self._worker_alive():
            self.worker.request_stop()
        self.root.destroy()

    # -- лог и очередь ---------------------------------------------------
    def log(self, text, tag='normal'):
        self.log_text.configure(state='normal')
        self.log_text.insert('end', time.strftime('%H:%M:%S  '), 'muted')
        self.log_text.insert('end', text + '\n', tag)
        lines = int(self.log_text.index('end-1c').split('.')[0])
        if lines > 3000:
            self.log_text.delete('1.0', f'{lines - 3000}.0')
        self.log_text.see('end')
        self.log_text.configure(state='disabled')

    def _clear_log(self):
        self.log_text.configure(state='normal')
        self.log_text.delete('1.0', 'end')
        self.log_text.configure(state='disabled')

    def _handle_status(self, m):
        if 'elapsed' in m:
            self.timer_var.set(m['elapsed'])
        if 'segment_remaining' in m:
            self.segment_var.set(fmt_time(m['segment_remaining']))
        if 'speed_key' in m:
            self.speed_key = m['speed_key']
        if 'speed' in m:
            if 'set_speed' in m:
                self.speed_var.set(f"{m['speed']:.0f}/{m['set_speed']:.0f}")
            else:
                self.speed_var.set(f"{m['speed']:.0f}")
        if 'hz' in m:
            self.hz_var.set(f"{m['hz']:.1f} Гц" if m['hz'] > 0 else "—")
        if 'pos' in m:
            self.map.set_pos(*m['pos'])
        if 'progress' in m:
            self._update_stage_progress(m['progress'])
        if 'running' in m:
            self.running = m['running']
            if not self.running:
                self.paused = False
                self.hz_var.set("—")
                self.stage_info = None
                self.st_title.configure(text="Остановлено", fg=ERR_C)
                self.st_sub.configure(text="")
                self.st_prog.configure(text="")
                self._draw_stage_bar()
        if 'paused' in m:
            self.paused = m['paused']
        if 'phase' in m:
            self.phase = m['phase']
        if any(k in m for k in ('running', 'paused', 'phase')):
            self._set_play_pause_icon()

    def _poll_queue(self):
        try:
            for _ in range(500):
                m = self.msg_queue.get_nowait()
                t = m.get('type')
                if t == 'log':
                    self.log(m['text'], m.get('tag', 'normal'))
                elif t == 'status':
                    self._handle_status(m)
                elif t == 'home':
                    if m.get('keep'):
                        self.map.keep_view_next = self.map.keep_trails_next = True
                    self.map.set_home(m['lat'], m['lon'])
                    self.home_var.set(f"{m['lat']}, {m['lon']}")
                elif t == 'arrived':
                    play_sound(SOUND_FINISH)
                elif t == 'route':
                    self.map.route_active, self.map.route_idx = m['active'], m['idx']
                    if m.get('done'):                  # маршрут пройден — точки сбрасываются
                        play_sound(SOUND_FINISH)
                        self.map.wps.clear()
                    self.map.request()
                elif t == 'stage':
                    self._set_stage(m)
                elif t == 'search':
                    self._search_result(m)
                elif t == 'leg':
                    self.map.set_leg(m['pts'], m['target'])
        except queue.Empty:
            pass
        self.root.after(100, self._poll_queue)


def main():
    enable_dpi_awareness()
    set_app_id()
    root = tk.Tk()
    sync_tk_scaling(root)
    WandererApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
