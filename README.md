<img src="https://raw.githubusercontent.com/Dingosworld/dingo-alarmpanel/main/custom_components/dingo_alarmpanel/brand/icon@2x.png" width="120" align="right" alt="Dingo Alarmpanel">

# Dingo Alarmpanel

Universelle Alarmanlage für Home Assistant mit den Modi **Home, Abwesend, Nacht, Aus**.
Alles ist einstellbar, nichts ist fest verdrahtet: direkt im Bearbeitungsmodus der Karte oder unter Geräte & Dienste.

![Dingo Alarmpanel Karte: Nacht, Abwesend mit Pause, Home, Alarm](https://raw.githubusercontent.com/Dingosworld/dingo-alarmpanel/main/docs/vorschau/karte.png)

*English below.*

## Stand: Version 0.13.0

- Ein Alarm-Panel `alarm_control_panel.dingo_alarmpanel` mit den HA-Standardmodi.
- **Sensoren** (Fenster, Türen, Bewegung) und **Schlösser** frei hinzufügen. Pro Gerät: bei Abwesend überwachen, nachts überwachen. Schlösser zusätzlich: muss für Abwesend verschlossen sein.
- **Abwesend** lässt sich nur einschalten, wenn alles zu ist. Sonst gibt es eine Meldung mit der Liste.
- **Nacht** startet nur von Hand. Ist dabei etwas offen oder nicht erreichbar, das nachts überwacht wird, fragt die Karte vorher nach (Ja / Nein). Sie endet optional per Uhrzeit oder Entität (mit Zeitfenster) oder nur per Schalter. Danach geht die Anlage auf Home.
- Sensoren, die beim Einschalten offen sind, werden erst überwacht, wenn sie geschlossen sind.
- Wechselt ein Sensor von „nicht erreichbar“ auf „offen“, gibt es keinen Alarm.
- **Einschaltverzögerung**, **Alarmverzögerung** (getrennt für Abwesend und Nacht) und **Pause**.
- Optional ein **Code** zum Ausschalten.
- Ereignis `dingo_alarmpanel_triggered` bei Alarm.
- **Alarmierung**: gewählte Lichter an, Push an gewählte Handys (nachts optional nur an Anwesende), optional laute Sprachansage (Android), optional eigenes Skript mit den Variablen `mode`, `mode_name`, `trigger_source`, `trigger_entity`, `message`, `round`. Wiederholung in einstellbarem Abstand bis zum Ausschalten oder bis zur Höchstdauer. Beim Ausschalten kommt "Alarm beendet". Optional bekommen gewählte Lautsprecher nach Alarmende (sobald das Alarm-Skript fertig ist) eine feste Lautstärke, z. B. 30 % – wichtig für Alexa, die ihre alte Lautstärke nicht verlässlich meldet.
- **Lautsprecher**: beliebige media_player spielen bei Alarm einen Ton (eingebauter Sirenenton oder eigene Datei, z. B. `/local/alarm.mp3`) in einstellbarer Lautstärke, danach optional eine Ansage über einen TTS-Dienst. Die alte Lautstärke wird danach wiederhergestellt. Für Alexa-Geräte besser das Skript nutzen.
- **Kameraüberwachung**: andere Alarmanlagen (z. B. eufy HomeBase) schalten je Modus mit (einstellbar: Nicht ändern, Aus, Zuhause, Abwesend, Nacht; optional mit Code).
- **Skript beim Moduswechsel** (optional) mit den Variablen `old_mode`, `new_mode`, `old_mode_name`, `new_mode_name`.

**Dashboard-Karte** `custom:dingo-alarmpanel-card` (ab 0.2.0): wird automatisch geladen, im Karten-Dialog unter "Dingo Alarmpanel" zu finden. Ab 0.6.0 mit blauem Kopf, großem Knopf in der Mitte und einer Modusleiste. Der Rand leuchtet in der Modusfarbe, im Alarm rot und pulsierend. Der große Knopf schaltet von Abwesend oder Nacht auf Home, bricht das Einschalten ab und quittiert einen Alarm (danach Home). Dazu Pause, offene Sensoren und Hinweise. Oben links sitzt das Dingo-Logo (im Editor abschaltbar). Überschrift und Farben sind im Karten-Editor änderbar.

**Einstellungen in der Karte** (ab 0.9.0): "Karte bearbeiten" zeigt alle Einstellungen der Alarmanlage. Sie stehen weiter in der Integration und haben einen eigenen Speichern-Knopf, der Dashboard-Knopf speichert nur das Aussehen. Nur Administratoren können sie sehen und ändern, Codes werden nie angezeigt. Während Countdown, Pause oder Alarm wird nicht gespeichert.

**Nachricht bei jedem Moduswechsel** (ab 0.10.0): Beim Wechsel auf Aus, Home, Nacht oder Abwesend bekommen alle eingetragenen Handys eine lautlose Nachricht, auch beim automatischen Nachtende. Abschaltbar in den Einstellungen.

**Alarmbeleuchtung ausschalten** (ab 0.11.0): Nach dem Alarm zeigt die Karte einen kleinen Knopf, solange Lampen vom Alarm noch an sind. Er schaltet nur die Lampen aus, die der Alarm eingeschaltet hat. Was vorher schon an war, bleibt an. Danach wird jede Lampe geprüft und das Ausschalten bis zu dreimal versucht. Bleibt eine Lampe an oder ist sie nicht erreichbar, nennt die Karte sie beim Namen.

```yaml
type: custom:dingo-alarmpanel-card
entity: alarm_control_panel.dingo_alarmpanel
show_all_sensors: true
```

**Infokarte für Gäste** `custom:dingo-alarmpanel-info-card` (ab 0.12.0): Zeigt Modus, Countdown und offene Sensoren, aber ohne Modusleiste. Bedienen lässt sich nur: die Pause bei Abwesend und Nacht, einen Alarm (oder den Countdown davor) ausschalten, danach steht die Anlage auf Home, und die Alarmbeleuchtung ausschalten. Die Karte blendet die anderen Knöpfe nur aus. Sie ist keine Zugriffssperre: Wer in Home Assistant angemeldet ist, kann die Anlage auch auf anderen Wegen bedienen. Ein Code schützt dann das Ausschalten und die Pause, auch auf dieser Karte.

```yaml
type: custom:dingo-alarmpanel-info-card
entity: alarm_control_panel.dingo_alarmpanel
```

**Schmale Leiste** `custom:dingo-alarmpanel-bar-card` (ab 0.13.0): 60 Pixel hoch, links Logo und Überschrift, rechts der aktuelle Status mit Countdown, Pause und Alarm. Keine Sensoren, nichts bedienbar. Die Überschrift ist änderbar (Standard: Sicherheit).

```yaml
type: custom:dingo-alarmpanel-bar-card
entity: alarm_control_panel.dingo_alarmpanel
```


## Dienste

| Dienst | Wirkung |
|---|---|
| `dingo_alarmpanel.pause` | Überwachung für die eingestellte Zeit aussetzen |
| `dingo_alarmpanel.resume` | Pause sofort beenden |
| `dingo_alarmpanel.cancel` | Einschalt- oder Alarmverzögerung abbrechen |
| `dingo_alarmpanel.lights_off` | Lampen ausschalten, die der Alarm eingeschaltet hat, und das Ergebnis prüfen |

---

## English

Universal alarm system for Home Assistant with the modes **Home, Away, Night, Off**, configured entirely in the UI.
Sensors and locks per mode, arming checks, exit and alarm delays, pause, flexible night end, optional code.
Alerting (lights, phone push with optional loud TTS, speakers with built-in siren, custom script, repeat until disarmed), camera panel sync per mode, a mode-change script and its own dashboard card (blue header with logo, large action button, mode bar, border in mode colour, pulsing red on alarm).
