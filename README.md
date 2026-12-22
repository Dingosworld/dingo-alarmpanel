<img src="https://raw.githubusercontent.com/Dingosworld/dingo-home-guard/main/custom_components/dingo_home_guard/brand/icon@2x.png" width="120" align="right" alt="Dingo Home Guard">

# Dingo Home Guard

**Eine Alarmanlage für Home Assistant, aus den Geräten, die du schon hast.**

Fenster- und Türkontakte, Bewegungsmelder, Schlösser, Lampen, Lautsprecher und Handys werden zu einer Alarmanlage. Du stellst alles über die Oberfläche ein, ohne Programmieren.

*[English version below](#english)*

> Hieß bis Version 0.13.0 „Dingo Alarmpanel“. Beim Umstieg richtest du die Integration einmal neu ein und passt die Karten an.
> Formerly "Dingo Alarmpanel" (up to 0.13.0). When switching, set up the integration again and update your cards.

![Hauptkarte: Nacht, Abwesend mit Pause, Home, Alarm](https://raw.githubusercontent.com/Dingosworld/dingo-home-guard/main/docs/vorschau/karte.png)

**Inhalt:** [So funktioniert es](#so-funktioniert-es) · [Die drei Karten](#die-drei-karten) · [Installation](#installation) · [Einrichten](#einrichten) · [Warnungen und Verlauf](#warnungen-erinnerung-und-alarm-verlauf) · [Alle Funktionen](#alle-funktionen-im-überblick) · [Gut zu wissen](#gut-zu-wissen) · [Für Fortgeschrittene](#für-fortgeschrittene)

## So funktioniert es

Du wählst einen von vier Modi:

| Modus | Wofür | Was passiert |
|---|---|---|
| **Home** | Du bist zu Hause | Türen und Fenster werden nicht überwacht |
| **Abwesend** | Niemand ist da | Alle Geräte, die du für Abwesend ausgewählt hast, werden überwacht |
| **Nacht** | Ihr schlaft | Nur die Geräte, die du für die Nacht ausgewählt hast. Das Schlafzimmerfenster darf also offen bleiben |
| **Aus** | Anlage ausgeschaltet | Nichts wird überwacht |

**Ein Beispiel:** Du gehst aus dem Haus und tippst auf „Abwesend“. Ist noch ein überwachtes Fenster offen, sagt dir die Anlage, welches. Ist alles zu, läuft auf Wunsch ein Countdown, damit du in Ruhe gehen kannst. Danach ist die Anlage scharf.

**Wenn jemand einbricht:** Wird eine überwachte Tür geöffnet, gehen die ausgewählten Lampen an, die Handys bekommen eine Nachricht und die Lautsprecher spielen eine Sirene. Nachricht und Ton wiederholen sich, bis du den Alarm ausschaltest oder die eingestellte Höchstdauer erreicht ist.

**Wenn du nur kurz raus musst:** Mit „Pause“ setzt die Überwachung ein paar Minuten aus und wird danach von selbst wieder scharf.

## Die drei Karten

Alle Karten werden mit der Integration installiert. Du findest sie beim Hinzufügen einer Karte unter „Dingo Home Guard“. Der Rand leuchtet in der Farbe des Modus, bei Alarm rot.

### 1. Hauptkarte: alles bedienen

Das Bild ganz oben. Hier schaltest du zwischen den Modi um, startest die Pause und siehst offene Fenster und Türen, ausgefallene Sensoren und den Alarm-Verlauf. Der große Knopf in der Mitte bringt dich von Abwesend oder Nacht zurück auf Home und schaltet einen Alarm aus. Administratoren können im Bearbeitungsmodus der Karte auch die ganze Alarmanlage einstellen.

```yaml
type: custom:dingo-home-guard-card
entity: alarm_control_panel.dingo_home_guard
show_all_sensors: true   # Liste aller Sensoren
show_history: true       # Alarm-Verlauf, false blendet ihn aus
```

### 2. Gästekarte: ansehen und im Notfall reagieren

![Gästekarte: Nacht, Abwesend mit Pause, Alarm, nach dem Alarm](https://raw.githubusercontent.com/Dingosworld/dingo-home-guard/main/docs/vorschau/gast.png)

Für Besuch oder Kinder. Die Karte zeigt den Status und offene Sensoren, hat aber keine Modusleiste. Möglich sind nur: Pause starten und beenden, einen Alarm oder den Countdown davor ausschalten und die Alarmbeleuchtung ausschalten.

> Die Karte blendet die übrigen Knöpfe nur aus und ist keine Zugriffssperre. Wer in Home Assistant angemeldet ist, kann die Anlage auch auf anderen Wegen bedienen. Mit einem Code schützt du das Ausschalten und die Pause, auch auf dieser Karte.

```yaml
type: custom:dingo-home-guard-info-card
entity: alarm_control_panel.dingo_home_guard
```

### 3. Schmale Leiste: Status auf einen Blick

![Schmale Leiste in allen Zuständen](https://raw.githubusercontent.com/Dingosworld/dingo-home-guard/main/docs/vorschau/leiste.png)

Nur 60 Pixel hoch, für die Startseite oder ein Tablet. Sie zeigt Modus, Countdown, Pause und Alarm. Bedienen lässt sich hier nichts.

```yaml
type: custom:dingo-home-guard-bar-card
entity: alarm_control_panel.dingo_home_guard
name: Sicherheit
```

## Installation

Du brauchst Home Assistant ab Version 2025.1 und [HACS](https://hacs.xyz).

1. In HACS oben rechts auf die drei Punkte tippen und **Benutzerdefinierte Repositories** öffnen.
2. `https://github.com/Dingosworld/dingo-home-guard` eintragen, Typ **Integration**, hinzufügen.
3. „Dingo Home Guard“ suchen und herunterladen. Das Projekt ist noch in der Vorabphase, wähle die [neueste Version](https://github.com/Dingosworld/dingo-home-guard/releases) aus.
4. Home Assistant neu starten.
5. **Einstellungen → Geräte & Dienste → Integration hinzufügen** und „Dingo Home Guard“ auswählen.

Nach einem Update die Seite im Browser mit Strg+F5 neu laden oder die App neu öffnen.

## Einrichten

Öffne bei der Integration **Konfigurieren** oder bearbeite die Hauptkarte. Am einfachsten geht es in dieser Reihenfolge:

1. **Sensoren und Schlösser** hinzufügen und festlegen, was bei Abwesend und was nachts überwacht wird.
2. **Handys** eintragen, die eine Nachricht bekommen sollen, am besten gleich mit der Person dazu. Die Erinnerung braucht das.
3. **Lichter und Lautsprecher** für den Alarm auswählen.
4. **Zeiten** einstellen: Zeit zum Verlassen des Hauses, Zeit zum Ausschalten nach dem Heimkommen, Dauer der Pause.
5. **Probealarm machen:** Abwesend einschalten, warten, bis die Anlage scharf ist, und eine Tür öffnen. Sag vorher allen Bescheid, es kann laut werden. Schalte ihn über den Knopf in der Nachricht aus und schau danach in den Alarm-Verlauf.

## Warnungen, Erinnerung und Alarm-Verlauf

*Neu seit Version 0.15.0*

**Ein Sensor ist ausgefallen.** Ein Sensor ohne Verbindung oder mit leerer Batterie kann keinen Alarm auslösen. Deshalb weist dich die Anlage darauf hin:
- Die Hauptkarte zeigt ihn in jedem Modus unter „Sensor ausgefallen“.
- Schaltest du auf Nacht, steht er in der Rückfrage in einer eigenen Gruppe, getrennt von offenen Fenstern und Türen.
- Fällt er aus, während die Anlage scharf ist, bekommen die Handys nach 5 Minuten eine Nachricht.

**Eine Batterie wird schwach.** Ab 15 % steht sie auf der Hauptkarte und du bekommst einmal eine lautlose Nachricht. Nach dem Batteriewechsel beginnt das von vorn.

**Alle sind weg, aber die Anlage steht noch auf Home.** 5 Minuten, nachdem die letzte eingetragene Person gegangen ist, kommt eine Erinnerung. Mit dem Knopf „Abwesend einschalten“ ist die Anlage sofort scharf, ohne Countdown. Ist noch etwas offen, bleibt sie auf Home und du bekommst Bescheid. Steht die Anlage auf Aus, kommt keine Erinnerung.

**Alarm direkt in der Nachricht ausschalten.** In der Alarm-Nachricht gibt es den Knopf „Alarm ausschalten“. Danach steht die Anlage auf Home. Hast du einen Code eingestellt, fragt das Handy danach.

**Alarm-Verlauf.** Unten auf der Hauptkarte klappst du die letzten 20 Alarme auf: wann, welcher Sensor, wann und von wem ausgeschaltet. Auf der Gästekarte und der schmalen Leiste ist er nicht zu sehen.

**Ein- und ausschalten**

| Was | Integration → Konfigurieren | Hauptkarte bearbeiten |
|---|---|---|
| Warnung bei ausgefallenen Sensoren und schwachen Batterien | Alarmierung | Handys |
| Erinnerung, wenn alle weg sind | Alarmierung | Handys |
| Alarm-Verlauf anzeigen | – | Aussehen der Karte |

Alle drei sind von Anfang an eingeschaltet. Die beiden oberen Schalter betreffen nur die Nachrichten. Auf der Hauptkarte siehst du ausgefallene Sensoren und schwache Batterien immer.

## Alle Funktionen im Überblick

**Überwachung**
- Vier Modi: Home, Abwesend, Nacht, Aus
- Fenster, Türen, Bewegungsmelder und Schlösser, beliebig viele
- Pro Gerät einstellbar: bei Abwesend, nachts oder beides
- Abwesend geht nur, wenn nichts Überwachtes offen ist, sonst kommt eine Liste
- Schlösser können Pflicht sein: Abwesend geht dann nur, wenn abgeschlossen ist
- Nacht fragt nach, wenn noch etwas offen oder nicht erreichbar ist
- Was beim Einschalten der Nacht offen ist, wird überwacht, sobald es geschlossen wurde
- Ausgefallene Sensoren werden deutlich angezeigt: auf der Hauptkarte, beim Einschalten von Abwesend und in der Rückfrage vor der Nacht
- Fällt ein Sensor aus, während die Anlage scharf ist, kommt nach 5 Minuten eine Nachricht
- Schwache Batterien (ab 15 %) stehen auf der Hauptkarte und werden einmal gemeldet, wenn der Sensor einen Batteriewert liefert
- Weniger Fehlalarme: Meldet sich ein Sensor nach einem Ausfall als „offen“ zurück, gibt es keinen Alarm

**Zeiten und Komfort**
- Countdown vor dem Scharfschalten
- Countdown vor dem Alarm, getrennt für Abwesend und Nacht
- Pause mit automatischem Ende
- Nacht endet von selbst per Uhrzeit oder Gerät (z. B. Haustür wird aufgeschlossen) oder nur von Hand
- Optionaler Code zum Ausschalten und Pausieren

**Bei Alarm**
- Lampen gehen an
- Nachricht an alle eingetragenen Handys, nachts auf Wunsch nur an Personen, die zu Hause sind
- Knopf „Alarm ausschalten“ direkt in der Nachricht, mit eingestelltem Code fragt das Handy danach
- Optional laute Sprachansage auf Android-Handys, auch wenn sie lautlos sind
- Eingebaute Sirene oder eigener Ton über Lautsprecher, dazu optional eine gesprochene Ansage
- Eigenes Skript, zum Beispiel für Alexa
- Wiederholung bis zum Ausschalten oder bis zur Höchstdauer

**Nach dem Alarm**
- Nachricht „Alarm beendet“
- Alarm-Verlauf mit den letzten 20 Alarmen: wann, welcher Sensor, wann und von wem ausgeschaltet
- Lautstärke der Lautsprecher wird zurückgestellt
- Ein Knopf schaltet nur die Lampen aus, die der Alarm eingeschaltet hat, und prüft, ob sie wirklich aus sind

**Dashboard und mehr**
- Drei Karten: Hauptkarte, Gästekarte, schmale Leiste
- Überschrift und Logo der Karten sind einstellbar
- Alle Einstellungen direkt in der Hauptkarte, nur für Administratoren
- Lautlose Nachricht bei jedem Moduswechsel, abschaltbar
- Erinnerung, wenn alle weg sind und die Anlage noch auf Home steht, mit Knopf zum Einschalten, abschaltbar
- Kamera-Anlagen (z. B. eufy HomeBase) schalten je Modus mit
- Eigenes Skript bei jedem Moduswechsel
- Deutsch und Englisch

## Gut zu wissen

- Die Anlage läuft in Home Assistant. Fällt der Server, der Strom oder das Funknetz der Sensoren aus, gibt es keinen Alarm. Sie ersetzt keine zertifizierte Einbruchmeldeanlage.
- Ein Sensor, der nicht erreichbar ist (z. B. leere Batterie), kann keinen Alarm auslösen. Die Anlage weist darauf hin. Abwesend lässt sich trotzdem einschalten, außer es ist ein Schloss, das verschlossen sein muss.
- Nach einem Neustart von Home Assistant erscheinen Sensoren kurz als ausgefallen, bis sie sich wieder melden. Eine Nachricht kommt erst, wenn ein Sensor bei scharfer Anlage etwa 15 Minuten wegbleibt.
- Für die Erinnerung und die Nachtregel muss beim Handy eine Person eingetragen sein.
- Die Knöpfe in den Nachrichten brauchen die Home-Assistant-App. Das Handy muss dafür entsperrt sein (Android ab Version 12, iPhone).
- Alexa-Geräte spielen fremde Töne meist nicht ab. Nutze dafür das Skript bei Alarm.
- Fehler gefunden oder eine Idee? Schreib ein [Issue](https://github.com/Dingosworld/dingo-home-guard/issues).

## Für Fortgeschrittene

Die Alarmanlage ist ein normales Alarm-Panel: `alarm_control_panel.dingo_home_guard`. Du kannst sie in allen Automationen nutzen.

| Dienst | Wirkung |
|---|---|
| `dingo_home_guard.pause` | Überwachung für die eingestellte Zeit aussetzen |
| `dingo_home_guard.resume` | Pause sofort beenden |
| `dingo_home_guard.cancel` | Countdown vor dem Scharfschalten oder vor dem Alarm abbrechen |
| `dingo_home_guard.lights_off` | Lampen ausschalten, die der Alarm eingeschaltet hat, und das Ergebnis prüfen |

- **Ereignis bei Alarm:** `dingo_home_guard_triggered`
- **Variablen im Alarm-Skript:** `mode`, `mode_name`, `trigger_source`, `trigger_entity`, `message`, `round`
- **Variablen im Skript beim Moduswechsel:** `old_mode`, `new_mode`, `old_mode_name`, `new_mode_name`
- **Eigener Alarmton:** Datei in den Ordner `www` legen und als `/local/alarm.mp3` eintragen

---

## English

**An alarm system for Home Assistant, built from the devices you already own.**

Window and door contacts, motion sensors, locks, lights, speakers and phones become one alarm system. Everything is set up in the user interface, no coding needed.

**Modes:** *Home* (nothing monitored), *Away* (everything you selected for Away), *Night* (only what you selected for the night), *Off*.

**Features**
- Any number of sensors and locks, each monitored in Away, at night or both
- Away only arms when nothing monitored is open, and locks can be required to be locked
- Night asks first if something is still open or unavailable
- Failed sensors are shown on the main card and when arming, plus a notification if one fails for 5 minutes while armed. Low batteries (15 % and below) are reported once
- "Turn off alarm" button right in the phone notification (asks for the code if one is set)
- Reminder with an arm button when everyone is out and the system is still set to Home (can be turned off)
- Alarm history: the last 20 alarms with time, sensor and who turned them off
- Countdown before arming and before the alarm, pause with automatic end, optional code
- Night can end by time, by a device or only by hand
- On alarm: lights on, phone notifications, optional loud announcement on Android, siren and speech on speakers, your own script, repeated until turned off or until the maximum duration
- After the alarm: "alarm ended" message, speaker volume reset, and a button that turns off only the lights the alarm turned on, and checks them
- Silent notification on every mode change, camera systems switch along, script on mode change
- German and English

**Warnings, reminder and alarm history** *(new in 0.15.0)*
- *Failed sensor:* shown on the main card in every mode and as a separate group in the question before Night. If a sensor fails while the system is armed, the phones get a notification after 5 minutes
- *Low battery:* shown on the main card from 15 %, plus one silent notification
- *Reminder:* sent 5 minutes after the last listed person has left while the system is set to Home. The button arms Away immediately, without a countdown. If something is still open, the system stays on Home and tells you
- *Alarm notification:* "Turn off alarm" sets the system to Home
- *Alarm history:* expandable at the bottom of the main card, not shown on the other two cards
- *Turning them off:* warning and reminder under Configure → Alerting or in the main card's editor under "Phones", the history in the same editor under "Card appearance". All are on by default. The first two switches only affect notifications

**Dashboard cards**
- `custom:dingo-home-guard-card`: main card with all controls and settings
- `custom:dingo-home-guard-info-card`: guest card, shows the status and only allows pausing, stopping an alarm and turning off the alarm lights. It hides the other controls but is not an access restriction
- `custom:dingo-home-guard-bar-card`: slim status bar, display only

**Installation:** Requires Home Assistant 2025.1 or newer and HACS. Add `https://github.com/Dingosworld/dingo-home-guard` as a custom repository (type Integration), download the latest version, restart Home Assistant, then add "Dingo Home Guard" under Settings → Devices & services.

**Please note:** This is not a certified burglar alarm. It only works while Home Assistant, power and your sensor network are running, and an unavailable sensor cannot trigger an alarm.
