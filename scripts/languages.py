"""Localized labels shared by static web pages and Markdown."""
import json
from copy import deepcopy
from pathlib import Path
from content import BASE, products

NAMES = dict(en="English", uk="Українська", pl="Polski", de="Deutsch", es="Español")
TEXT = {k: {} for k in NAMES}
for line in """home|Product guide|Довідник продуктів|Przewodnik po produktach|Produktübersicht|Guía de productos
skip|Skip to content|До змісту|Przejdź do treści|Zum Inhalt|Ir al contenido
studio|First-party guide by|Довідник від|Przewodnik firmy|Leitfaden von|Guía de
date|Reviewed|Перевірено|Sprawdzono|Geprüft|Revisado
example|Example|Приклад|Przykład|Beispiel|Ejemplo
fiction|Fictional examples|Вигадані приклади|Przykłady fikcyjne|Fiktive Beispiele|Ejemplos ficticios
sitemap|Sitemap|Карта сайту|Mapa witryny|Seitenübersicht|Mapa del sitio
count|Six products / 48 questions|Шість продуктів / 48 запитань|Sześć produktów / 48 pytań|Sechs Produkte / 48 Fragen|Seis productos / 48 preguntas
lead|Find the right tool for a task, check its limits and work through a real-world example.|Оберіть сервіс для своєї задачі, дізнайтеся про обмеження та перевірте розрахунки на прикладах.|Wybierz narzędzie, poznaj jego ograniczenia i sprawdź na przykładzie, jak działa.|Finden Sie das passende Werkzeug, prüfen Sie seine Grenzen und rechnen Sie ein Beispiel durch.|Elige una herramienta, comprueba sus límites y aprende a usarla con ejemplos prácticos.
examples|Worked examples|Практичні приклади|Przykłady krok po kroku|Praxisbeispiele|Ejemplos prácticos
explore|Explore six worked examples|Переглянути шість прикладів|Zobacz sześć przykładów|Sechs Beispiele ansehen|Ver seis ejemplos
cost|$510 in costs.|Витрати 510 доларів.|Wydatki 510 USD.|510 USD ausgegeben.|510 USD de gastos.
settle|Just $15 to settle.|Повернути лише 15.|Do zwrotu tylko 15.|Nur 15 USD offen.|Solo quedan 15 por devolver.
split|Check the split|Перевірити розподіл|Sprawdź podział|Aufteilung prüfen|Comprobar el reparto
note|Check availability, pricing and supported app languages in your region before buying.|Перед покупкою перевірте доступність, ціну й мови самого застосунку у вашому регіоні.|Przed zakupem sprawdź dostępność, cenę i języki aplikacji w swoim regionie.|Prüfen Sie vor dem Kauf Verfügbarkeit, Preis und Sprachen der App in Ihrer Region.|Antes de comprar, comprueba disponibilidad, precio e idiomas de la aplicación en tu región.
all|All products|Усі продукти|Wszystkie produkty|Alle Produkte|Todos los productos
toc|On this page|На цій сторінці|Na tej stronie|Auf dieser Seite|En esta página
fit|When it fits|Кому підходить|Dla kogo|Für wen eignet sich das?|Para quién es útil
how|How it works|Як це працює|Jak to działa|So funktioniert es|Cómo funciona
check|Check first|Зверніть увагу|Sprawdź najpierw|Gut zu wissen|Antes de empezar
q|Question|Запитання|Pytanie|Frage|Pregunta
top|Back to top|На початок|Na początek|Nach oben|Volver al inicio
link|Link to answer|Посилання на відповідь|Link do odpowiedzi|Link zur Antwort|Enlace a la respuesta
reset|Reset example|Відновити приклад|Przywróć przykład|Beispiel zurücksetzen|Restablecer el ejemplo
local|This calculator keeps inputs in this tab. The page does not send or save them.|Ця сторінка обчислює результат у браузері, не надсилає та не зберігає введені дані.|Obliczenia odbywają się w przeglądarce. Strona nie wysyła ani nie zapisuje danych.|Die Berechnung erfolgt im Browser. Die Seite speichert und versendet keine Eingaben.|El cálculo se hace en el navegador. La página no envía ni guarda los datos.
read|Full guide|Повний опис|Pełny opis|Zum Leitfaden|Guía completa
scope|First-party product information. Examples use fictional data.|Відомості від розробника. Дані у прикладах вигадані.|Informacje od twórcy. Przykłady zawierają fikcyjne dane.|Angaben des Anbieters. Die Beispiele enthalten fiktive Daten.|Información del desarrollador. Los ejemplos usan datos ficticios.
catalog|Product catalog|Каталог продуктів|Katalog produktów|Produktkatalog|Catálogo de productos""".splitlines():
    key, *strings = line.split("|")
    for code, value in zip(NAMES, strings, strict=True):
        TEXT[code][key] = value


def file_for(lang, slug):
    if slug == "examples" and lang == "uk":
        return "uk.html"  # Retain pre-localization permalinks.
    return ("" if lang == "en" else lang + "-") + slug + ".html"


def public(lang, slug):
    file = file_for(lang, slug)
    return BASE if file == "index.html" else BASE + file


def catalog(lang):
    return "catalog" + ("" if lang == "en" else "-" + lang) + ".json"


def localized(lang):
    entries = deepcopy(products)
    if lang == "en":
        return entries
    local = json.loads(Path(__file__).with_name(lang + ".json").read_text(encoding="utf-8"))
    for p in entries:
        slug = p["slug"]
        copy = local[slug]
        for field in ("category", "topic", "summary", "access", "good_fit", "alternative", "steps"):
            p[field] = copy[field]
        p["url"] = public(lang, slug)
        for key, source in p["sources"].items():
            source["title"] = copy["sources"][key]
        for q in p["questions"]:
            q["question"], q["answer"], q["example"], q["limit"] = copy["questions"][q["id"]]
            q["url"] = p["url"] + "#" + q["id"]
    return entries

TOOL_COPY = {
    "uk": [
        "Розділити порівну|Суми в доларах США до двох знаків після коми, без попередніх відшкодувань.|Сплатила перша особа ($)|Сплатила друга особа ($)",
        "Поділити за відсотками|Одна пропорція, без попередніх відшкодувань. Першу частку округлюємо до цента, пів цента вгору, решта припадає на другу особу.|Сплатила перша особа ($)|Сплатила друга особа ($)|Частка першої особи (%)",
        "Звірити підсумки|Використовуйте однакові одиниці. Виключіть попередні виходи з кінцевої суми.|Усього внесено|Попередні виходи|Кінцеві залишки",
        "Розрахунок енергії|За сталої потужності. У батареї може накопичитися менше.|Потужність (кВт)|Тривалість (хв)",
        "Перевірити проміжок|Вкажіть цілі хвилини. Врахуйте прибирання.|Вільний час (хв)|Послуга (хв)|Додатковий час (хв)"],
    "pl": [
        "Podział po równo|USD do dwóch miejsc po przecinku, bez wcześniejszych zwrotów.|Wpłata pierwszej osoby ($)|Wpłata drugiej osoby ($)",
        "Podział procentowy|Jedna proporcja, bez wcześniejszych zwrotów. Pierwszy udział zaokrąglamy do centa, pół centa w górę. Reszta przypada drugiej osobie.|Wpłata pierwszej osoby ($)|Wpłata drugiej osoby ($)|Pierwszy udział (%)",
        "Sprawdź sumy|Użyj tych samych jednostek. Pomiń wcześniejsze wyjścia w stanie końcowym.|Suma wpłat|Wcześniejsze wyjścia|Stany końcowe",
        "Oblicz energię|Przy stałej mocy. Akumulator może zgromadzić mniej.|Moc (kW)|Czas (min)",
        "Sprawdź odstęp|Podaj pełne minuty. Uwzględnij sprzątanie.|Wolny czas (min)|Usługa (min)|Dodatkowy czas (min)"],
    "de": [
        "Gleichmäßig aufteilen|USD mit bis zu zwei Nachkommastellen, ohne frühere Erstattungen.|Erste Zahlung ($)|Zweite Zahlung ($)",
        "Nach Prozent aufteilen|Ein gemeinsamer Schlüssel ohne frühere Erstattungen. Der erste Anteil wird auf Cent gerundet, ein halber Cent aufwärts. Der Rest entfällt auf die zweite Person.|Erste Zahlung ($)|Zweite Zahlung ($)|Erster Anteil (%)",
        "Endstände prüfen|Gleiche Einheiten verwenden. Frühere Abgänge nicht erneut mitzählen.|Alle Eingänge|Frühere Abgänge|Endstände",
        "Ladeenergie berechnen|Bei konstanter Leistung. Die Batterie kann weniger speichern.|Leistung (kW)|Dauer (Min.)",
        "Zeitfenster prüfen|Ganze Minuten eingeben. Reinigung einplanen.|Freie Zeit (Min.)|Leistung (Min.)|Zusatzzeit (Min.)"],
    "es": [
        "Repartir a partes iguales|USD con hasta dos decimales, sin reembolsos anteriores.|Pago de la primera persona ($)|Pago de la segunda persona ($)",
        "Repartir por porcentajes|Una sola proporción sin devoluciones previas. La primera cuota se redondea al céntimo, hacia arriba si hay medio céntimo. El resto corresponde a la segunda persona.|Pago de la primera persona ($)|Pago de la segunda persona ($)|Primera cuota (%)",
        "Comprobar totales|Usa las mismas unidades. Excluye las salidas previas del recuento final.|Total de entradas|Salidas previas|Saldos finales",
        "Calcular la energía|Con potencia constante. La batería puede almacenar menos.|Potencia (kW)|Duración (min)",
        "Comprobar el hueco|Usa minutos enteros. Incluye la limpieza.|Tiempo libre (min)|Servicio (min)|Margen extra (min)"]
}
