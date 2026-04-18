"""
╔══════════════════════════════════════════════════════════════╗
║           INTERROGATION                                      ║
║           Psychological Horror · 5 Cases                    ║
╚══════════════════════════════════════════════════════════════╝

Controls (rebindable in Settings):
  E / SPACE   — Ask a question
  Q           — Ask the officer
  F (hold)    — Flashlight
  TAB         — Notebook
  P / ESC     — Pause

Launch:
  pip install pygame
  python Interrogation.py
  (music.mp3 must be in the same folder)
"""

import pygame
import sys
import os
import json
import random
import math
import time
import webbrowser

TG_URL = "https://t.me/indigo_compani"

RESOLUTIONS = [(1280, 800), (1920, 1080), (1024, 768), (800, 600)]

# ══════════════════════════════════════════════════════════════
#  ИНИЦИАЛИЗАЦИЯ
# ══════════════════════════════════════════════════════════════

pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
    AUDIO_OK = True
except Exception:
    AUDIO_OK = False

W, H = 1280, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("INTERROGATION")
clock = pygame.time.Clock()

_BASE_DIR  = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
SAVE_FILE  = os.path.join(_BASE_DIR, "save.json")
MUSIC_FILE = os.path.join(_BASE_DIR, "music.mp3")

# ══════════════════════════════════════════════════════════════
#  ЦВЕТОВАЯ СХЕМА — Noir Brutalist
# ══════════════════════════════════════════════════════════════

C = {
    "bg":        (6,   5,   8),
    "bg2":       (11,  9,  14),
    "panel":     (16,  13, 20),
    "panel2":    (22,  18, 28),
    "border":    (40,  33, 52),
    "border2":   (60,  48, 78),
    "text":      (210, 205, 215),
    "text_dim":  (110, 105, 120),
    "text_dark": (55,  50,  65),
    "accent":    (220, 60,  60),
    "accent2":   (160, 30,  30),
    "accent3":   (255, 100, 80),
    "gold":      (210, 170, 60),
    "gold2":     (160, 120, 30),
    "green":     (50,  180, 80),
    "green2":    (30,  110, 50),
    "cyan":      (60,  190, 200),
    "cyan2":     (30,  120, 130),
    "purple":    (130, 70,  200),
    "purple2":   (80,  40,  130),
    "warn":      (220, 140, 30),
    "warn2":     (160, 90,  15),
    "blood":     (100, 8,   8),
    "scanline":  (0,   0,   0),
}

# ══════════════════════════════════════════════════════════════
#  ШРИФТЫ — подбираем лучший моноширинный
# ══════════════════════════════════════════════════════════════

def _load_fonts():
    mono_names = ["couriernew", "courier new", "lucidaconsole",
                  "consolas", "dejavusansmono", "courier", "monospace"]
    chosen = None
    for name in mono_names:
        try:
            f = pygame.font.SysFont(name, 18)
            if f.size("W")[0] > 0:
                chosen = name
                break
        except Exception:
            pass
    if chosen:
        return {
            "xl":    pygame.font.SysFont(chosen, 72, bold=True),
            "lg":    pygame.font.SysFont(chosen, 42, bold=True),
            "md":    pygame.font.SysFont(chosen, 26, bold=True),
            "sm":    pygame.font.SysFont(chosen, 18),
            "xs":    pygame.font.SysFont(chosen, 14),
            "xxs":   pygame.font.SysFont(chosen, 11),
        }
    return {
        "xl":  pygame.font.Font(None, 82),
        "lg":  pygame.font.Font(None, 48),
        "md":  pygame.font.Font(None, 30),
        "sm":  pygame.font.Font(None, 22),
        "xs":  pygame.font.Font(None, 17),
        "xxs": pygame.font.Font(None, 14),
    }

F = _load_fonts()

# ══════════════════════════════════════════════════════════════
#  ЛОКАЛИЗАЦИЯ
# ══════════════════════════════════════════════════════════════

TR = {
    # Меню
    "menu_play":       {"ru": "ИГРАТЬ",             "en": "PLAY"},
    "menu_load":       {"ru": "ЗАГРУЗИТЬ ИГРУ",     "en": "LOAD GAME"},
    "menu_settings":   {"ru": "НАСТРОЙКИ",          "en": "SETTINGS"},
    "menu_telegram":   {"ru": "TELEGRAM КАНАЛ",     "en": "TELEGRAM CHANNEL"},
    "menu_exit":       {"ru": "ВЫХОД",              "en": "EXIT"},
    "menu_subtitle":   {"ru": "5 ДЕЛ · ПСИХОЛОГИЧЕСКИЙ ХОРРОР",
                        "en": "5 CASES · PSYCHOLOGICAL HORROR"},
    "menu_cases":      {"ru": "Пройдено дел",       "en": "Cases cleared"},
    # Настройки
    "set_title":       {"ru": "НАСТРОЙКИ",          "en": "SETTINGS"},
    "set_music":       {"ru": "ГРОМКОСТЬ МУЗЫКИ",   "en": "MUSIC VOLUME"},
    "set_sfx":         {"ru": "ГРОМКОСТЬ ЗВУКА",    "en": "SFX VOLUME"},
    "set_lang":        {"ru": "ЯЗЫК",               "en": "LANGUAGE"},
    "set_controls":    {"ru": "УПРАВЛЕНИЕ",         "en": "CONTROLS"},
    "set_back":        {"ru": "← НАЗАД",            "en": "← BACK"},
    "set_resolution":  {"ru": "РАЗРЕШЕНИЕ",         "en": "RESOLUTION"},
    "set_fullscreen":  {"ru": "ПОЛНЫЙ ЭКРАН",       "en": "FULLSCREEN"},
    "set_fullscreen_on":  {"ru": "ВКЛ",             "en": "ON"},
    "set_fullscreen_off": {"ru": "ВЫКЛ",            "en": "OFF"},
    "set_talk":        {"ru": "Задать вопрос",      "en": "Ask question"},
    "set_officer":     {"ru": "Полицейский",        "en": "Officer"},
    "set_flashlight":  {"ru": "Фонарь (держать)",   "en": "Flashlight (hold)"},
    "set_notebook":    {"ru": "Тетрадь",            "en": "Notebook"},
    "set_pause":       {"ru": "Пауза",              "en": "Pause"},
    "set_press_key":   {"ru": "Нажмите клавишу...", "en": "Press a key..."},
    # Загрузка
    "load_title":      {"ru": "ЗАГРУЗИТЬ ИГРУ",     "en": "LOAD GAME"},
    "load_slot":       {"ru": "СЛОТ",               "en": "SLOT"},
    "load_empty":      {"ru": "— пусто —",          "en": "— empty —"},
    "load_back":       {"ru": "← НАЗАД",            "en": "← BACK"},
    "load_del":        {"ru": "DEL — удалить",      "en": "DEL — delete"},
    # Игровой HUD
    "hud_dist":        {"ru": "ДИСТАНЦИЯ",          "en": "DISTANCE"},
    "hud_battery":     {"ru": "БАТАРЕЯ",            "en": "BATTERY"},
    "hud_clues":       {"ru": "УЛИКИ",              "en": "CLUES"},
    "hud_questions":   {"ru": "ВОПРОСЫ",            "en": "QUESTIONS"},
    "hud_suspect":     {"ru": "ПОДОЗРЕВАЕМЫЙ:",     "en": "SUSPECT:"},
    "hud_officer":     {"ru": "ОФИЦЕР (за стеной):", "en": "OFFICER (behind wall):"},
    "hud_continue":    {"ru": "ENTER — продолжить", "en": "ENTER — continue"},
    "hud_notebook":    {"ru": "ПРОТОКОЛ ДОПРОСА",   "en": "INTERROGATION LOG"},
    "hud_no_entries":  {"ru": "— нет записей —",    "en": "— no entries —"},
    "hud_contra":      {"ru": "⚠ ПРОТИВОРЕЧИЕ",    "en": "⚠ CONTRADICTION"},
    "hud_contra_found":{"ru": "⚠ ПРОТИВОРЕЧИЕ ЗАФИКСИРОВАНО!", "en": "⚠ CONTRADICTION FOUND!"},
    "hud_danger":      {"ru": "! ОПАСНОСТЬ !",      "en": "! DANGER !"},
    "hud_bat_empty":   {"ru": "БАТАРЕЯ РАЗРЯЖЕНА!", "en": "BATTERY DEAD!"},
    "hud_moved":       {"ru": "ОН ПЕРЕМЕСТИЛСЯ...", "en": "HE MOVED..."},
    "hud_hold_light":  {"ru": "⚠ ДЕРЖИТЕ ФОНАРЬ!", "en": "⚠ HOLD THE FLASHLIGHT!"},
    "hud_aim_hint":    {"ru": "← → выбрать цель · F держать", "en": "← → aim · hold F"},
    "hud_interf":      {"ru": "ПОМЕХИ НА ЛИНИИ...", "en": "LINE INTERFERENCE..."},
    "hud_inv_ctrl":    {"ru": "! УПРАВЛЕНИЕ ИНВЕРТИРОВАНО !","en": "! CONTROLS INVERTED !"},
    # Пауза
    "pause_title":     {"ru": "ПАУЗА",              "en": "PAUSED"},
    "pause_resume":    {"ru": "ПРОДОЛЖИТЬ",         "en": "RESUME"},
    "pause_restart":   {"ru": "НАЧАТЬ ЗАНОВО",      "en": "RESTART CASE"},
    "pause_save":      {"ru": "СОХРАНИТЬСЯ",        "en": "SAVE GAME"},
    "pause_menu":      {"ru": "ВЫЙТИ В МЕНЮ",       "en": "MAIN MENU"},
    "pause_saved":     {"ru": "✓ СОХРАНЕНО",        "en": "✓ SAVED"},
    # Концовки
    "end_death":       {"ru": "СМЕРТЬ",             "en": "DEATH"},
    "end_death_sub":   {"ru": "ОН ДОБРАЛСЯ ДО ВАС", "en": "HE REACHED YOU"},
    "end_win":         {"ru": "ДОПРОС ЗАВЕРШЁН",    "en": "CASE CLOSED"},
    "end_fail":        {"ru": "ДОПРОС ПРОВАЛЕН",    "en": "CASE FAILED"},
    "end_clues_found": {"ru": "УСТАНОВЛЕННЫЕ ПРОТИВОРЕЧИЯ:", "en": "FOUND CONTRADICTIONS:"},
    "end_restart":     {"ru": "R — повторить",      "en": "R — retry"},
    "end_next":        {"ru": "ENTER — следующее дело", "en": "ENTER — next case"},
    "end_menu":        {"ru": "ESC — меню",         "en": "ESC — menu"},
    # Между делами
    "between_next":    {"ru": "СЛЕДУЮЩЕЕ ДЕЛО",     "en": "NEXT CASE"},
    "between_new":     {"ru": "НОВЫЕ МЕХАНИКИ:",    "en": "NEW MECHANICS:"},
    "between_speed":   {"ru": "Уровень угрозы",     "en": "Threat level"},
    "between_start":   {"ru": "ENTER — НАЧАТЬ",     "en": "ENTER — START"},
    "between_menu":    {"ru": "ESC — меню",         "en": "ESC — menu"},
    # Финал
    "credits_title":   {"ru": "ВСЕ 5 ДЕЛ РАСКРЫТЫ","en": "ALL 5 CASES SOLVED"},
    "credits_esc":     {"ru": "ESC — главное меню", "en": "ESC — main menu"},
}

def t(key, lang="ru"):
    return TR.get(key, {}).get(lang, key)

# ══════════════════════════════════════════════════════════════
#  ДЕЛА (5 ШТУК)
# ══════════════════════════════════════════════════════════════

def make_cases():
    return [
        # ── ДЕЛО 1 ────────────────────────────────────────────
        {
            "id": 1,
            "title":    {"ru": "ДЕЛО 1: СКЛАД",        "en": "CASE 1: WAREHOUSE"},
            "subtitle": {"ru": "Убийство. Одна жертва. Склад на Речной.",
                         "en": "Murder. One victim. Warehouse on Rechnaya St."},
            "approach": 2.0, "retreat": 14.0,
            "features": [],
            "dialogue": [
                {"q": {"ru": "Где вы были в 22:00 четверга?",
                       "en": "Where were you Thursday at 10 PM?"},
                 "a": {"ru": "Дома. Весь вечер. Никуда не выходил.",
                       "en": "Home. All evening. Never went out."},
                 "type": "con", "cid": 1},
                {"q": {"ru": "Вы знали жертву — Антона Малова?",
                       "en": "Did you know the victim — Anton Malov?"},
                 "a": {"ru": "Нет. Никогда не слышал этого имени.",
                       "en": "No. Never heard that name."},
                 "type": "con", "cid": 2},
                {"q": {"ru": "Где вы работаете?",
                       "en": "Where do you work?"},
                 "a": {"ru": "На заводе. Смена до 18:00. Потом домой.",
                       "en": "At the factory. Shift until 6 PM. Then home."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Есть алиби на ту ночь?",
                       "en": "Do you have an alibi for that night?"},
                 "a": {"ru": "Был дома. Один. Звонил маме около десяти.",
                       "en": "I was home. Alone. Called my mom around ten."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Бывали на складе на Речной?",
                       "en": "Have you been to the warehouse on Rechnaya?"},
                 "a": {"ru": "Никогда. Не знаю никакого склада.",
                       "en": "Never. I don't know any warehouse there."},
                 "type": "con", "cid": 3},
                {"q": {"ru": "Расскажите про звонок маме.",
                       "en": "Tell me about the call to your mom."},
                 "a": {"ru": "Позвонил в 22:10. Говорили минут пять.",
                       "en": "Called at 10:10 PM. Talked for about five minutes."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Что делали после звонка?",
                       "en": "What did you do after the call?"},
                 "a": {"ru": "Лёг спать. Устал после смены.",
                       "en": "Went to bed. Tired after the shift."},
                 "type": "neu", "cid": None},
            ],
            "officer": [
                {"ru": "Камеры видели его у склада в 22:15.",
                 "en": "Cameras caught him near the warehouse at 10:15 PM."},
                {"ru": "Номер жертвы — в его контактах.",
                 "en": "The victim's number is in his contacts."},
                {"ru": "На куртке — следы крови жертвы.",
                 "en": "The victim's blood found on his jacket."},
                {"ru": "Запись: он входил в склад, лицо видно.",
                 "en": "Footage: he entered the warehouse, face clearly visible."},
                {"ru": "Мать: он не звонил ей в тот вечер.",
                 "en": "His mother: he never called her that evening."},
                {"ru": "Оператор: звонок был в 23:40, не в 22:10.",
                 "en": "Carrier records: call was at 11:40 PM, not 10:10."},
            ],
            "contradictions": {
                1: {"ru": "Дома в 22:00 — камеры видели у склада в 22:15.",
                    "en": "Home at 10 PM — cameras saw him at warehouse 10:15 PM."},
                2: {"ru": "Не знает жертву — номер жертвы у него в телефоне.",
                    "en": "Doesn't know victim — victim's number in his phone."},
                3: {"ru": "Никогда на складе — запись входа подтверждена.",
                    "en": "Never at warehouse — entry footage confirmed."},
            },
            "need_con": 2, "need_q": 4,
        },
        # ── ДЕЛО 2 ────────────────────────────────────────────
        {
            "id": 2,
            "title":    {"ru": "ДЕЛО 2: ПОДЖОГ",       "en": "CASE 2: ARSON"},
            "subtitle": {"ru": "Намеренный поджог офиса. Жертва погибла.",
                         "en": "Deliberate office fire. Victim perished."},
            "approach": 3.2, "retreat": 12.0,
            "features": ["battery"],
            "dialogue": [
                {"q": {"ru": "Где были в ночь на пятницу?",
                       "en": "Where were you Friday night?"},
                 "a": {"ru": "В баре 'Якорь'. Весь вечер с друзьями.",
                       "en": "At 'Anchor' bar. All evening with friends."},
                 "type": "con", "cid": 1},
                {"q": {"ru": "Знакомы с Ириной Сёминой?",
                       "en": "Did you know Irina Syomina?"},
                 "a": {"ru": "Только по работе. Ничего личного.",
                       "en": "Only through work. Nothing personal."},
                 "type": "con", "cid": 2},
                {"q": {"ru": "Когда последний раз были в офисе?",
                       "en": "When were you last in the office?"},
                 "a": {"ru": "В пятницу до 17:00. Ушёл раньше всех.",
                       "en": "Friday before 5 PM. Left before everyone."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Конфликты с жертвой были?",
                       "en": "Did you have conflicts with the victim?"},
                 "a": {"ru": "Нет. Нормально общались. Просто коллеги.",
                       "en": "No. We got along fine. Just colleagues."},
                 "type": "con", "cid": 3},
                {"q": {"ru": "Есть доступ к системе безопасности?",
                       "en": "Do you have access to the security system?"},
                 "a": {"ru": "Нет. Только у охраны и директора.",
                       "en": "No. Only security and the director do."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Расскажите про вечер в баре.",
                       "en": "Tell me about the bar evening."},
                 "a": {"ru": "Пришёл около восьми, ушёл к полуночи.",
                       "en": "Arrived around eight, left around midnight."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Что знаете о страховке?",
                       "en": "What do you know about the insurance?"},
                 "a": {"ru": "Ничего. Я просто менеджер.",
                       "en": "Nothing. I'm just a manager."},
                 "type": "neu", "cid": None},
            ],
            "officer": [
                {"ru": "Бар 'Якорь' закрылся на ремонт ещё в среду.",
                 "en": "'Anchor' bar closed for renovation since Wednesday."},
                {"ru": "SMS от Сёминой: 'Я всё знаю, иду в полицию'.",
                 "en": "SMS from Syomina: 'I know everything, going to police'."},
                {"ru": "Код серверной найден в его телефоне.",
                 "en": "Server room code found in his phone."},
                {"ru": "Запись: его машина у офиса в 23:40.",
                 "en": "Footage: his car at the office at 11:40 PM."},
                {"ru": "Коллеги: публичная ссора с Сёминой неделю назад.",
                 "en": "Colleagues: public fight with Syomina a week ago."},
                {"ru": "Он единственный бенефициар страховки — 2 млн.",
                 "en": "He's the sole insurance beneficiary — 2M."},
            ],
            "contradictions": {
                1: {"ru": "Был в баре — бар закрылся двумя днями ранее.",
                    "en": "Was at bar — bar closed two days earlier."},
                2: {"ru": "Только коллеги — Сёмина писала 'иду в полицию'.",
                    "en": "Just colleagues — Syomina texted 'going to police'."},
                3: {"ru": "Нет конфликтов — коллеги подтвердили ссору.",
                    "en": "No conflicts — colleagues confirmed the fight."},
            },
            "need_con": 2, "need_q": 5,
        },
        # ── ДЕЛО 3 ────────────────────────────────────────────
        {
            "id": 3,
            "title":    {"ru": "ДЕЛО 3: ПОХИЩЕНИЕ",    "en": "CASE 3: ABDUCTION"},
            "subtitle": {"ru": "Ребёнок исчез. Последний, кто видел — он.",
                         "en": "A child vanished. He was the last to see them."},
            "approach": 4.0, "retreat": 11.0,
            "features": ["battery", "lunge"],
            "dialogue": [
                {"q": {"ru": "Когда последний раз видели Диму Орлова?",
                       "en": "When did you last see Dima Orlov?"},
                 "a": {"ru": "В школе утром. Отвёл и сразу уехал.",
                       "en": "At school in the morning. Dropped him off and left."},
                 "type": "con", "cid": 1},
                {"q": {"ru": "Куда поехали после школы?",
                       "en": "Where did you go after school?"},
                 "a": {"ru": "На работу. Прямо. Без остановок.",
                       "en": "To work. Directly. No stops."},
                 "type": "con", "cid": 2},
                {"q": {"ru": "Как давно знаете семью Орловых?",
                       "en": "How long have you known the Orlov family?"},
                 "a": {"ru": "Лет пять. Сосед. Иногда помогаю с ребёнком.",
                       "en": "About five years. Neighbor. Sometimes help with the child."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Есть ли у вас дача?",
                       "en": "Do you have a dacha?"},
                 "a": {"ru": "Есть. На озере. Но давно там не был.",
                       "en": "Yes. By the lake. But I haven't been there in a long time."},
                 "type": "con", "cid": 3},
                {"q": {"ru": "Пробовали связаться с родителями?",
                       "en": "Did you try to contact his parents?"},
                 "a": {"ru": "Конечно. Как узнал — сразу позвонил.",
                       "en": "Of course. As soon as I found out, I called."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Почему камера школы вас не фиксирует?",
                       "en": "Why does the school camera not show you?"},
                 "a": {"ru": "Камера сломана давно. Все знают.",
                       "en": "The camera's been broken for a long time. Everyone knows."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "В машине нашли детские вещи.",
                       "en": "Child's belongings were found in your car."},
                 "a": {"ru": "Дима иногда ездил со мной. Это старые вещи.",
                       "en": "Dima sometimes rode with me. Those are old items."},
                 "type": "neu", "cid": None},
            ],
            "officer": [
                {"ru": "Учитель: они уходили вместе, не сразу.",
                 "en": "Teacher: they left together, not separately."},
                {"ru": "GPS: остановка 40 минут у его дачи в 8:30.",
                 "en": "GPS: 40-min stop at his dacha at 8:30 AM."},
                {"ru": "На даче — свежие следы и детская кружка.",
                 "en": "At dacha — fresh tracks and a child's cup."},
                {"ru": "Родители: он не звонил. Мы сами его нашли.",
                 "en": "Parents: he never called. We found out ourselves."},
                {"ru": "Соседи слышали детский плач вчера утром.",
                 "en": "Neighbors heard a child crying yesterday morning."},
                {"ru": "Камера в школе исправна — запись удалена.",
                 "en": "School camera works fine — footage was deleted."},
            ],
            "contradictions": {
                1: {"ru": "Уехал сразу — учитель видел их вместе после звонка.",
                    "en": "Left immediately — teacher saw them together after the bell."},
                2: {"ru": "Без остановок — GPS фиксирует 40 мин у дачи.",
                    "en": "No stops — GPS records 40 min stop at his dacha."},
                3: {"ru": "Давно не был — свежие следы и детская кружка.",
                    "en": "Hasn't been there — fresh tracks and a child's cup."},
            },
            "need_con": 3, "need_q": 5,
        },
        # ── ДЕЛО 4 ────────────────────────────────────────────
        {
            "id": 4,
            "title":    {"ru": "ДЕЛО 4: ЯСТВО",        "en": "CASE 4: POISON"},
            "subtitle": {"ru": "Отравление на банкете. Двое в реанимации.",
                         "en": "Poisoning at banquet. Two in intensive care."},
            "approach": 5.2, "retreat": 10.0,
            "features": ["battery", "lunge", "interference"],
            "dialogue": [
                {"q": {"ru": "Вы готовили блюда на банкете?",
                       "en": "Did you prepare dishes at the banquet?"},
                 "a": {"ru": "Только салаты. Горячее — другой повар.",
                       "en": "Only salads. Hot dishes were made by another cook."},
                 "type": "con", "cid": 1},
                {"q": {"ru": "Знакомы с пострадавшими?",
                       "en": "Do you know the victims?"},
                 "a": {"ru": "Нет. Просто гости. Видел впервые.",
                       "en": "No. Just guests. First time seeing them."},
                 "type": "con", "cid": 2},
                {"q": {"ru": "Где хранится кухонная химия?",
                       "en": "Where is the kitchen chemicals stored?"},
                 "a": {"ru": "В подсобке. Ключ только у меня.",
                       "en": "In the storage room. Only I have the key."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Когда получали зарплату?",
                       "en": "When did you last receive your salary?"},
                 "a": {"ru": "Месяц назад. Задержали. Но понимаю...",
                       "en": "A month ago. Delayed. But I understand..."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Были на кухне во время подачи?",
                       "en": "Were you in the kitchen during service?"},
                 "a": {"ru": "Нет. Ушёл домой до начала банкета.",
                       "en": "No. I went home before the banquet started."},
                 "type": "con", "cid": 3},
                {"q": {"ru": "Что думаете о владельце ресторана?",
                       "en": "What do you think of the restaurant owner?"},
                 "a": {"ru": "Нормальный человек. Уважаю его.",
                       "en": "Normal person. I respect him."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Почему ваш фартук нашли в мусоре?",
                       "en": "Why was your apron found in the trash?"},
                 "a": {"ru": "Забыл с прошлой смены. Бывает.",
                       "en": "Left it from the last shift. It happens."},
                 "type": "neu", "cid": None},
            ],
            "officer": [
                {"ru": "Запись: он лично готовил горячее на банкете.",
                 "en": "Footage: he personally prepared the hot dishes."},
                {"ru": "Один пострадавший — его бывший работодатель.",
                 "en": "One victim is his former employer."},
                {"ru": "Уволен два месяца назад с публичным скандалом.",
                 "en": "Fired two months ago amid a public scandal."},
                {"ru": "Официант видел его на кухне в 20:30.",
                 "en": "Waiter saw him in the kitchen at 8:30 PM."},
                {"ru": "На фартуке — следы того же яда, что у жертв.",
                 "en": "Apron has traces of same poison found in victims."},
                {"ru": "Зарплата была выплачена — он солгал.",
                 "en": "Salary was paid on time — he lied."},
            ],
            "contradictions": {
                1: {"ru": "Только салаты — запись: готовил горячее.",
                    "en": "Only salads — footage: prepared hot dishes."},
                2: {"ru": "Не знает — один пострадавший уволил его.",
                    "en": "Doesn't know them — one victim fired him."},
                3: {"ru": "Ушёл до банкета — официант видел его в 20:30.",
                    "en": "Left before banquet — waiter saw him at 8:30 PM."},
            },
            "need_con": 3, "need_q": 6,
        },
        # ── ДЕЛО 5 ────────────────────────────────────────────
        {
            "id": 5,
            "title":    {"ru": "ДЕЛО 5: ЗЕРКАЛО",      "en": "CASE 5: MIRROR"},
            "subtitle": {"ru": "Серийный убийца. Финал. Он знает, кто вы.",
                         "en": "Serial killer. Final case. He knows who you are."},
            "approach": 6.5, "retreat": 9.0,
            "features": ["battery", "lunge", "interference", "double"],
            "dialogue": [
                {"q": {"ru": "Назовите своё настоящее имя.",
                       "en": "State your real name."},
                 "a": {"ru": "Вы уже знаете. Зачем спрашивать?",
                       "en": "You already know. Why ask?"},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Где были в ночь первого убийства?",
                       "en": "Where were you the night of the first murder?"},
                 "a": {"ru": "Там, где нужно было быть. Не дома.",
                       "en": "Where I needed to be. Not at home."},
                 "type": "con", "cid": 1},
                {"q": {"ru": "Знаете ли всех жертв лично?",
                       "en": "Do you personally know all the victims?"},
                 "a": {"ru": "Никого не знаю. Все незнакомы.",
                       "en": "I don't know any of them. All strangers."},
                 "type": "con", "cid": 2},
                {"q": {"ru": "Зачем вы это делали?",
                       "en": "Why did you do this?"},
                 "a": {"ru": "Я ничего не делал. Вы ошибаетесь.",
                       "en": "I didn't do anything. You're mistaken."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Почему ваш след на каждой сцене?",
                       "en": "Why is your trace at every crime scene?"},
                 "a": {"ru": "Совпадение. Меня подставляют.",
                       "en": "Coincidence. I'm being framed."},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Где орудие убийства?",
                       "en": "Where is the murder weapon?"},
                 "a": {"ru": "У меня нет никакого орудия.",
                       "en": "I have no weapon."},
                 "type": "con", "cid": 3},
                {"q": {"ru": "Что вы чувствуете прямо сейчас?",
                       "en": "What are you feeling right now?"},
                 "a": {"ru": "...Любопытство. Вы не боитесь меня?",
                       "en": "...Curiosity. Are you not afraid of me?"},
                 "type": "neu", "cid": None},
                {"q": {"ru": "Последний шанс признаться.",
                       "en": "Last chance to confess."},
                 "a": {"ru": "Последний шанс... у кого из нас?",
                       "en": "Last chance... for which one of us?"},
                 "type": "neu", "cid": None},
            ],
            "officer": [
                {"ru": "ДНК со всех сцен совпадает — это он.",
                 "en": "DNA from all scenes matches — it's him."},
                {"ru": "Все жертвы — его бывшие пациенты. Он психолог.",
                 "en": "All victims were his former patients. He's a psychologist."},
                {"ru": "Личные вещи жертв найдены у него дома.",
                 "en": "Victims' personal items found at his home."},
                {"ru": "Ложь об алиби установлена по всем 4 делам.",
                 "en": "Lies about alibi confirmed across all 4 cases."},
                {"ru": "Свидетель видел его у жертвы в ту ночь.",
                 "en": "Witness saw him at victim's place that night."},
                {"ru": "Орудие найдено — тайник под его машиной.",
                 "en": "Weapon found — hidden under his car."},
            ],
            "contradictions": {
                1: {"ru": "Не дома — свидетель видел его у первой жертвы.",
                    "en": "Not home — witness placed him at first victim's location."},
                2: {"ru": "Не знает жертв — все они его бывшие пациенты.",
                    "en": "Doesn't know victims — all were his former patients."},
                3: {"ru": "Нет орудия — найдено в тайнике под машиной.",
                    "en": "No weapon — found hidden under his car."},
            },
            "need_con": 3, "need_q": 6,
        },
    ]

CASES = make_cases()

FEAT_NAMES = {
    "battery":      {"ru": "⚡ БАТАРЕЯ: фонарь ограничен, заряжается сам",
                     "en": "⚡ BATTERY: flashlight limited, recharges on its own"},
    "lunge":        {"ru": "⚡ РЫВОК: иногда бросается вперёд без предупреждения",
                     "en": "⚡ LUNGE: sometimes charges forward without warning"},
    "interference": {"ru": "⚡ ПОМЕХИ: экран мигает, управление инвертируется",
                     "en": "⚡ INTERFERENCE: screen glitches, controls invert"},
    "double":       {"ru": "⚡ ДВОЙНИК: два силуэта — найдите настоящего (← →)",
                     "en": "⚡ DOPPELGANGER: two silhouettes — find the real one (← →)"},
}

# ══════════════════════════════════════════════════════════════
#  НАСТРОЙКИ (дефолт)
# ══════════════════════════════════════════════════════════════

DEFAULT_SETTINGS = {
    "music_vol": 70,
    "sfx_vol":   80,
    "lang":      "en",
    "fullscreen": False,
    "resolution": [1280, 800],
    "keys": {
        "talk":      pygame.K_e,
        "officer":   pygame.K_q,
        "flashlight":pygame.K_f,
        "notebook":  pygame.K_TAB,
        "pause":     pygame.K_p,
    }
}

# ══════════════════════════════════════════════════════════════
#  ВСПОМОГАТЕЛЬНЫЕ РИСОВАЛКИ
# ══════════════════════════════════════════════════════════════

def draw_wrapped(surf, text, font, color, x, y, max_w, lh=None, alpha=255):
    if lh is None:
        lh = font.get_height() + 3
    words = text.split(' ')
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    for i, line in enumerate(lines):
        s = font.render(line, True, color)
        if alpha < 255:
            s.set_alpha(alpha)
        surf.blit(s, (x, y + i * lh))
    return y + len(lines) * lh

def txt(surf, text, font, color, x, y, alpha=255, center=False):
    s = font.render(str(text), True, color)
    if alpha < 255:
        s.set_alpha(alpha)
    px = x - s.get_width()//2 if center else x
    surf.blit(s, (px, y))
    return s.get_width()

def rect_border(surf, rect, col, width=1, radius=0):
    pygame.draw.rect(surf, col, rect, width, border_radius=radius)

def rect_fill(surf, rect, col, radius=0):
    pygame.draw.rect(surf, col, rect, border_radius=radius)

def scanlines(surf, alpha=12):
    s = pygame.Surface((W, 2), pygame.SRCALPHA)
    s.fill((0, 0, 0, alpha))
    for y in range(0, H, 4):
        surf.blit(s, (0, y))

def noise(surf, n=6):
    for _ in range(n):
        x = random.randint(0, W-1)
        y = random.randint(0, H-1)
        v = random.randint(0, 45)
        surf.set_at((x, y), (v, v, v))

def glitch(text, intensity=0.1):
    gc = "█▓▒░|\\#@!?~"
    return "".join(random.choice(gc) if random.random() < intensity else c for c in text)

def vignette_surf(strength=100):
    vig = pygame.Surface((W, H), pygame.SRCALPHA)
    for r in range(min(W, H)//2, 0, -2):
        a = int((1 - r/(min(W, H)/2)) * strength)
        pygame.draw.ellipse(vig, (0,0,0,a), (W//2-r, H//2-r, r*2, r*2), 2)
    return vig

VIG = vignette_surf(105)

def apply_display(resolution, fullscreen):
    global screen, W, H, VIG
    W, H = int(resolution[0]), int(resolution[1])
    flags = pygame.FULLSCREEN if fullscreen else 0
    screen = pygame.display.set_mode((W, H), flags)
    VIG = vignette_surf(105)

def draw_panel(surf, rect, bg=None, border=None, radius=4):
    if bg:
        rect_fill(surf, rect, bg, radius)
    if border:
        rect_border(surf, rect, border, 1, radius)

def draw_bar(surf, x, y, w, h, value, max_val, col_fg, col_bg=(17,14,22), label="", radius=3):
    rect_fill(surf, (x, y, w, h), col_bg, radius)
    fw = int(w * max(0, min(1, value/max_val)))
    if fw > 0:
        rect_fill(surf, (x, y, fw, h), col_fg, radius)
    rect_border(surf, (x, y, w, h), C["border"], 1, radius)
    if label:
        txt(surf, label, F["xxs"], C["text_dim"], x, y - 16)

def key_name(k):
    n = pygame.key.name(k).upper()
    return n if len(n) <= 6 else n[:5]+"."

# ══════════════════════════════════════════════════════════════
#  СОСТОЯНИЯ
# ══════════════════════════════════════════════════════════════

class GS:
    MENU = "menu"; SETTINGS = "settings"; LOAD = "load"
    BETWEEN = "between"; PLAYING = "playing"
    NOTEBOOK = "notebook"; DIALOGUE = "dialogue"; OFFICER = "officer"
    PAUSE = "pause"
    E_DEATH = "e_death"; E_WIN = "e_win"; E_FAIL = "e_fail"
    CREDITS = "credits"

# ══════════════════════════════════════════════════════════════
#  СОХРАНЕНИЕ
# ══════════════════════════════════════════════════════════════

MAX_SLOTS = 5

def empty_save():
    return {"case_idx": 0, "completed": 0,
            "dist": 100.0, "battery": 100.0,
            "dlg_idx": 0, "nq": 0,
            "contra": [], "notebook": [],
            "timestamp": ""}

def load_saves():
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        saves = data.get("slots", [empty_save()] * MAX_SLOTS)
        while len(saves) < MAX_SLOTS:
            saves.append(empty_save())
        return saves[:MAX_SLOTS], data.get("settings", DEFAULT_SETTINGS.copy()), data.get("completed", 0)
    except Exception:
        return [empty_save()] * MAX_SLOTS, DEFAULT_SETTINGS.copy(), 0

def write_saves(slots, settings, completed):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump({"slots": slots, "settings": settings, "completed": completed}, f,
                      ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

# ══════════════════════════════════════════════════════════════
#  МУЗЫКА
# ══════════════════════════════════════════════════════════════

def start_music(vol):
    if not AUDIO_OK:
        return
    try:
        if os.path.exists(MUSIC_FILE):
            pygame.mixer.music.load(MUSIC_FILE)
            pygame.mixer.music.set_volume(vol / 100.0)
            pygame.mixer.music.play(-1, fade_ms=2000)
    except Exception:
        pass

def set_music_vol(vol):
    if not AUDIO_OK: return
    try:
        pygame.mixer.music.set_volume(vol / 100.0)
    except Exception:
        pass

def gen_beep(freq=100, ms=300, vol=0.08):
    if not AUDIO_OK: return None
    try:
        sr = 22050; n = int(sr * ms / 1000)
        buf = bytearray(n * 2)
        for i in range(n):
            decay = 1.0 - i/n
            v = int(3000 * decay * math.sin(2*math.pi*freq*i/sr) + random.randint(-200,200))
            v = max(-32000, min(32000, v))
            buf[i*2] = v & 0xFF; buf[i*2+1] = (v>>8) & 0xFF
        s = pygame.mixer.Sound(buffer=bytes(buf)); s.set_volume(vol); return s
    except Exception: return None

SND_DANGER = gen_beep(65, 400)
SND_LUNGE  = gen_beep(50, 600)
SND_CLICK  = gen_beep(500, 60, 0.06)
SND_SELECT = gen_beep(350, 80, 0.05)
SND_SAVE   = gen_beep(600, 150, 0.07)

def play_sfx(snd, sfx_vol=80):
    if not AUDIO_OK or snd is None: return
    try:
        snd.set_volume((sfx_vol/100.0) * 0.12)
        snd.play()
    except Exception: pass

# ══════════════════════════════════════════════════════════════
#  КНОПКА UI
# ══════════════════════════════════════════════════════════════

class Button:
    def __init__(self, x, y, w, h, label, font=None, radius=4):
        self.rect   = pygame.Rect(x, y, w, h)
        self.label  = label
        self.font   = font or F["sm"]
        self.radius = radius
        self.hovered= False
        self.pressed= False
        self._anim  = 0.0

    def update(self, dt, mouse_pos, clicked):
        self.hovered = self.rect.collidepoint(mouse_pos)
        target = 1.0 if self.hovered else 0.0
        self._anim += (target - self._anim) * min(1, dt * 12)
        self.pressed = self.hovered and clicked
        return self.pressed

    def draw(self, surf, active=True):
        a = self._anim
        bg  = tuple(int(C["panel"][i]*(1-a) + C["panel2"][i]*a) for i in range(3))
        brd = tuple(int(C["border"][i]*(1-a) + C["accent"][i]*a) for i in range(3))
        tc  = C["text"] if active else C["text_dark"]
        if not active:
            bg = C["bg2"]; brd = C["border"]

        rect_fill(surf, self.rect, bg, self.radius)
        rect_border(surf, self.rect, brd, 1, self.radius)

        if a > 0.05:
            # свечение
            glow = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*C["accent"], int(a * 15)), (0,0,self.rect.w, self.rect.h), border_radius=self.radius)
            surf.blit(glow, self.rect.topleft)

        lbl = self.font.render(self.label, True, tc)
        surf.blit(lbl, (self.rect.centerx - lbl.get_width()//2,
                        self.rect.centery - lbl.get_height()//2))

# ══════════════════════════════════════════════════════════════
#  ГЛАВНЫЙ КЛАСС ИГРЫ
# ══════════════════════════════════════════════════════════════

class Game:
    def __init__(self):
        self.state   = GS.MENU
        self.gt      = 0.0   # global time
        self.pulse   = 0.0
        self.glitch_on = False
        self.glitch_t  = 1.0

        self.saves, self.settings, self.completed = load_saves()
        # merge missing keys
        for k, v in DEFAULT_SETTINGS["keys"].items():
            if k not in self.settings.get("keys", {}):
                self.settings.setdefault("keys", {})[k] = v
        if "music_vol" not in self.settings: self.settings["music_vol"] = 70
        if "sfx_vol"   not in self.settings: self.settings["sfx_vol"]   = 80
        if "lang"      not in self.settings: self.settings["lang"]      = "en"
        if "fullscreen" not in self.settings: self.settings["fullscreen"] = False
        if "resolution" not in self.settings: self.settings["resolution"] = [1280, 800]

        self.lang  = self.settings["lang"]
        self.keys  = self.settings["keys"]

        # Меню
        self._build_menu_buttons()

        # Настройки
        self.settings_tab    = "sound"   # sound / controls / language
        self.rebinding       = None      # ключ который переназначаем
        self.saved_msg_t     = 0.0

        # Загрузка
        self.load_selected   = 0

        # Между делами
        self.ci              = 0   # case index

        # Пауза
        self._build_pause_buttons()
        self.pause_saved_t   = 0.0
        self.pause_sel       = 0

        # Игровое состояние — инициализируем
        self._init_case(0)

        # Звук / музыка
        start_music(self.settings["music_vol"])

    # ── Построение кнопок ─────────────────────────────────────

    def _build_menu_buttons(self):
        bw, bh, by0 = 340, 52, 300
        bx = W//2 - bw//2
        self.menu_btns = [
            Button(bx, by0,        bw, bh, self.T("menu_play"),     F["md"]),
            Button(bx, by0+72,     bw, bh, self.T("menu_load"),     F["md"]),
            Button(bx, by0+144,    bw, bh, self.T("menu_settings"), F["md"]),
            Button(bx, by0+216,    bw, bh, self.T("menu_telegram"), F["md"]),
            Button(bx, by0+288,    bw, bh, self.T("menu_exit"),     F["md"]),
        ]

    def _build_pause_buttons(self):
        bw, bh, by0 = 300, 48, H//2 - 60
        bx = W//2 - bw//2
        self.pause_btns = [
            Button(bx, by0,      bw, bh, self.T("pause_resume"),  F["sm"]),
            Button(bx, by0+66,   bw, bh, self.T("pause_restart"), F["sm"]),
            Button(bx, by0+132,  bw, bh, self.T("pause_save"),    F["sm"]),
            Button(bx, by0+198,  bw, bh, self.T("pause_menu"),    F["sm"]),
        ]

    def T(self, key):
        return t(key, self.lang)

    # ── Инициализация дела ────────────────────────────────────

    def _init_case(self, idx, from_save=None):
        self.ci   = idx
        case      = CASES[idx]
        self.case = case
        self.feats= case["features"]

        if from_save:
            self.dist     = from_save.get("dist", 100.0)
            self.battery  = from_save.get("battery", 100.0)
            self.dlg_idx  = from_save.get("dlg_idx", 0)
            self.nq       = from_save.get("nq", 0)
            self.contra   = set(from_save.get("contra", []))
            self.notebook = from_save.get("notebook", [])
        else:
            self.dist     = 100.0
            self.battery  = 100.0
            self.dlg_idx  = 0
            self.nq       = 0
            self.contra   = set()
            self.notebook = []

        self.ap       = case["approach"]
        self.ret      = case["retreat"]
        self.bat_drain= 20.0 if "battery" in self.feats else 0.0
        self.bat_chr  = 7.5

        # Фонарь
        self.fl_held  = False

        # Диалог
        self.cur_q    = ""
        self.cur_txt  = ""
        self.cur_ch   = 0
        self.txt_done = False
        self.txt_t    = 0.0
        self.txt_spd  = 0.034

        # Офицер
        self.off_txt  = ""
        self.off_ch   = 0
        self.off_done = False
        self.off_t    = 0.0
        self.off_uses = 0

        # Анимация
        self.ct       = 0.0
        self.sway     = 0.0
        self.breathe  = 0.0

        # Тряска
        self.shake    = 0.0

        # Статус
        self.st_msg   = ""
        self.st_t     = 0.0

        # Смерть
        self.death_a  = 0

        # Рывок
        self.lunge_act = False
        self.lunge_t   = random.uniform(14.0, 25.0)
        self.lunge_warn= False
        self.lunge_dur = 0.0

        # Помехи
        self.interf    = False
        self.interf_t  = random.uniform(12.0, 20.0)
        self.interf_dur= 0.0
        self.inv_ctrl  = False

        # Двойник
        self.dbl_tgt   = random.randint(0, 1)
        self.dbl_hint  = 4.0
        self.aim       = -1
        self.dbl_sw_t  = random.uniform(9.0, 16.0)

        # Пауза sel
        self.pause_sel = 0

    def _make_save_data(self, slot_idx):
        s = empty_save()
        s["case_idx"]  = self.ci
        s["completed"] = self.completed
        s["dist"]      = round(self.dist, 1)
        s["battery"]   = round(self.battery, 1)
        s["dlg_idx"]   = self.dlg_idx
        s["nq"]        = self.nq
        s["contra"]    = list(self.contra)
        s["notebook"]  = self.notebook[:]
        s["timestamp"] = time.strftime("%d.%m.%Y %H:%M")
        self.saves[slot_idx] = s
        write_saves(self.saves, self.settings, self.completed)

    def _do_save(self, slot_idx=0):
        """Сохраняем в первый непустой слот или в 0."""
        self._make_save_data(slot_idx)
        play_sfx(SND_SAVE, self.settings["sfx_vol"])
        self.pause_saved_t = 2.5

    def _apply_settings(self):
        self.lang = self.settings["lang"]
        self.keys = self.settings["keys"]
        set_music_vol(self.settings["music_vol"])
        apply_display(self.settings["resolution"], self.settings["fullscreen"])
        write_saves(self.saves, self.settings, self.completed)
        self._build_menu_buttons()
        self._build_pause_buttons()

    # ── Перевод ───────────────────────────────────────────────

    def TL(self, d):
        """Перевод поля с {"ru":..., "en":...}"""
        return d.get(self.lang, d.get("ru", ""))

    # ═══════════════════════════════════════════════════════════
    #  UPDATE
    # ═══════════════════════════════════════════════════════════

    def update(self, dt, events, mouse_pos, mouse_click):
        self.gt     += dt
        self.ct     += dt
        self.pulse   = (math.sin(self.gt * 2.0) + 1) / 2
        self.sway    = math.sin(self.ct * 0.7) * 5
        self.breathe = math.sin(self.ct * 1.3) * 3
        if self.st_t > 0: self.st_t -= dt
        if self.shake > 0: self.shake = max(0, self.shake - dt*9)

        self.glitch_t -= dt
        if self.glitch_t <= 0:
            self.glitch_on = random.random() < 0.10
            self.glitch_t  = random.uniform(0.5, 3.0)

        # Кнопки паузы обновляем всегда
        for btn in self.pause_btns:
            btn.label = [self.T("pause_resume"), self.T("pause_restart"),
                         self.T("pause_save"),   self.T("pause_menu")][self.pause_btns.index(btn)]

        if self.state == GS.MENU:
            self._upd_menu(dt, events, mouse_pos, mouse_click)
        elif self.state == GS.SETTINGS:
            self._upd_settings(dt, events, mouse_pos, mouse_click)
        elif self.state == GS.LOAD:
            self._upd_load(dt, events, mouse_pos, mouse_click)
        elif self.state == GS.BETWEEN:
            self._upd_between(dt, events)
        elif self.state == GS.PLAYING:
            self._upd_playing(dt, events)
        elif self.state == GS.DIALOGUE:
            self._upd_dlg(dt, events)
        elif self.state == GS.OFFICER:
            self._upd_off(dt, events)
        elif self.state == GS.NOTEBOOK:
            self._upd_notebook(dt, events)
        elif self.state == GS.PAUSE:
            self._upd_pause(dt, events, mouse_pos, mouse_click)
        elif self.state in (GS.E_DEATH, GS.E_WIN, GS.E_FAIL):
            self._upd_ending(dt, events)
        elif self.state == GS.CREDITS:
            self._upd_credits(dt, events)

    # ── Меню ──────────────────────────────────────────────────

    def _upd_menu(self, dt, events, mp, mc):
        for i, btn in enumerate(self.menu_btns):
            if btn.update(dt, mp, mc):
                play_sfx(SND_SELECT, self.settings["sfx_vol"])
                if i == 0:
                    idx = min(self.completed, len(CASES)-1)
                    self._init_case(idx)
                    self.state = GS.BETWEEN if idx > 0 else GS.PLAYING
                elif i == 1:
                    self.state = GS.LOAD
                elif i == 2:
                    self.state = GS.SETTINGS
                elif i == 3:
                    webbrowser.open(TG_URL)
                elif i == 4:
                    pygame.quit(); sys.exit()
        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()

    # ── Настройки ─────────────────────────────────────────────

    def _upd_settings(self, dt, events, mp, mc):
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if self.rebinding:
                    if ev.key != pygame.K_ESCAPE:
                        self.keys[self.rebinding] = ev.key
                        self.settings["keys"] = self.keys
                    self.rebinding = None
                    self._apply_settings()
                    return
                if ev.key == pygame.K_ESCAPE:
                    self._apply_settings()
                    self.state = GS.MENU
                    return
        if self.rebinding:
            return
        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mx, my = ev.pos
                # Вкладки
                tabs = [("sound", 90), ("controls", 230), ("language", 370), ("display", 510)]
                for tab_id, tx in tabs:
                    tr = pygame.Rect(W//2-280+tx-55, 130, 110, 36)
                    if tr.collidepoint(mx, my):
                        self.settings_tab = tab_id
                        play_sfx(SND_CLICK, self.settings["sfx_vol"])

                if self.settings_tab == "sound":
                    sx = W//2 - 180; sy = 260; sw = 360
                    if sy-10 <= my <= sy+20 and sx <= mx <= sx+sw:
                        self.settings["music_vol"] = int((mx-sx)/sw*100)
                        set_music_vol(self.settings["music_vol"])
                    sy2 = 330
                    if sy2-10 <= my <= sy2+20 and sx <= mx <= sx+sw:
                        self.settings["sfx_vol"] = int((mx-sx)/sw*100)

                elif self.settings_tab == "language":
                    for li, lang in enumerate(["ru", "en"]):
                        lr = pygame.Rect(W//2 - 100 + li*120, 260, 100, 44)
                        if lr.collidepoint(mx, my):
                            self.settings["lang"] = lang
                            self._apply_settings()

                elif self.settings_tab == "controls":
                    key_list = ["talk","officer","flashlight","notebook","pause"]
                    for i, kname in enumerate(key_list):
                        kr = pygame.Rect(W//2+30, 240 + i*52, 120, 38)
                        if kr.collidepoint(mx, my):
                            self.rebinding = kname
                            play_sfx(SND_CLICK, self.settings["sfx_vol"])

                elif self.settings_tab == "display":
                    # Resolution buttons
                    for i, res in enumerate(RESOLUTIONS):
                        rr = pygame.Rect(W//2 - 200 + (i % 2)*210, 255 + (i // 2)*60, 190, 42)
                        if rr.collidepoint(mx, my):
                            self.settings["resolution"] = list(res)
                            play_sfx(SND_CLICK, self.settings["sfx_vol"])
                            self._apply_settings()
                    # Fullscreen toggle
                    fr = pygame.Rect(W//2 - 100, 405, 200, 44)
                    if fr.collidepoint(mx, my):
                        self.settings["fullscreen"] = not self.settings["fullscreen"]
                        play_sfx(SND_CLICK, self.settings["sfx_vol"])
                        self._apply_settings()

                # Кнопка назад
                back_r = pygame.Rect(W//2 - 100, H-90, 200, 44)
                if back_r.collidepoint(mx, my):
                    self._apply_settings()
                    self.state = GS.MENU

    # ── Загрузка ──────────────────────────────────────────────

    def _upd_load(self, dt, events, mp, mc):
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    self.state = GS.MENU
                elif ev.key == pygame.K_UP:
                    self.load_selected = (self.load_selected - 1) % MAX_SLOTS
                elif ev.key == pygame.K_DOWN:
                    self.load_selected = (self.load_selected + 1) % MAX_SLOTS
                elif ev.key == pygame.K_RETURN:
                    s = self.saves[self.load_selected]
                    if s.get("timestamp"):
                        ci = s.get("case_idx", 0)
                        self._init_case(ci, from_save=s)
                        self.completed = max(self.completed, s.get("completed", 0))
                        self.state = GS.PLAYING
                        play_sfx(SND_SELECT, self.settings["sfx_vol"])
                elif ev.key == pygame.K_DELETE:
                    self.saves[self.load_selected] = empty_save()
                    write_saves(self.saves, self.settings, self.completed)
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mx, my = ev.pos
                for i in range(MAX_SLOTS):
                    sr = pygame.Rect(W//2-280, 170 + i*88, 560, 74)
                    if sr.collidepoint(mx, my):
                        if self.load_selected == i:
                            # двойной клик — загружаем
                            s = self.saves[i]
                            if s.get("timestamp"):
                                ci = s.get("case_idx", 0)
                                self._init_case(ci, from_save=s)
                                self.completed = max(self.completed, s.get("completed",0))
                                self.state = GS.PLAYING
                        else:
                            self.load_selected = i

    # ── Между делами ──────────────────────────────────────────

    def _upd_between(self, dt, events):
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_RETURN:
                    self.state = GS.PLAYING
                elif ev.key == pygame.K_ESCAPE:
                    self.state = GS.MENU

    # ── Игра ──────────────────────────────────────────────────

    def _check_pause(self, events):
        pk = self.keys.get("pause", pygame.K_p)
        for ev in events:
            if ev.type == pygame.KEYDOWN and (ev.key == pk or ev.key == pygame.K_ESCAPE):
                self.state = GS.PAUSE
                return True
        return False

    def _upd_playing(self, dt, events):
        if self._check_pause(events): return
        self._upd_flashlight(dt)
        self._upd_danger(dt)
        if "lunge"        in self.feats: self._upd_lunge(dt)
        if "interference" in self.feats: self._upd_interf(dt)
        if "double"       in self.feats: self._upd_double(dt)
        # Клавиши
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                k = ev.key
                if k == self.keys.get("talk",      pygame.K_e): self._do_talk()
                elif k == self.keys.get("officer",  pygame.K_q): self._do_officer()
                elif k == self.keys.get("notebook", pygame.K_TAB): self.state = GS.NOTEBOOK
                elif k == pygame.K_LEFT:  self.aim = 0
                elif k == pygame.K_RIGHT: self.aim = 1
            if ev.type == pygame.KEYDOWN and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_down()
            if ev.type == pygame.KEYUP and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_up()

    def _upd_dlg(self, dt, events):
        if self._check_pause(events): return
        self._approach(self.ap * 0.38 * dt)
        if self.dist <= 0: self._die(); return
        # Печатание
        if not self.txt_done:
            self.txt_t += dt
            while self.txt_t >= self.txt_spd and self.cur_ch < len(self.cur_txt):
                self.cur_ch += 1; self.txt_t -= self.txt_spd
            if self.cur_ch >= len(self.cur_txt): self.txt_done = True
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.txt_done: self.state = GS.PLAYING
                    else: self.cur_ch = len(self.cur_txt); self.txt_done = True
        # Фонарь разрешён во время диалога
        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_down()
            if ev.type == pygame.KEYUP and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_up()

    def _upd_off(self, dt, events):
        if self._check_pause(events): return
        self._approach(self.ap * 0.22 * dt)
        if self.dist <= 0: self._die(); return
        if not self.off_done:
            self.off_t += dt
            while self.off_t >= self.txt_spd and self.off_ch < len(self.off_txt):
                self.off_ch += 1; self.off_t -= self.txt_spd
            if self.off_ch >= len(self.off_txt): self.off_done = True
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.off_done: self.state = GS.PLAYING
                    else: self.off_ch = len(self.off_txt); self.off_done = True
        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_down()
            if ev.type == pygame.KEYUP and ev.key == self.keys.get("flashlight", pygame.K_f):
                self._fl_up()

    def _upd_notebook(self, dt, events):
        if self._check_pause(events): return
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key in (self.keys.get("notebook", pygame.K_TAB), pygame.K_ESCAPE):
                    self.state = GS.PLAYING

    # ── Пауза ─────────────────────────────────────────────────

    def _upd_pause(self, dt, events, mp, mc):
        if self.pause_saved_t > 0: self.pause_saved_t -= dt
        # Клавиатура
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE or ev.key == self.keys.get("pause", pygame.K_p):
                    self.state = GS.PLAYING
                    return
                elif ev.key == pygame.K_UP:
                    self.pause_sel = (self.pause_sel - 1) % 4
                elif ev.key == pygame.K_DOWN:
                    self.pause_sel = (self.pause_sel + 1) % 4
                elif ev.key == pygame.K_RETURN:
                    self._pause_action(self.pause_sel)
        for i, btn in enumerate(self.pause_btns):
            if btn.update(dt, mp, mc):
                self._pause_action(i)

    def _pause_action(self, idx):
        play_sfx(SND_SELECT, self.settings["sfx_vol"])
        if idx == 0:
            self.state = GS.PLAYING
        elif idx == 1:
            self._init_case(self.ci)
            self.state = GS.PLAYING
        elif idx == 2:
            self._do_save(0)
        elif idx == 3:
            self.state = GS.MENU

    # ── Концовки ──────────────────────────────────────────────

    def _upd_ending(self, dt, events):
        if self.state == GS.E_WIN:
            self.completed = max(self.completed, self.ci + 1)
            write_saves(self.saves, self.settings, self.completed)
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    self._init_case(self.ci); self.state = GS.PLAYING
                elif ev.key == pygame.K_ESCAPE:
                    self.state = GS.MENU
                elif ev.key == pygame.K_RETURN and self.state == GS.E_WIN:
                    nxt = self.ci + 1
                    if nxt >= len(CASES):
                        self.state = GS.CREDITS
                    else:
                        self._init_case(nxt); self.state = GS.BETWEEN

    def _upd_credits(self, dt, events):
        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                self.completed = 0
                self._init_case(0)
                self.state = GS.MENU

    # ── Механики ──────────────────────────────────────────────

    def _approach(self, d):
        self.dist = max(0.0, self.dist - d)

    def _fl_down(self):
        if self.battery > 0:
            self.fl_held = True
            if self.lunge_act:
                self.lunge_act = False
                self.lunge_t   = random.uniform(14.0, 24.0)
                self.lunge_warn= False

    def _fl_up(self):
        self.fl_held = False

    def _upd_flashlight(self, dt):
        fl_eff = self.fl_held and self.battery > 0
        if fl_eff:
            if self.bat_drain > 0:
                self.battery = max(0, self.battery - self.bat_drain * dt)
            if self.battery <= 0:
                self.fl_held = False
                self._msg(self.T("hud_bat_empty"), 2.5)
                play_sfx(SND_DANGER, self.settings["sfx_vol"])

            if "double" in self.feats:
                if self.aim == self.dbl_tgt:
                    self.dist = min(100, self.dist + self.ret * dt)
            else:
                self.dist = min(100, self.dist + self.ret * dt)
        else:
            self.battery = min(100, self.battery + self.bat_chr * dt)

    def _upd_danger(self, dt):
        fl_eff = self.fl_held and self.battery > 0
        eff = fl_eff and ("double" not in self.feats or self.aim == self.dbl_tgt)
        if not eff:
            self._approach(self.ap * dt)
        if self.dist <= 0:
            self._die()

    def _upd_lunge(self, dt):
        if self.lunge_act:
            self.dist      -= 40.0 * dt
            self.lunge_dur -= dt
            if self.lunge_dur <= 0 or self.dist <= 0:
                self.lunge_act  = False
                self.lunge_t    = random.uniform(13.0, 23.0)
                self.lunge_warn = False
                if self.dist <= 0: self._die()
        else:
            self.lunge_t -= dt
            if self.lunge_t <= 1.8: self.lunge_warn = True
            if self.lunge_t <= 0:
                if self.fl_held and self.battery > 0:
                    self.lunge_t    = random.uniform(14.0, 24.0)
                    self.lunge_warn = False
                else:
                    self.lunge_act  = True
                    self.lunge_dur  = 1.3
                    self.lunge_warn = False
                    self.shake      = 1.2
                    play_sfx(SND_LUNGE, self.settings["sfx_vol"])

    def _upd_interf(self, dt):
        if self.interf:
            self.interf_dur -= dt
            if self.interf_dur <= 0:
                self.interf   = False
                self.inv_ctrl = False
                self.interf_t = random.uniform(11.0, 20.0)
        else:
            self.interf_t -= dt
            if self.interf_t <= 0:
                self.interf     = True
                self.interf_dur = random.uniform(4.5, 8.0)
                self.inv_ctrl   = random.random() < 0.5
                self.shake      = 0.6
                if self.inv_ctrl:
                    self._msg(self.T("hud_inv_ctrl"), 4.5)
                else:
                    self._msg(self.T("hud_interf"), 2.0)

    def _upd_double(self, dt):
        if self.dbl_hint > 0: self.dbl_hint -= dt
        self.dbl_sw_t -= dt
        if self.dbl_sw_t <= 0:
            self.dbl_tgt  = 1 - self.dbl_tgt
            self.dbl_sw_t = random.uniform(8.0, 15.0)
            self._msg(self.T("hud_moved"), 2.0)

    def _die(self):
        self.dist = 0.0; self.state = GS.E_DEATH; self.death_a = 0
        play_sfx(SND_DANGER, self.settings["sfx_vol"])

    def _end_case(self):
        c = self.case
        if len(self.contra) >= c["need_con"] and self.nq >= c["need_q"]:
            self.state = GS.E_WIN
        else:
            self.state = GS.E_FAIL

    def _msg(self, text, dur=3.0):
        self.st_msg = text; self.st_t = dur

    # ── Действия ──────────────────────────────────────────────

    def _do_talk(self):
        if self.state != GS.PLAYING: return
        if self.inv_ctrl: self._real_officer(); return
        if self.dlg_idx >= len(self.case["dialogue"]):
            self._end_case(); return
        e = self.case["dialogue"][self.dlg_idx]
        self.cur_q   = self.TL(e["q"])
        self.cur_txt = self.TL(e["a"])
        self.cur_ch  = 0; self.txt_done = False; self.txt_t = 0.0
        self.notebook.append({"q": self.cur_q, "a": self.cur_txt,
                               "type": e["type"], "cid": e["cid"]})
        if e["type"] == "con" and e["cid"]:
            self.contra.add(e["cid"])
        self.dlg_idx += 1; self.nq += 1
        self.state = GS.DIALOGUE
        play_sfx(SND_CLICK, self.settings["sfx_vol"])

    def _do_officer(self):
        if self.state != GS.PLAYING: return
        if self.inv_ctrl: self._do_talk_direct(); return
        self._real_officer()

    def _do_talk_direct(self):
        if self.dlg_idx >= len(self.case["dialogue"]):
            self._end_case(); return
        e = self.case["dialogue"][self.dlg_idx]
        self.cur_q   = self.TL(e["q"])
        self.cur_txt = self.TL(e["a"])
        self.cur_ch  = 0; self.txt_done = False; self.txt_t = 0.0
        self.notebook.append({"q": self.cur_q, "a": self.cur_txt,
                               "type": e["type"], "cid": e["cid"]})
        if e["type"] == "con" and e["cid"]:
            self.contra.add(e["cid"])
        self.dlg_idx += 1; self.nq += 1
        self.state = GS.DIALOGUE
        play_sfx(SND_CLICK, self.settings["sfx_vol"])

    def _real_officer(self):
        idx = min(self.off_uses, len(self.case["officer"])-1)
        self.off_txt  = self.TL(self.case["officer"][idx])
        self.off_ch   = 0; self.off_done = False; self.off_t = 0.0
        self.off_uses += 1
        self.state = GS.OFFICER
        play_sfx(SND_CLICK, self.settings["sfx_vol"])

    # ═══════════════════════════════════════════════════════════
    #  DRAW
    # ═══════════════════════════════════════════════════════════

    def draw(self):
        sx = int(self.shake * random.uniform(-6,6)) if self.shake > 0.15 else 0
        sy = int(self.shake * random.uniform(-4,4)) if self.shake > 0.15 else 0
        if sx or sy:
            buf = pygame.Surface((W, H)); self._draw_all(buf)
            screen.blit(buf, (sx, sy))
        else:
            self._draw_all(screen)
        pygame.display.flip()

    def _draw_all(self, s):
        s.fill(C["bg"])
        if self.state == GS.MENU:             self._d_menu(s)
        elif self.state == GS.SETTINGS:       self._d_settings(s)
        elif self.state == GS.LOAD:           self._d_load(s)
        elif self.state == GS.BETWEEN:        self._d_between(s)
        elif self.state == GS.CREDITS:        self._d_credits(s)
        elif self.state == GS.E_DEATH:        self._d_death(s)
        elif self.state in (GS.E_WIN, GS.E_FAIL): self._d_result(s, self.state == GS.E_WIN)
        else:
            self._d_scene(s)
            if self.state == GS.NOTEBOOK:     self._d_notebook(s)
            elif self.state == GS.DIALOGUE:   self._d_dialogue(s)
            elif self.state == GS.OFFICER:    self._d_officer_box(s)
            if self.state == GS.PAUSE:        self._d_pause(s)
            if self.interf:                   self._d_interf(s)
        scanlines(s, 14)
        noise(s, 5)

    # ── ═══ МЕНЮ ═══ ──────────────────────────────────────────

    def _d_menu(self, s):
        # Фон — вертикальный градиент
        for y in range(H):
            p = y / H
            r = int(C["bg"][0] + p * 8)
            g = int(C["bg"][1] + p * 4)
            b = int(C["bg"][2] + p * 12)
            pygame.draw.line(s, (r,g,b), (0,y), (W,y))

        # Декоративные вертикальные линии
        t = self.gt
        for i in range(12):
            x   = int(W * (i+1)/13)
            pha = i * 0.5
            a   = int(abs(math.sin(t*0.3 + pha)) * 30 + 5)
            ls  = pygame.Surface((1, H), pygame.SRCALPHA)
            ls.fill((*C["border"], a))
            s.blit(ls, (x, 0))

        # Большой заголовок
        title_str = "INTERROGATION"
        if self.glitch_on:
            title_str = glitch(title_str, 0.18)

        # Тень заголовка
        shadow = F["xl"].render(title_str, True, C["blood"])
        s.blit(shadow, (W//2 - shadow.get_width()//2 + 3, 103))
        # Основной
        title = F["xl"].render(title_str, True, C["accent"])
        s.blit(title, (W//2 - title.get_width()//2, 100))

        # Подзаголовок
        sub = F["xs"].render(self.T("menu_subtitle"), True, C["text_dim"])
        s.blit(sub, (W//2 - sub.get_width()//2, 185))

        # Горизонтальная линия
        lw = 400
        pygame.draw.line(s, C["border2"], (W//2-lw//2, 212), (W//2+lw//2, 212), 1)

        # Кнопки
        for btn in self.menu_btns:
            btn.draw(s)

        # Прогресс
        prog_y = 580
        prog_str = f"{self.T('menu_cases')}: {self.completed} / 5"
        ps = F["xs"].render(prog_str, True, C["gold"])
        s.blit(ps, (W//2 - ps.get_width()//2, prog_y))
        # Иконки дел
        for i in range(5):
            done = i < self.completed
            cx   = W//2 - 60 + i*30
            col  = C["green"] if done else C["border"]
            pygame.draw.circle(s, col, (cx, prog_y + 30), 8)
            pygame.draw.circle(s, C["border2"], (cx, prog_y + 30), 8, 1)
            if done:
                ts = F["xxs"].render("✓", True, C["bg"])
                s.blit(ts, (cx-ts.get_width()//2, prog_y+21))

        # Версия / автор
        ver = F["xxs"].render("v2.0  ·  psychological horror  ·  5 cases", True, C["text_dark"])
        s.blit(ver, (W//2 - ver.get_width()//2, H-30))

        s.blit(VIG, (0,0))

    # ── ═══ НАСТРОЙКИ ═══ ─────────────────────────────────────

    def _d_settings(self, s):
        # Фон
        draw_panel(s, (0,0,W,H), C["bg"])
        draw_panel(s, (W//2-320, 80, 640, H-120), C["panel"], C["border2"], 8)

        txt(s, self.T("set_title"), F["lg"], C["accent"], W//2, 100, center=True)
        pygame.draw.line(s, C["border2"], (W//2-280, 145), (W//2+280, 145), 1)

        # Вкладки — 4 штуки
        tab_ids    = ["sound", "controls", "language", "display"]
        tab_labels = {
            "sound":    "SOUND"   if self.lang=="en" else "ЗВУК",
            "controls": self.T("set_controls"),
            "language": self.T("set_lang"),
            "display":  "DISPLAY" if self.lang=="en" else "ЭКРАН",
        }
        tab_x_offsets = [90, 230, 370, 510]
        for tab_id, tx in zip(tab_ids, tab_x_offsets):
            tr  = pygame.Rect(W//2-280+tx-55, 153, 110, 32)
            active = self.settings_tab == tab_id
            bg  = C["panel2"] if active else C["panel"]
            brd = C["accent"] if active else C["border"]
            tc  = C["text"]   if active else C["text_dim"]
            draw_panel(s, tr, bg, brd, 4)
            tls = F["xs"].render(tab_labels[tab_id], True, tc)
            s.blit(tls, (tr.centerx - tls.get_width()//2, tr.centery - tls.get_height()//2))

        if self.settings_tab == "sound":
            self._d_settings_sound(s)
        elif self.settings_tab == "controls":
            self._d_settings_controls(s)
        elif self.settings_tab == "language":
            self._d_settings_language(s)
        elif self.settings_tab == "display":
            self._d_settings_display(s)

        # Назад
        back_r = pygame.Rect(W//2-100, H-88, 200, 40)
        draw_panel(s, back_r, C["panel"], C["border"], 4)
        bs = F["sm"].render(self.T("set_back"), True, C["text_dim"])
        s.blit(bs, (back_r.centerx-bs.get_width()//2, back_r.centery-bs.get_height()//2))

    def _d_settings_sound(self, s):
        y0 = 220
        for i, (label_key, vol_key) in enumerate([("set_music", "music_vol"), ("set_sfx", "sfx_vol")]):
            y = y0 + i * 90
            txt(s, self.T(label_key), F["sm"], C["text"], W//2-180, y)
            sv = int(self.settings[vol_key])
            sx, sw, sh = W//2-180, 360, 14
            # Трек
            draw_bar(s, sx, y+34, sw, sh, sv, 100,
                     C["accent"] if vol_key=="music_vol" else C["cyan"], C["panel2"])
            # Значение
            txt(s, f"{sv}%", F["xs"], C["gold"], sx+sw+12, y+30)

    def _d_settings_controls(self, s):
        y0 = 215
        key_order = ["talk","officer","flashlight","notebook","pause"]
        labels = [self.T("set_talk"), self.T("set_officer"),
                  self.T("set_flashlight"), self.T("set_notebook"), self.T("set_pause")]
        for i, (kname, label) in enumerate(zip(key_order, labels)):
            y = y0 + i * 52
            txt(s, label, F["sm"], C["text_dim"], W//2-220, y)
            kr  = pygame.Rect(W//2+30, y-4, 120, 36)
            active = self.rebinding == kname
            bg  = C["accent2"] if active else C["panel2"]
            brd = C["accent"]  if active else C["border"]
            draw_panel(s, kr, bg, brd, 4)
            if active:
                kl = F["xs"].render(self.T("set_press_key"), True, C["text"])
            else:
                kl = F["sm"].render(f"[ {key_name(self.keys.get(kname, 0))} ]", True, C["gold"])
            s.blit(kl, (kr.centerx-kl.get_width()//2, kr.centery-kl.get_height()//2))

    def _d_settings_language(self, s):
        y0 = 240
        langs = [("ru", "РУССКИЙ"), ("en", "ENGLISH")]
        for i, (lk, lname) in enumerate(langs):
            lr  = pygame.Rect(W//2-100 + i*120, y0, 100, 44)
            active = self.settings["lang"] == lk
            bg  = C["panel2"] if active else C["panel"]
            brd = C["accent"] if active else C["border"]
            tc  = C["text"]   if active else C["text_dim"]
            draw_panel(s, lr, bg, brd, 6)
            ls2 = F["sm"].render(lname, True, tc)
            s.blit(ls2, (lr.centerx-ls2.get_width()//2, lr.centery-ls2.get_height()//2))

    def _d_settings_display(self, s):
        # Resolution label
        txt(s, self.T("set_resolution"), F["sm"], C["text"], W//2-200, 215)
        cur_res = self.settings.get("resolution", [1280, 800])
        for i, res in enumerate(RESOLUTIONS):
            rr = pygame.Rect(W//2 - 200 + (i % 2)*210, 255 + (i // 2)*60, 190, 42)
            active = (cur_res[0] == res[0] and cur_res[1] == res[1])
            bg  = C["panel2"] if active else C["panel"]
            brd = C["accent"] if active else C["border"]
            tc  = C["text"]   if active else C["text_dim"]
            draw_panel(s, rr, bg, brd, 6)
            label = f"{res[0]}×{res[1]}"
            ls = F["sm"].render(label, True, tc)
            s.blit(ls, (rr.centerx - ls.get_width()//2, rr.centery - ls.get_height()//2))

        # Fullscreen toggle
        txt(s, self.T("set_fullscreen"), F["sm"], C["text"], W//2-200, 385)
        fs_on = self.settings.get("fullscreen", False)
        fr = pygame.Rect(W//2 - 100, 405, 200, 44)
        brd = C["accent"] if fs_on else C["border"]
        bg  = C["panel2"] if fs_on else C["panel"]
        draw_panel(s, fr, bg, brd, 6)
        fs_label = self.T("set_fullscreen_on") if fs_on else self.T("set_fullscreen_off")
        fs_col   = C["green"] if fs_on else C["text_dim"]
        fls = F["sm"].render(fs_label, True, fs_col)
        s.blit(fls, (fr.centerx - fls.get_width()//2, fr.centery - fls.get_height()//2))

    # ── ═══ ЗАГРУЗКА ═══ ──────────────────────────────────────

    def _d_load(self, s):
        draw_panel(s, (W//2-320, 60, 640, H-80), C["panel"], C["border2"], 8)
        txt(s, self.T("load_title"), F["lg"], C["accent"], W//2, 80, center=True)
        pygame.draw.line(s, C["border2"], (W//2-280,125),(W//2+280,125),1)

        for i, sv in enumerate(self.saves):
            y    = 140 + i * 88
            sel  = i == self.load_selected
            sr   = pygame.Rect(W//2-275, y, 550, 72)
            bg   = C["panel2"] if sel else C["panel"]
            brd  = C["accent"] if sel else C["border"]
            draw_panel(s, sr, bg, brd, 6)

            slot_s = F["xs"].render(f"{self.T('load_slot')} {i+1}", True, C["text_dim"])
            s.blit(slot_s, (sr.x+14, sr.y+8))

            ts_str = sv.get("timestamp","")
            if ts_str:
                ci     = sv.get("case_idx", 0)
                comp   = sv.get("completed", 0)
                ctitle = CASES[min(ci, len(CASES)-1)]["title"][self.lang]
                ms = F["sm"].render(ctitle, True, C["text"] if sel else C["text_dim"])
                s.blit(ms, (sr.x+14, sr.y+28))
                ts = F["xxs"].render(ts_str + f"  |  {self.T('menu_cases')}: {comp}/5",
                                     True, C["text_dark"])
                s.blit(ts, (sr.x+14, sr.y+52))
            else:
                es = F["sm"].render(self.T("load_empty"), True, C["text_dark"])
                s.blit(es, (sr.x+14, sr.y+26))

        # Подсказки
        hints = [("ENTER — загрузить" if self.lang=="ru" else "ENTER — load", C["text_dim"]),
                 (self.T("load_del"), C["accent2"]),
                 ("ESC — " + ("назад" if self.lang=="ru" else "back"), C["text_dark"])]
        for i, (h, hc) in enumerate(hints):
            hs = F["xxs"].render(h, True, hc)
            s.blit(hs, (W//2 - hs.get_width()//2, H-65 + i*18))

    # ── ═══ СЦЕНА ДОПРОСА ═══ ─────────────────────────────────

    def _d_scene(self, s):
        # Фон комнаты
        for y in range(H):
            p = y/H
            r = int(7 + p*5); g = int(5 + p*3); b = int(9 + p*7)
            pygame.draw.line(s, (r,g,b), (0,y),(W,y))

        # Стены
        draw_panel(s, (50,45,W-100,H-185), C["panel"], C["border"], 2)
        # Декоративные панели на стенах
        for i in range(3):
            wx = 70 + i*380; wy = 60
            draw_panel(s, (wx, wy, 110, 8), None, C["border"], 0)

        # Тусклый свет с потолка
        for r in range(180, 0, -4):
            a = int((1-r/180)*18)
            pygame.draw.circle(s, (195,170,85), (W//2, -30), r+30)
        ls = pygame.Surface((380, 220), pygame.SRCALPHA)
        for r in range(110, 0, -4):
            a = int((1-r/110)*20)
            pygame.draw.circle(ls, (195,170,85,a), (190, 0), r)
        s.blit(ls, (W//2-190, 0))

        # Стол
        ty = H - 360
        draw_panel(s, (W//2-210, ty, 420, 24), (36,28,21), (52,40,28), 2)
        for ox in (-196, 172):
            draw_panel(s, (W//2+ox, ty+24, 24, 60), (30,23,17), (44,34,22), 2)
        # Папка на столе
        draw_panel(s, (W//2-60, ty-5, 90, 14), (50,35,20), (70,48,26), 2)
        draw_panel(s, (W//2-58, ty-3, 86, 10), (60,42,24), None, 1)

        # Подозреваемый
        if "double" in self.feats:
            self._d_double(s)
        else:
            self._d_suspect(s, self.dist, W//2, main=True, fake=False)

        # Фонарь
        if self.fl_held and self.battery > 0:
            self._d_flashlight(s)

        # Предупреждение рывка
        if self.lunge_warn and not self.lunge_act:
            pa  = int(90 + self.pulse*155)
            ws  = F["md"].render(self.T("hud_hold_light"), True, (pa, pa//2, 0))
            wsh = ws.copy(); wsh.set_alpha(int(self.pulse*200))
            s.blit(wsh, (W//2 - ws.get_width()//2, 100))

        self._d_hud(s)

    # ── Подозреваемый ─────────────────────────────────────────

    def _d_suspect(self, s, dist, cx, main=True, fake=False):
        dr     = dist / 100.0
        scale  = 0.32 + (1.0-dr)*0.95
        bw     = int(120*scale)
        bh     = int(160*scale)
        hr     = int(44*scale)
        threat = 1.0-dr

        by     = H - 330
        cy     = by - int(bh*0.6) + int(self.breathe*scale)
        sx2    = cx + int(self.sway*scale)
        hy     = cy - hr - int(5*scale)

        # Тело
        if fake:
            tc = (int(12+threat*6), int(15+threat*4), int(28+threat*12))
            hc = (25, 30, 48)
        else:
            bd = int(15+threat*10)
            tc = (int(bd+threat*40), bd, bd)
            hc = (int(50+threat*28), int(38-threat*18), int(34-threat*16))

        # Тень под телом
        sha = int(threat*120)
        ss  = pygame.Surface((int(bw*1.4), int(20*scale)), pygame.SRCALPHA)
        pygame.draw.ellipse(ss, (0,0,0,sha), ss.get_rect())
        s.blit(ss, (sx2-ss.get_width()//2, by-ss.get_height()//2))

        # Тело
        pygame.draw.ellipse(s, tc, (sx2-bw//2, cy, bw, bh))
        # Галстук/рубашка — деталь
        if not fake:
            collar_w = int(20*scale); collar_h = int(40*scale)
            pygame.draw.rect(s, (int(bd*1.5), int(bd*0.8), int(bd*0.8)),
                             (sx2-collar_w//2, cy+int(8*scale), collar_w, collar_h), border_radius=2)

        # Голова
        pygame.draw.circle(s, hc, (sx2, hy), hr)
        # Контур головы
        pygame.draw.circle(s, (max(0,hc[0]-15), max(0,hc[1]-10), max(0,hc[2]-10)), (sx2,hy), hr, 1)

        # Глаза
        eo = int(14*scale); er = max(2, int(5*scale))
        blink = abs(math.sin(self.ct*(0.6 if main else 0.85))) > 0.93
        if not blink:
            gl = int(60+threat*130)
            gc = (gl, int(gl*0.15), int(gl*0.15)) if not fake else (15, 35, gl)
            pygame.draw.circle(s, gc, (sx2-eo, hy-int(5*scale)), er)
            pygame.draw.circle(s, gc, (sx2+eo, hy-int(5*scale)), er)
            # Зрачки
            pygame.draw.circle(s, (0,0,0), (sx2-eo, hy-int(5*scale)), max(1, er-2))
            pygame.draw.circle(s, (0,0,0), (sx2+eo, hy-int(5*scale)), max(1, er-2))
            # Блик
            pygame.draw.circle(s, (min(255,gl+60),min(255,int(gl*0.3)+40),min(255,int(gl*0.3)+40)),
                               (sx2-eo-1, hy-int(6*scale)-1), max(1,er//3))

        # Рот — оскал при угрозе
        if threat > 0.42 and not fake:
            mw  = int(18*scale); mh = int(7*scale)
            mr  = pygame.Rect(sx2-mw//2, hy+int(13*scale)-mh//2, mw, mh)
            pygame.draw.ellipse(s, (50,0,0), mr)
            pygame.draw.ellipse(s, (85,5,5), mr, 1)

        # Опасность — текст
        if dist < 25 and main and not fake:
            da = int((1-dist/25)*215)
            ds = pygame.Surface((220,28), pygame.SRCALPHA)
            dt = F["sm"].render(self.T("hud_danger"), True, (230,0,0))
            ds.blit(dt, (0,0)); ds.set_alpha(da)
            s.blit(ds, (sx2-110, cy-int(hr*2.5)-35))

        # Красный ореол при критической угрозе
        if threat > 0.75 and main and not fake:
            aura = pygame.Surface((bw*3, bh*2), pygame.SRCALPHA)
            for r in range(min(bw,bh), 0, -5):
                a = int(threat*15*(1-r/min(bw,bh)))
                pygame.draw.ellipse(aura, (180,0,0,a),
                                    (bw*1.5-r, bh-r//2, r*2, r))
            s.blit(aura, (sx2-bw*3//2, cy-bh//2))

    def _d_double(self, s):
        lcx = W//2-175; rcx = W//2+175
        mc  = lcx if self.dbl_tgt==0 else rcx
        fc  = rcx if self.dbl_tgt==0 else lcx
        self._d_suspect(s, self.dist, fc, main=False, fake=True)
        self._d_suspect(s, self.dist, mc, main=True,  fake=False)
        if self.dbl_hint > 0:
            a  = min(255, int(self.dbl_hint/4.0*255))
            hs = F["sm"].render(self.T("hud_aim_hint"), True, C["cyan"])
            hs.set_alpha(a)
            s.blit(hs, (W//2-hs.get_width()//2, H//2-210))
        if self.aim >= 0:
            acx = lcx if self.aim==0 else rcx
            pa  = int(self.pulse*115+75)
            col = C["cyan"] if self.aim==self.dbl_tgt else (pa,25,25)
            pygame.draw.circle(s, col, (acx, H-300), 78, 2)
            pygame.draw.circle(s, (*col, 60), (acx, H-300), 90, 1)

    def _d_flashlight(self, s):
        if "double" in self.feats:
            if self.aim==self.dbl_tgt:
                cx  = (W//2-175) if self.aim==0 else (W//2+175)
                col = (195,175,90)
            elif self.aim==-1:
                cx=W//2; col=(175,155,75)
            else:
                cx  = (W//2-175) if self.aim==0 else (W//2+175)
                col = (40,50,130)
        else:
            cx=W//2; col=(200,178,92)

        cy = H//2 - 115
        r  = int(130+self.pulse*18)

        dark = pygame.Surface((W,H), pygame.SRCALPHA)
        dark.fill((0,0,0,162))
        for ri in range(r, 0, -4):
            a = int((1-ri/r)*172)
            pygame.draw.circle(dark, (0,0,0,max(0,162-a)), (cx,cy), ri)
        s.blit(dark, (0,0))

        lg = pygame.Surface((r*2,r*2), pygame.SRCALPHA)
        for ri in range(r, 0, -5):
            a = int((1-ri/r)*52)
            pygame.draw.circle(lg, (*col,a), (r,r), ri)
        s.blit(lg, (cx-r, cy-r))

    # ── HUD ───────────────────────────────────────────────────

    def _d_hud(self, s):
        # Нижняя панель
        draw_panel(s, (0, H-162, W, 162), C["panel"], None, 0)
        pygame.draw.line(s, C["border2"], (0, H-162), (W, H-162), 1)

        # Дистанция
        bx, by = 30, H-135
        dr = self.dist/100.0
        if dr>0.5: bc=C["green"]
        elif dr>0.25: bc=C["gold"]
        else:
            fl=int((math.sin(self.ct*9)+1)*0.5*220)
            bc=(fl,0,0)
        draw_bar(s, bx, by, 260, 16, self.dist, 100, bc,
                 label=self.T("hud_dist"))
        txt(s, f"{int(self.dist)}%", F["xxs"], C["text_dim"], bx+265, by)

        # Батарея
        if "battery" in self.feats:
            draw_bar(s, bx, by+38, 180, 10, self.battery, 100,
                     (int(18+180*(self.battery/100)),int(150*(self.battery/100)),0)
                     if self.battery>20 else (200,15,0),
                     label=self.T("hud_battery"))
            txt(s, f"{int(self.battery)}%", F["xxs"], C["text_dim"], bx+185, by+24)

        # Счётчики
        ix = W-295; iy = H-148
        cn = len(self.contra); nc = self.case["need_con"]
        cc = C["green"] if cn>=nc else C["text_dim"]
        txt(s, f"{self.T('hud_clues')}:  {cn}/{nc}", F["xs"], cc, ix, iy)
        txt(s, f"{self.T('hud_questions')}: {self.nq}/{len(self.case['dialogue'])}", F["xs"], C["text_dim"], ix, iy+22)
        # Название дела
        ctitle = self.TL(self.case["title"])
        txt(s, ctitle, F["xxs"], C["text_dark"], ix, iy+46)

        # Подсказки клавиш
        ky = H-66
        hints = [
            (f"[{key_name(self.keys.get('talk',pygame.K_e))}]", self.T("set_talk")[:10]),
            (f"[{key_name(self.keys.get('officer',pygame.K_q))}]", self.T("set_officer")[:10]),
            (f"[{key_name(self.keys.get('flashlight',pygame.K_f))}]↓", "Фонарь" if self.lang=="ru" else "Light"),
            (f"[{key_name(self.keys.get('notebook',pygame.K_TAB))}]", "Тетрадь" if self.lang=="ru" else "Notes"),
            (f"[{key_name(self.keys.get('pause',pygame.K_p))}]", "Пауза" if self.lang=="ru" else "Pause"),
        ]
        for i, (k,d) in enumerate(hints):
            ks = F["xxs"].render(k, True, C["gold2"])
            ds = F["xxs"].render(d, True, C["text_dark"])
            s.blit(ks, (30+i*220, ky))
            s.blit(ds, (30+i*220+F["xxs"].size(k)[0]+5, ky))

        # Статус
        if self.st_t > 0:
            a   = min(255, int(self.st_t*100))
            col = C["purple"] if self.inv_ctrl else C["warn"]
            ss  = F["sm"].render(self.st_msg, True, col)
            ss.set_alpha(a)
            s.blit(ss, (W//2-ss.get_width()//2, H-180))

        s.blit(VIG, (0,0))

    # ── Диалоговое окно ───────────────────────────────────────

    def _d_dialogue(self, s):
        bx, by = 30, H-385; bw, bh = W-60, 220
        draw_panel(s, (bx,by,bw,bh), (*C["panel"],230), C["accent2"], 6)
        # Шапка
        draw_panel(s, (bx,by,bw,32), C["accent2"], None, 6)
        txt(s, self.T("hud_suspect"), F["xs"], C["text"], bx+14, by+8)
        # Разделитель
        pygame.draw.line(s, C["accent2"], (bx+14,by+32),(bx+bw-14,by+32),1)
        # Вопрос
        txt(s, f"› {self.cur_q}", F["xxs"], C["text_dark"], bx+14, by+40)
        # Ответ
        disp = self.cur_txt[:self.cur_ch]
        draw_wrapped(s, disp, F["sm"], C["text"], bx+14, by+60, bw-28, 22)

        if self.txt_done:
            # Противоречие?
            ei = self.dlg_idx-1
            if 0 <= ei < len(self.case["dialogue"]):
                e = self.case["dialogue"][ei]
                if e["type"]=="con" and e["cid"] in self.contra:
                    pc  = int(135+self.pulse*80)
                    cs  = F["sm"].render(self.T("hud_contra_found"), True, (pc, pc//2, 0))
                    s.blit(cs, (W//2-cs.get_width()//2, by-30))
            ct = F["xxs"].render(self.T("hud_continue"), True, C["text_dim"])
            s.blit(ct, (bx+bw-ct.get_width()-14, by+bh-18))

    # ── Окно офицера ──────────────────────────────────────────

    def _d_officer_box(self, s):
        bx, by = 30, H-330; bw, bh = W-60, 165
        draw_panel(s, (bx,by,bw,bh), (*C["panel"],228), C["green2"], 6)
        draw_panel(s, (bx,by,bw,30), C["green2"], None, 6)
        txt(s, self.T("hud_officer"), F["xs"], C["text"], bx+14, by+7)
        pygame.draw.line(s, C["green2"], (bx+14,by+30),(bx+bw-14,by+30),1)
        disp = self.off_txt[:self.off_ch]
        draw_wrapped(s, disp, F["sm"], (148,215,148), bx+14, by+44, bw-28, 22)
        if self.off_done:
            ct = F["xxs"].render(self.T("hud_continue"), True, C["text_dim"])
            s.blit(ct, (bx+bw-ct.get_width()-14, by+bh-16))

    # ── Тетрадь ───────────────────────────────────────────────

    def _d_notebook(self, s):
        ov = pygame.Surface((W,H), pygame.SRCALPHA); ov.fill((0,0,0,205)); s.blit(ov,(0,0))
        nx,ny,nw,nh = 60,44,W-120,H-88
        draw_panel(s, (nx,ny,nw,nh), (28,25,20), (58,52,36), 6)
        # Линейки
        for yy in range(ny+54, ny+nh-14, 22):
            pygame.draw.line(s, (48,46,36), (nx+58,yy),(nx+nw-18,yy),1)
        # Красное поле
        pygame.draw.line(s, (72,24,24), (nx+56,ny+8),(nx+56,ny+nh-8),1)
        # Заголовок
        ntitle = f"{self.T('hud_notebook')}  —  {self.TL(self.case['title'])}"
        txt(s, ntitle, F["md"], (165,46,46), nx+nw//2, ny+10, center=True)
        pygame.draw.line(s, (95,36,36),(nx+58,ny+38),(nx+nw-18,ny+38),1)

        ey = ny+52
        if not self.notebook:
            txt(s, self.T("hud_no_entries"), F["sm"], (70,70,52), nx+nw//2, ey, center=True)
        else:
            for i, e in enumerate(self.notebook):
                if ey > ny+nh-54:
                    txt(s,f"...+{len(self.notebook)-i}", F["xxs"],(70,70,52), nx+72,ey); break
                num=F["xxs"].render(f"{i+1:02d}.", True,(90,70,52))
                s.blit(num,(nx+18,ey))
                qs=F["xxs"].render(f"В: {e['q']}", True,(110,100,68))
                s.blit(qs,(nx+60,ey)); ey+=16
                ey=draw_wrapped(s,f"О: {e['a']}",F["xxs"],(170,165,130),nx+60,ey,nw-80,16)
                if e["type"]=="con" and e["cid"] in self.contra:
                    cs=F["xxs"].render(self.T("hud_contra"),True,(190,90,0))
                    s.blit(cs,(nx+nw-165,ey-16))
                ey+=6

        pygame.draw.line(s,(58,52,36),(nx+58,ny+nh-42),(nx+nw-18,ny+nh-42),1)
        summ = f"{self.T('hud_clues')}: {len(self.contra)}/{self.case['need_con']}  ·  {self.T('hud_questions')}: {self.nq}/{len(self.case['dialogue'])}"
        txt(s,summ,F["xs"],(140,120,70),nx+nw//2,ny+nh-35,center=True)
        cl=F["xxs"].render(f"[ {key_name(self.keys.get('notebook',pygame.K_TAB))} ] — "+("закрыть" if self.lang=="ru" else "close"),True,(60,60,50))
        s.blit(cl,(nx+nw-cl.get_width()-16,ny+nh-16))

    # ── Помехи ────────────────────────────────────────────────

    def _d_interf(self, s):
        for _ in range(random.randint(2,5)):
            gy=random.randint(0,H); gh=random.randint(2,12); gx=random.randint(-50,50)
            gl=pygame.Surface((W,gh),pygame.SRCALPHA); v=random.randint(15,70)
            gl.fill((v,v//2,v//3,110)); s.blit(gl,(gx,gy))
        if self.inv_ctrl:
            a=int(90+self.pulse*95)
            cs=F["sm"].render(self.T("hud_inv_ctrl"),True,C["purple"])
            cs.set_alpha(a); s.blit(cs,(W//2-cs.get_width()//2,72))

    # ── Пауза ─────────────────────────────────────────────────

    def _d_pause(self, s):
        ov=pygame.Surface((W,H),pygame.SRCALPHA); ov.fill((0,0,0,175)); s.blit(ov,(0,0))
        # Панель
        pw,ph=380,320; px,py=W//2-pw//2, H//2-ph//2-20
        draw_panel(s,(px,py,pw,ph),C["panel"],C["border2"],8)
        # Красная полоса сверху
        draw_panel(s,(px,py,pw,38),C["accent2"],None,8)
        ptitle=F["md"].render(self.T("pause_title"),True,C["text"])
        s.blit(ptitle,(px+pw//2-ptitle.get_width()//2, py+9))

        for i, btn in enumerate(self.pause_btns):
            btn.draw(s)

        # Сохранено
        if self.pause_saved_t > 0:
            a=min(255,int(self.pause_saved_t*120))
            saved_s=F["sm"].render(self.T("pause_saved"),True,C["green"])
            saved_s.set_alpha(a)
            s.blit(saved_s,(W//2-saved_s.get_width()//2,py+ph+14))

        # Подсказка ESC
        esc=F["xxs"].render(("ESC — продолжить" if self.lang=="ru" else "ESC — resume"),True,C["text_dark"])
        s.blit(esc,(W//2-esc.get_width()//2, py+ph+50))

    # ── Смерть ────────────────────────────────────────────────

    def _d_death(self, s):
        self.death_a=min(255,self.death_a+3)
        ov=pygame.Surface((W,H)); ov.fill(C["blood"]); ov.set_alpha(self.death_a); s.blit(ov,(0,0))
        if self.death_a>135:
            af=(self.death_a-135)/120.0
            title_str=self.T("end_death")
            if self.glitch_on: title_str=glitch(title_str,0.28)
            t1=F["xl"].render(title_str,True,(0,0,0))
            t1.set_alpha(int(af*255))
            s.blit(t1,(W//2-t1.get_width()//2, H//2-95))
            t2=F["md"].render(self.T("end_death_sub"),True,(50,0,0))
            t2.set_alpha(int(af*200))
            s.blit(t2,(W//2-t2.get_width()//2, H//2+22))
            if self.death_a>215:
                for i,(lt,lc) in enumerate([(self.T("end_restart"),(70,15,15)),
                                             (self.T("end_menu"),(50,12,12))]):
                    bs=F["sm"].render(lt,True,lc)
                    s.blit(bs,(W//2-bs.get_width()//2, H//2+100+i*28))

    # ── Результат ─────────────────────────────────────────────

    def _d_result(self, s, win):
        bg=(4,10,4) if win else (9,4,4)
        s.fill(bg)
        bc=C["green"] if win else C["accent"]
        draw_panel(s,(55,55,W-110,H-110),C["panel"],bc,6)
        draw_panel(s,(55,55,W-110,52),C["panel2"] if win else C["accent2"],None,6)

        ttl=self.T("end_win") if win else self.T("end_fail")
        txt(s,ttl,F["lg"],bc,W//2,68,center=True)
        sub=self.TL(self.case["subtitle"])
        txt(s,sub,F["xs"],C["text_dim"],W//2,118,center=True)
        pygame.draw.line(s,bc,(100,145),(W-100,145),1)

        y=168
        if self.contra:
            txt(s,self.T("end_clues_found"),F["sm"],C["gold"],W//2,y,center=True); y+=28
            for cid in sorted(self.contra):
                desc=self.TL(self.case["contradictions"].get(cid,{"ru":"","en":""}))
                ds=F["xs"].render(f"  ✓  {desc}",True,(130,130,90))
                s.blit(ds,(W//2-ds.get_width()//2,y)); y+=20

        y+=14
        for line in [
            f"{self.T('hud_clues')}: {len(self.contra)} / {self.case['need_con']}",
            f"{self.T('hud_questions')}: {self.nq} / {len(self.case['dialogue'])}",
            f"{self.T('menu_cases')}: {self.completed} / 5",
        ]:
            ls=F["sm"].render(line,True,C["text"])
            s.blit(ls,(W//2-ls.get_width()//2,y)); y+=26

        pygame.draw.line(s,bc,(100,H-168),(W-100,H-168),1)
        btns=[]
        if win: btns.append((self.T("end_next"),bc))
        btns+=[(self.T("end_restart"),bc),(self.T("end_menu"),C["text_dim"])]
        for i,(lt,lc) in enumerate(btns):
            bs=F["sm"].render(lt,True,lc)
            s.blit(bs,(W//2-bs.get_width()//2,H-152+i*28))
        s.blit(VIG,(0,0))

    # ── Между делами ──────────────────────────────────────────

    def _d_between(self, s):
        for y in range(H):
            p=y/H; r=int(3+p*6); g=int(5+p*4); b=int(3+p*8)
            pygame.draw.line(s,(r,g,b),(0,y),(W,y))

        draw_panel(s,(W//2-360,70,720,H-100),C["panel"],C["border2"],8)
        draw_panel(s,(W//2-360,70,720,52),C["green2"],None,8)

        txt(s,self.T("between_next"),F["md"],C["green"],W//2,82,center=True)
        txt(s,self.TL(self.case["title"]),F["lg"],C["text"],W//2,138,center=True)
        pygame.draw.line(s,C["border2"],(W//2-320,192),(W//2+320,192),1)
        txt(s,self.TL(self.case["subtitle"]),F["sm"],C["text_dim"],W//2,205,center=True)

        prev_feats = CASES[self.ci-1]["features"] if self.ci>0 else []
        new_feats  = [f for f in self.case["features"] if f not in prev_feats]
        if new_feats:
            txt(s,self.T("between_new"),F["sm"],C["gold"],W//2-300,252)
            for i,f in enumerate(new_feats):
                fn=FEAT_NAMES.get(f,{}).get(self.lang,f)
                fs=F["sm"].render(fn,True,(195,155,55))
                s.blit(fs,(W//2-300,282+i*30))

        # Уровень угрозы
        spd=self.case["approach"]
        draw_bar(s,W//2-150,H-185,300,14,spd,7.0,C["accent"],label=self.T("between_speed"))

        pc=int(145+self.pulse*75)
        es=F["md"].render(self.T("between_start"),True,(pc,pc//3,pc//3))
        s.blit(es,(W//2-es.get_width()//2,H-145))
        ms=F["sm"].render(self.T("between_menu"),True,C["text_dark"])
        s.blit(ms,(W//2-ms.get_width()//2,H-105))
        s.blit(VIG,(0,0))

    # ── Финальные титры ───────────────────────────────────────

    def _d_credits(self, s):
        for y in range(H):
            p=y/H; r=int(2+p*3); g=int(2+p*2); b=int(3+p*4)
            pygame.draw.line(s,(r,g,b),(0,y),(W,y))
        draw_panel(s,(W//2-340,55,680,H-80),C["panel"],C["gold2"],8)

        gt=self.T("credits_title")
        if self.glitch_on: gt=glitch(gt,0.07)
        txt(s,gt,F["lg"],C["gold"],W//2,75,center=True)
        pygame.draw.line(s,C["gold2"],(W//2-300,122),(W//2+300,122),1)

        lines_ru=["Пять допросов. Пять лжецов.","Пять раз вы смотрели в темноту.",
                  "","Дело закрыто.","Следователь отчитался.",
                  "","Но тьма в той комнате никуда не ушла.","Она просто ждёт следующего."]
        lines_en=["Five interrogations. Five liars.","Five times you stared into the dark.",
                  "","Case closed.","The investigator has reported.",
                  "","But the darkness in that room never left.","It is simply waiting for the next one."]
        lines=lines_ru if self.lang=="ru" else lines_en
        for i,line in enumerate(lines):
            col=(145,135,85) if line else (0,0,0)
            ls=F["md"].render(line,True,col)
            s.blit(ls,(W//2-ls.get_width()//2,155+i*40))

        pc=int(120+self.pulse*55)
        es=F["sm"].render(self.T("credits_esc"),True,(pc,pc//2,0))
        s.blit(es,(W//2-es.get_width()//2,H-88))
        s.blit(VIG,(0,0))


# ══════════════════════════════════════════════════════════════
#  ГЛАВНЫЙ ЦИКЛ
# ══════════════════════════════════════════════════════════════

def main():
    game = Game()
    fl_key = game.keys.get("flashlight", pygame.K_f)

    while True:
        dt = min(clock.tick(60)/1000.0, 0.05)

        events = pygame.event.get()
        mouse_pos   = pygame.mouse.get_pos()
        mouse_click = False

        for ev in events:
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button==1:
                mouse_click = True

        # Обновляем fl_key из настроек (может смениться при rebind)
        fl_key = game.keys.get("flashlight", pygame.K_f)

        # Фонарь — keydown/keyup
        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == fl_key:
                game._fl_down()
            if ev.type == pygame.KEYUP and ev.key == fl_key:
                game._fl_up()

        game.update(dt, events, mouse_pos, mouse_click)

        # Обновляем fl_key после update (rebind)
        fl_key = game.keys.get("flashlight", pygame.K_f)

        # E_WIN — обновляем прогресс
        if game.state == GS.E_WIN:
            game.completed = max(game.completed, game.ci+1)
            write_saves(game.saves, game.settings, game.completed)

        game.draw()


if __name__ == "__main__":
    main()
