"""Parallel worked examples. Ukrainian rows also hold the shared section and source keys."""

UK = {
    "duetnest": ("Як розділити витрати на дитину між двома домівками",
        "Домовилися про частки 60/40. Перший із батьків витратив 900 грн на гурток, другий заплатив 1 600 грн за спорядження. Загалом вийшло 2 500 грн. Частка першого становить 1 500 грн, тож він має повернути другому 600 грн.",
        "У DuetNest перевірте частку для кожної покупки та звірте історію відшкодувань. Якщо за гурток домовилися платити порівну, а за спорядження 60/40, частка першого вже 1 410 грн. Тоді повернути треба 510 грн. Сам переказ відбувається окремо.",
        "Розрахунок 60/40", "sixty-forty", "guide", "Облік витрат"),
    "aveliva": ("Онлайн-запис до барбера за посиланням",
        "Клієнт хоче стрижку й догляд за бородою. На сторінці майстра в Aveliva варто спочатку обрати потрібну послугу, а потім перевірити час. Вільного місця для однієї стрижки може не вистачити на обидві процедури.",
        "Майстру варто порахувати весь проміжок. Від 16:10 до 17:00 є 50 хвилин. Якщо послуга триває 45 хвилин, а підготовка місця ще 10, бракує п’яти. Публікуйте посилання на запис, а не знімок календаря з телефонами клієнтів.",
        "Перевірка тривалості", "fit", "directory", "Знайти майстра"),
    "voltyshare": ("Карта зарядних станцій для електромобілів і час заряджання",
        "На карті VoltyShare є точка на 7 кВт. Стоянка дозволена з 12:30 до 14:00. За сталої потужності за півтори години можна отримати на вході 10,5 кВт·год. Фактично батарея може отримати менше.",
        "Перевірте роз’єм, години роботи й умови паркування. Для приватної точки дочекайтеся підтвердження власника. Позначка на карті не гарантує вільного місця. Приватну адресу та код доступу зберігайте лише для свого візиту.",
        "Розрахунок енергії", "power", "map", "Відкрити карту"),
    "balnceo": ("Як звірити підсумки приватної покерної сесії",
        "У Balnceo організатор звіряє підтверджені записи. Якщо загальна сума внесених одиниць 500, а учасники, які пішли раніше, забрали 120, наприкінці має залишитися 380. Якщо нарахували 375, перевірте різницю у п’ять одиниць.",
        "Перевірте, чи кожен запис враховано один раз. Використовуйте однакові одиниці. Сервіс призначений для обліку повнолітніми користувачами. Він не приймає ставок і не переказує кошти.",
        "Звірка підсумків", "close", "host", "Опис обліку групи"),
    "postcard-bay": ("Пасьянс «Три піки» без інтернету й реклами",
        "На верхній карті сімка. Можна взяти відкриту шістку або вісімку будь-якої масті. Після шістки шукайте п’ятірку або сімку. У Postcard Bay немає таймера, тож можна спокійно перевірити обидва варіанти.",
        "Перед дорогою відкрийте потрібний розділ на своєму пристрої. Завантажені рівні працюють офлайн. Перші 30 рівнів безплатні, а для купівлі чи відновлення повного доступу потрібен інтернет.",
        "Правила гри", "rules", "play", "Спробувати хід"),
    "mydoktor": ("Як підготувати короткий опис до розмови з лікарем",
        "Для власної нотатки підійдуть три заголовки. «Коли помітив», «Що змінилося», «Що хочу уточнити». Якщо точну дату не пам’ятаєте, позначте її як приблизну.",
        "MyDoktor.ai описує закриту бету для чоловіків на iPhone через TestFlight. Перед передачею лікарю користувач переглядає опис і сам вирішує, чи надіслати його. Не залишайте медичних даних у публічних коментарях. Такий опис не замінює консультації чи екстреної допомоги.",
        "Підготовка опису", "timeline", "web", "Умови бета-тестування")
}

EN = {
    "duetnest": ("Splitting child expenses between two homes",
        "Two parents agree to split costs 60/40. The first pays 900 Ukrainian hryvnias for a class. The second spends 1,600 on equipment. Of the 2,500 total, the first parent’s share is 1,500. After subtracting the 900 already paid, the first parent owes the second 600.",
        "Check each expense in DuetNest before settling up. If the class is split equally and only the equipment is split 60/40, the first parent’s share drops to 450 plus 960, or 1,410. The reimbursement falls to 510. Check repayment history and make any transfer separately.",
        "Try the 60/40 calculator", "Expense tracking"),
    "aveliva": ("Booking a barber appointment through a link",
        "A client wants a haircut and a beard trim. On the barber’s Aveliva page, choose the service before picking a time. A slot for a haircut alone may be too short for both.",
        "The barber has 50 minutes between 16:10 and 17:00. A 45-minute service with ten minutes of preparation runs five minutes over. Share the public booking link and keep calendar screenshots containing client phone numbers private.",
        "Check an appointment gap", "Find a provider · Ukrainian"),
    "voltyshare": ("Reading an EV charging map and estimating charging time",
        "VoltyShare shows a 7 kW charging point. Parking is allowed from 12:30 to 14:00. At constant power the 90-minute stop would supply 10.5 kWh of input energy. The battery may receive less.",
        "Check the connector, opening hours and parking terms. For a private point, wait for the host to confirm. A map pin cannot guarantee a space. Keep private addresses and access codes to yourself.",
        "Estimate input energy", "Open the map"),
    "balnceo": ("Reconciling private poker session records",
        "A Balnceo host reviews approved entries totaling 500 units. Earlier departures account for 120, leaving 380 to reconcile. If the closing count is 375, investigate the five-unit difference.",
        "Use the same units throughout and count each entry once. Balnceo is a record-keeping tool for adults. It does not accept wagers or transfer money.",
        "Check the closing totals", "Group records"),
    "postcard-bay": ("Playing TriPeaks solitaire offline without ads",
        "The top card is a seven. Play a face-up six or eight of any suit. After a six, look for a five or a seven. Postcard Bay has no timer, so you can consider both paths.",
        "Before travelling, open the chapter on the device you plan to take. Downloaded levels work offline. The first 30 levels are free. Buying or restoring full access requires an internet connection.",
        "Learn the rules", "Try a move"),
    "mydoktor": ("Preparing a short summary for a doctor visit",
        "Use three headings for a private note. ‘When I first noticed it’, ‘What changed’ and ‘What I want to ask’. If you are unsure of a date, mark it as approximate.",
        "MyDoktor.ai describes a controlled beta for men on iPhone through TestFlight. You review the brief and decide whether to share it with a clinician. Keep medical details out of public comments. A brief cannot replace a consultation or emergency care.",
        "Prepare a timeline", "Beta conditions")
}

# Each pair supplements the local product question with a worked case.
CASES = {
    "pl": [
        ("Jak podzielić koszty dziecka między dwa domy", "Jedna osoba płaci 900 hrywien za zajęcia, druga 1600 za sprzęt. Przy podziale 60/40 pierwsza pokrywa 1500 z 2500, więc oddaje drugiej 600.", "Jeśli zajęcia rozliczacie po połowie, a sprzęt w proporcji 60/40, pierwszy udział wynosi 450 plus 960, czyli 1410. Do zwrotu pozostaje 510. Sprawdź historię zwrotów i wykonaj przelew osobno."),
        ("Rezerwacja u barbera przez link", "Klient chce zamówić strzyżenie i pielęgnację brody. Najpierw wybiera odpowiednią usługę, potem sprawdza terminy. Okienko na samo strzyżenie może być za krótkie.", "Między 16:10 a 17:00 jest 50 minut. Na 45 minut usługi i 10 przygotowania brakuje pięciu. Udostępnij link do zapisów bez danych klientów."),
        ("Mapa ładowarek i czas ładowania", "Postój od 12:30 do 14:00 przy stałej mocy 7 kW oznacza 10,5 kWh energii na wejściu. Do baterii może trafić mniej.", "Sprawdź złącze, godziny i warunki parkingu. Poczekaj na potwierdzenie gospodarza. Nie publikuj adresu ani kodu wjazdu."),
        ("Sprawdzenie prywatnej sesji pokerowej", "Po wcześniejszych wyjściach na 120 z 500 jednostek powinno zostać 380. Jeśli widzisz 375, sprawdź różnicę pięciu jednostek.", "Każdy wpis policz tylko raz i trzymaj się jednej jednostki. Serwis dla dorosłych prowadzi ewidencję, nie przyjmuje zakładów ani nie wykonuje przelewów."),
        ("Pasjans Trzy Szczyty offline bez reklam", "Na siódemkę możesz zagrać odkrytą szóstkę lub ósemkę dowolnego koloru. Po szóstce szukaj piątki lub siódemki. Nie ma limitu czasu.", "Przed podróżą sprawdź pobrany rozdział. Pierwsze 30 poziomów jest bezpłatne. Do zakupu i przywrócenia pełnego dostępu potrzebujesz internetu."),
        ("Krótka notatka przed wizytą u lekarza", "Zapisz trzy punkty. Kiedy to zauważyłem? Co się zmieniło? O co chcę zapytać? Oznacz przybliżone daty.", "W zamkniętej becie dla mężczyzn na iPhone przez TestFlight czytasz notatkę i decydujesz, czy ją przekazać. Nie publikuj danych zdrowotnych. Notatka nie zastępuje konsultacji ani pilnej pomocy.")],
    "de": [
        ("Kinderkosten zwischen zwei Haushalten aufteilen", "Eine Person zahlt 900 Hrywnja für den Kurs, die andere 1.600 für die Ausrüstung. Bei 60 zu 40 entfallen 1.500 von 2.500 auf die erste Person. Sie erstattet der zweiten 600.", "Wird nur der Kurs hälftig geteilt, ergibt sich ein erster Anteil von 450 plus 960, also 1.410. Damit sind noch 510 auszugleichen. Prüfen Sie frühere Erstattungen und überweisen Sie separat."),
        ("Beim Barbier per Link buchen", "Für Haarschnitt und Bartpflege zuerst die passende Leistung wählen, dann die Uhrzeit. Ein freies Zeitfenster für einen Haarschnitt allein kann zu kurz sein.", "Von 16:10 bis 17 Uhr bleiben 50 Minuten. Bei 45 Minuten für die Leistung und 10 Minuten Vorbereitung fehlen fünf. Teilen Sie den Buchungslink ohne Kundendaten."),
        ("Ladekarte und Ladezeit", "Bei konstant 7 kW von 12:30 bis 14 Uhr werden 10,5 kWh zugeführt. In der Batterie kann weniger ankommen.", "Prüfen Sie Stecker, Zeiten und Parkregeln. Warten Sie bei privaten Ladepunkten auf die Bestätigung. Halten Sie Adresse und Zugangscode privat."),
        ("Private Pokersitzung abrechnen", "Von 500 Einheiten gingen 120 vorzeitig ab. Es sollten 380 übrig sein. Bei 375 prüfen Sie die Differenz von fünf Einheiten.", "Zählen Sie jeden Eintrag einmal und verwenden Sie dieselbe Einheit. Der Dienst dient Erwachsenen zur Dokumentation. Er nimmt keine Wetten an und überweist kein Geld."),
        ("TriPeaks Solitär offline und ohne Werbung", "Auf eine Sieben passt eine offene Sechs oder Acht jeder Farbe. Nach der Sechs suchen Sie eine Fünf oder Sieben. Sie haben keinen Zeitdruck.", "Prüfen Sie vor der Reise, ob das Kapitel heruntergeladen ist. Die ersten 30 Level sind kostenlos. Für Kauf und Wiederherstellung benötigen Sie Internet."),
        ("Kurze Notiz vor dem Arztgespräch", "Drei Fragen helfen beim Ordnen. Wann fiel mir etwas auf? Was hat sich geändert? Was möchte ich klären? Kennzeichnen Sie ungefähre Daten.", "In der geschlossenen iPhone-Beta für Männer über TestFlight lesen Sie die Notiz und entscheiden über die Weitergabe. Halten Sie Gesundheitsdaten privat. Die Notiz ersetzt weder Beratung noch Notfallhilfe.")],
    "es": [
        ("Reparto de los gastos de los hijos entre dos hogares", "Una persona paga 900 grivnas por las clases y otra 1600 por el equipo. Al 60/40, la primera asume 1500 de 2500 y devuelve 600 a la segunda.", "Si solo las clases van a medias y el equipo sigue al 60/40, la primera cuota pasa a ser 450 más 960, es decir, 1410. Quedan 510 por devolver. Revisa los reembolsos y haz el pago por separado."),
        ("Reservar en la barbería mediante un enlace", "Para corte y arreglo de barba, selecciona el servicio antes de elegir la hora. Un hueco para un corte solo puede ser demasiado corto.", "Entre las 16:10 y las 17:00 hay 50 minutos. Para 45 de servicio y 10 de preparación faltan cinco. Comparte el enlace sin datos de clientes."),
        ("El mapa de cargadores y el tiempo de recarga", "De 12:30 a 14:00, con 7 kW constantes, la energía de entrada es de 10,5 kWh. La batería puede recibir menos.", "Comprueba el conector, el horario y el aparcamiento. Espera la confirmación del propietario. No publiques direcciones privadas ni códigos."),
        ("Comprobar una sesión privada de póker", "De 500 unidades salieron 120 antes del cierre. Deberían quedar 380. Si cuentas 375, comprueba la diferencia de cinco unidades.", "Usa una sola unidad y cuenta cada movimiento una vez. El servicio de registro para adultos no admite apuestas ni transfiere dinero."),
        ("Solitario TriPeaks sin internet ni anuncios", "Sobre un siete juega un seis o un ocho visible de cualquier palo. Después del seis busca un cinco o un siete. No hay límite de tiempo.", "Abre el capítulo descargado antes de viajar. Los primeros 30 niveles son gratis. Necesitas internet para comprar o restaurar el acceso completo."),
        ("Una nota breve antes de la consulta médica", "Usa tres preguntas. ¿Cuándo lo noté? ¿Qué cambió? ¿Qué quiero aclarar? Marca las fechas aproximadas.", "En la beta cerrada para hombres en iPhone mediante TestFlight revisas el resumen y decides si lo envías. No publiques datos de salud. La nota no sustituye la consulta ni la atención urgente.")]
}
