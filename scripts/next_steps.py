"""Localized transitions from a worked example to a real product."""
from languages import NAMES

# Never use page state, URL parameters, user identifiers or individual answers.
REFERRAL_TARGETS = frozenset({
    "https://duetnest.com/demo/expenses",
    "https://www.voltyshare.com/",
    "https://aveliva.com/",
    "https://balnceo.com/home-game-tracker",
    "https://160418.com/postcard-bay",
})


def destination(url):
    if url in REFERRAL_TARGETS:
        return url + "?utm_source=160418_guide&utm_medium=referral"
    return url


def versions(text):
    return dict(zip(NAMES, text.strip().splitlines(), strict=True))


LABELS = versions("""
What to try next|Copy example link|Link copied|Copy this link manually|Opens the original example without your changes.|The link identifies this guide as the source.
Що спробувати далі|Скопіювати посилання на приклад|Посилання скопійовано|Скопіюйте посилання вручну|Відкриється початковий приклад без ваших змін.|У посиланні вказано, що ви перейшли з довідника.
Następny krok|Kopiuj link do przykładu|Link skopiowany|Skopiuj link ręcznie|Otworzy się pierwotny przykład bez Twoich zmian.|Link wskazuje ten przewodnik jako źródło.
Nächster Schritt|Beispiellink kopieren|Link kopiert|Link manuell kopieren|Der Link öffnet das ursprüngliche Beispiel ohne Ihre Änderungen.|Der Link nennt diesen Leitfaden als Quelle.
Qué probar a continuación|Copiar enlace al ejemplo|Enlace copiado|Copia el enlace manualmente|Se abre el ejemplo original sin tus cambios.|El enlace indica que vienes de esta guía.
""")

NEXT = {
    "duetnest": versions("""
Try the five sample expenses in DuetNest. Can both adults explain why a total of $510 leaves just $15 to settle? Start with one agreed expense in a free family space if you want a record next month.
Відкрийте п’ять умовних витрат у DuetNest. Чи можуть обоє батьків пояснити, чому з 510 доларів витрат залишилося повернути лише 15? Щоб мати запис і наступного місяця, почніть з однієї узгодженої витрати у безплатному сімейному просторі.
Sprawdź pięć przykładowych wydatków w DuetNest. Czy oboje rodzice potrafią wyjaśnić, dlaczego przy wydatkach 510 USD do zwrotu zostaje tylko 15 USD? Aby zachować zapis na kolejny miesiąc, dodaj jeden uzgodniony wydatek w bezpłatnej przestrzeni rodzinnej.
Prüfen Sie die fünf Beispielausgaben in DuetNest. Können beide Eltern erklären, warum bei 510 US-Dollar nur 15 auszugleichen sind? Wenn Sie die Aufstellung nächsten Monat noch brauchen, erfassen Sie eine vereinbarte Ausgabe im kostenlosen Familienbereich.
Prueba los cinco gastos del ejemplo de DuetNest. ¿Podéis explicar los dos por qué de 510 dólares solo quedan 15 por devolver? Para conservar el registro el mes que viene, empieza con un gasto acordado en el espacio familiar gratuito.
"""),
    "calendar": versions("""
Compare the next two pickups in the shared calendar. Check the time and who will pick up the child. Recreate one exception in DuetNest and check that the following week stays as agreed.
У спільному календарі звірте дві найближчі зустрічі, час і хто забирає дитину. Внесіть у DuetNest один виняток і перевірте, чи наступний тиждень відповідає домовленості.
Sprawdź w kalendarzu dwa najbliższe odbiory, godzinę i osobę odbierającą dziecko. Wprowadź jeden wyjątek w DuetNest i upewnij się, że kolejny tydzień zgadza się z ustaleniami.
Prüfen Sie im gemeinsamen Kalender die nächsten beiden Abholzeiten und wer das Kind abholt. Tragen Sie eine Ausnahme in DuetNest ein und kontrollieren Sie, ob die Folgewoche wie vereinbart bleibt.
Comprobad quién recoge al menor y a qué hora en las dos próximas recogidas. Registrad una excepción en DuetNest y revisad que la semana siguiente siga como habíais acordado.
"""),
    "balnceo": versions("""
For adults keeping group records, compare each closing entry with the original before finalizing the room. Check the participant limit first. A shared room is useful when several people need to check the same figures.
Якщо ви ведете облік для групи повнолітніх, до закриття кімнати звірте кожен запис із оригіналом. Спершу перевірте ліміт учасників. Спільна кімната зручна, коли кільком людям потрібно перевірити одні й ті самі числа.
Jeśli prowadzisz rejestr dla grupy dorosłych, przed zamknięciem pokoju porównaj każdy wpis z oryginałem. Najpierw sprawdź limit osób. Wspólny pokój przydaje się, gdy kilka osób sprawdza te same kwoty.
Wer für eine Gruppe Erwachsener Buch führt, kann vor dem Abschluss jeden Eintrag mit dem Original vergleichen. Prüfen Sie zuerst das Teilnehmerlimit. Ein gemeinsamer Raum hilft, wenn mehrere Personen dieselben Zahlen kontrollieren möchten.
Para llevar el registro de un grupo de adultos, compara cada apunte con el original antes de cerrar la sala. Comprueba primero el límite de participantes. Una sala compartida es útil cuando varias personas deben revisar las mismas cifras.
"""),
    "voltyshare": versions("""
Check the connector, power and time window at two nearby locations. Keep a backup until the host confirms access. A map listing alone does not reserve a space.
Перевірте роз’єм, потужність і час доступу у двох найближчих місцях. Тримайте запасний варіант, доки власник не підтвердить доступ. Позначка на мапі не бронює місце.
Porównaj złącze, moc i godziny dostępu w dwóch pobliskich miejscach. Zachowaj plan zapasowy do potwierdzenia przez gospodarza. Punkt na mapie nie oznacza rezerwacji.
Vergleichen Sie Anschluss, Leistung und Zeitfenster an zwei Standorten in der Nähe. Behalten Sie eine Alternative, bis der Anbieter zusagt. Ein Karteneintrag ist keine Reservierung.
Compara el conector, la potencia y el horario de dos puntos cercanos. Conserva una alternativa hasta que el anfitrión confirme el acceso. Un punto en el mapa no reserva la plaza.
"""),
    "aveliva": versions("""
Set up one service with time for cleanup. Open your booking link as a client and check that the last appointment really fits. Share the link with regular clients once the times match.
Налаштуйте одну послугу з часом на прибирання. Відкрийте своє посилання очима клієнта й перевірте, чи встигаєте завершити останній візит. Якщо години збігаються, дайте посилання постійним клієнтам.
Ustaw jedną usługę z czasem na sprzątanie. Otwórz link do rezerwacji jako klient i sprawdź, czy ostatnia wizyta zmieści się w grafiku. Jeśli godziny się zgadzają, udostępnij link stałym klientom.
Planen Sie eine Leistung mit Zeit zum Aufräumen ein. Öffnen Sie den Buchungslink aus Kundensicht und prüfen Sie, ob der letzte Termin noch passt. Stimmen die Zeiten, geben Sie den Link an Ihre Stammkundschaft weiter.
Configura un servicio con tiempo para limpiar. Abre el enlace de reservas como cliente y comprueba que la última cita termina a tiempo. Cuando cuadren los horarios, comparte el enlace con tus clientes habituales.
"""),
    "postcard-bay": versions("""
Try an opening level of Postcard Bay. When you have two moves, look for the one that uncovers another card. See whether you enjoy the short rounds before considering the full game.
Спробуйте перший рівень Postcard Bay. Коли є два варіанти ходу, шукайте той, що відкриває ще одну карту. Оцініть, чи подобаються вам короткі партії, перш ніж купувати повну гру.
Spróbuj pierwszego poziomu Postcard Bay. Jeśli masz dwa ruchy, poszukaj tego, który odsłania kolejną kartę. Zanim kupisz pełną grę, sprawdź, czy lubisz takie krótkie rundy.
Probieren Sie ein erstes Level in Postcard Bay. Achten Sie bei zwei möglichen Zügen darauf, welcher eine weitere Karte aufdeckt. Testen Sie die kurzen Runden vor einem möglichen Kauf.
Prueba un primer nivel de Postcard Bay. Si tienes dos jugadas posibles, fíjate en cuál descubre otra carta. Comprueba si disfrutas de las partidas cortas antes de comprar el juego completo.
"""),
    "mydoktor": versions("""
Explore the fictional reports without an account. Find one item with missing context and check the sample brief. Keep your own records private. The demo does not send a request to a clinician.
Перегляньте вигадані звіти без акаунта. Знайдіть один пункт, якому бракує контексту, і звірте його зі зразком опису. Власні документи тримайте приватними. Демоверсія не надсилає запиту лікарю.
Przejrzyj fikcyjne raporty bez konta. Znajdź jedną pozycję, której brakuje kontekstu, i sprawdź podsumowanie. Zachowaj swoje dokumenty dla siebie. Demo nie wysyła prośby do lekarza.
Sehen Sie sich die fiktiven Berichte ohne Konto an. Suchen Sie eine Angabe, bei der Kontext fehlt, und prüfen Sie die Beispielnotiz. Bewahren Sie eigene Unterlagen privat auf. Die Demo kontaktiert keine Praxis.
Explora los informes ficticios sin cuenta. Busca un dato al que le falte contexto y comprueba el resumen de ejemplo. Mantén tus documentos en privado. La demo no envía una solicitud a un médico.
"""),
}
