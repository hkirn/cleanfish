# Cleanfish

*[English version](README.md)*

Inoffizielle Sailfish-OS-App für Dreame-Saugroboter, nicht mit Dreame verbunden.

> **Nutzung auf eigene Gefahr.** Cleanfish verwendet eine inoffizielle Schnittstelle, die Dreame
> jederzeit ändern oder sperren kann. Die App steuert ein echtes Gerät: Achte darauf, dass
> niemand und nichts zu Schaden kommen kann, bevor du es aus der Ferne startest. Es gibt keine
> Gewährleistung, siehe [Lizenz](LICENSE).

<p>
  <img src="screenshots/main.jpg" width="30%" alt="Hauptseite während einer Reinigung">
  <img src="screenshots/map.jpg" width="30%" alt="Karte mit den Namen der Räume">
  <img src="screenshots/maintenance.jpg" width="30%" alt="Wartung">
</p>

Was ist neu: [Changelog](CHANGELOG.md) (englisch).

## Funktionen
- Status mit Akku, Fläche, Dauer, Modus, Saugstufe, Wischfeuchte, Mopp-Station, Fehlern und Hinweisen
- Starten, pausieren, fortsetzen, stoppen, zur Station schicken und orten
- Modus, Saugstufe und Wischfeuchte wählen
- Den Roboter zum Reinigen der Waschplatte aus der Station schicken, die Erinnerung bestätigen
- Restlaufzeit von Bürsten, Filter und Sensoren, Zähler zurücksetzen
- Die Station den Staubbehälter leeren und die Mopps waschen oder trocknen lassen
- Wählen, wie oft die Mopps während einer Reinigung gewaschen werden
- Einzelne Räume reinigen, durch Antippen auf der Karte
- Karte mit Räumen, Station, Roboter und dem Weg der letzten Reinigung
- Verlauf der letzten Reinigungen mit Zeitpunkt, Art, Fläche, Dauer, Ergebnis und Karte
- Mehrere Roboter in einem Konto
- Cover mit Akku, Zustand und Pause oder Fortsetzen
- Demo-Roboter, um die App ohne Konto auszuprobieren
- Deutsch und Englisch

Noch nicht möglich: Zonen reinigen, Zeitpläne.

## Voraussetzungen
- Ein Telefon mit Sailfish OS und 64-Bit-Prozessor (aarch64). Getestet auf einem Jolla
  Phone mit Sailfish OS 5.2.
- Ein Roboter in der **Dreamehome**-App und die E-Mail-Adresse oder Telefonnummer samt
  Passwort dieses Kontos. Getestet mit einem Dreame L10s Ultra Gen 2 in der Region Europa;
  andere Modelle sind nicht getestet. Sie zeigen womöglich falsche Werte oder lehnen Befehle
  ab, und bei manchen lässt sich der Modus nicht wählen. [Rückmeldungen](#probleme-melden) zu
  anderen Modellen sind willkommen.
- Ein über Google oder Apple angelegtes Konto braucht eventuell erst ein Passwort. Lege es in
  der Dreamehome-App fest.
- **Richte den Roboter zuerst mit der originalen Dreamehome-App ein:** Verbinde ihn dort mit dem
  WLAN und füge ihn deinem Konto hinzu. Cleanfish kann das nicht, es zeigt nur Roboter, die
  schon im Konto sind. Die Dreamehome-App brauchst du auch für ein neues WLAN,
  Firmware-Updates und die Namen der Räume.
- Eine Internetverbindung. Die App spricht mit der Cloud, nicht direkt mit dem Roboter.

## Installation
1. Erlaube am Telefon *Einstellungen → Nicht vertrauenswürdige Software*.
2. Lade die Datei `cleanfish-….aarch64.rpm` von den
   [Releases](https://github.com/hkirn/cleanfish/releases) im Browser des Telefons herunter.
3. Tippe die Datei unter *Einstellungen → Übertragungen* oder in einem Dateimanager an und
   bestätige die Installation.

Oder mit dem Entwicklermodus im Terminal des Telefons, im Ordner der Datei:

    devel-su pkcon install-local cleanfish-*.aarch64.rpm

Eine neuere Version installierst du genauso, Anmeldung und Einstellungen bleiben erhalten. Die App
sucht nicht selbst nach Updates. Du kannst das Paket auch selbst [bauen](#entwicklung).

## Bedienung
- **Anmelden:** Gib das Konto der Dreamehome-App ein und wähle dessen Region. Versuche ein
  abgelehntes Passwort nicht zu oft, sonst sperrt der Server womöglich das Konto.
- **Ohne Konto:** Ziehe die Anmeldeseite herunter und wähle *Mit Demo-Roboter ausprobieren*.
- **Tasten:** Aktiv sind nur Befehle, die zum aktuellen Zustand passen. *Start* reinigt die
  ganze Wohnung mit den aktuellen Einstellungen des Roboters. Während die Station die Mopps
  wäscht, geht nur *Orten*.
- **Modus, Saugstufe und Wischfeuchte:** Tippe auf die Kachel, um für die nächste Reinigung
  einen anderen Wert zu wählen. Das geht nur, solange der Roboter weder reinigt noch pausiert.
  Sind in der Dreamehome-App CleanGenius oder Einstellungen pro Raum aktiv, übergeht der
  Roboter sie; die App weist dann darauf hin. Eine gewählte Saugstufe schaltet die maximale Saugkraft aus.
- **Hinweise:** Erinnerungen des Roboters sind keine Fehler. *Erledigt* bestätigt sie. Der Hinweis
  zum Reinigungsmittel hat keine Taste: Er steht da, bis der Roboter wieder genug meldet.
- **Waschplatte reinigen:** Die Seite *Wartung* führt zu einer Anleitung, die den Roboter aus
  der Station und wieder zurück schickt.
- **Teile:** *Zurücksetzen* auf der Seite *Wartung* stellt einen Zähler wieder auf 100 %. Tu das
  nur, nachdem du das Teil ersetzt oder gereinigt hast, es lässt sich nicht rückgängig machen.
  Während einer Reinigung ist es gesperrt.
- **Station:** *Staub leeren*, *Mopps waschen* und *Mopps trocknen* auf der Seite *Wartung* sind
  möglich, solange der Roboter in der Station steht und nichts zu tun hat. Das Leeren ist laut. Die
  App wartet bis zu 20 Sekunden, bis der Roboter den Beginn bestätigt.
- **Moppwäsche:** Auf der Seite *Wartung* wählst du, ob der Roboter die Mopps nach einer Fläche,
  einer Zeit oder jedem Raum wäscht. Während einer Reinigung und mit CleanGenius geht das nicht. Für
  die Wischfeuchte *Nass* sind höchstens 20 m² oder 20 Minuten erlaubt.
- **Karte:** Tippe auf der Hauptseite auf die kleine Karte, um sie groß zu sehen. Zwei Finger
  oder doppeltes Tippen vergrößern. Während einer Reinigung aktualisiert sich die Karte etwa
  alle 30 Sekunden, sonst bei einem neuen Zustand, bei der Rückkehr in die App oder mit
  *Karte neu laden*. Der Roboter auf der Karte hinkt dem echten also etwas hinterher. Das ist
  Absicht, um die Cloud nicht zu sehr zu belasten: Für jede Karte lädt der Roboter eine Datei
  hoch, und die App stellt drei Anfragen, zusätzlich zu denen für den Status. Namen und Typen
  der Räume kommen aus der Dreamehome-App. Teppiche, Sperrzonen und Möbel werden nicht gezeigt.
- **Einzelne Räume reinigen:** Öffne die große Karte, tippe die Räume an und wähle *Reinigen*.
  Nochmaliges Antippen nimmt einen Raum zurück. Der Roboter verwendet die aktuellen Einstellungen.
  Das geht, solange er nichts zu tun hat und eine Karte mit Räumen gespeichert hat. Während der Reinigung bleiben diese Räume hervorgehoben. *Pause*,
  *Fortsetzen* und *Stopp* wirken wie bei einer kompletten Reinigung.
- **Nicht erreichte Räume:** Kam der Roboter in einen Raum nicht hinein, nennt die App ihn mit dem
  Grund, zum Beispiel einer geschlossenen Tür, auf der Hauptseite, der Karte und im Verlauf.
  Auf der Karte ist dieser Raum rot schraffiert.
- **Verlauf:** Wische auf der Hauptseite nach links, um bis zu 30 beendete Reinigungen zu sehen, die
  neueste zuerst. Tippe auf eine, um ihre Karte zu sehen. Die Liste kommt aus der Cloud, der
  Roboter wird nicht gefragt. Eine neue Reinigung erscheint womöglich erst einige Zeit nach ihrem
  Ende, auch in der Dreamehome-App. Ältere Karten sind womöglich nicht mehr verfügbar, und sie zeigen
  die Räume so, wie sie damals aufgeteilt und benannt waren.
- **Aktualisieren:** Solange die App sichtbar ist, aktualisiert sie alle 15, 30 oder 60
  Sekunden. Schlägt das fehl, versucht sie es einmal pro Minute wieder, bis es klappt.
- **Einstellungen:** Dort kannst du auch einige Sekunden Bedenkzeit vor einer neuen Reinigung
  einschalten.
- **Cover:** Es kann pausieren und fortsetzen, aber nie eine neue Reinigung starten.

## Anmeldung und Datenschutz
- Mit *Angemeldet bleiben* speichert die App die Tokens der Anmeldung verschlüsselt in
  Sailfish Secrets, aber nie das Passwort. *Abmelden* löscht sie.
- Nach einem Neustart des Telefons musst du sie einmal freigeben: Tippe auf *Gespeicherte
  Anmeldung verwenden*, dann fragt Sailfish OS nach der Gerätesperre.
- Die Karte ist der Grundriss deiner Wohnung. Die App lädt sie aus der Dreame-Cloud und behält
  sie nur im Arbeitsspeicher, nicht in Dateien oder im Protokoll.
- Die Einstellungen liegen in `~/.config/org.cleanfish/cleanfish/settings.json`. Darin steht
  die Kennung des zuletzt gewählten Roboters, aber keine Anmeldedaten.
- Die App verbindet sich nur mit den Servern der Dreamehome-Cloud.
- Sind Anfragen langsam oder schlagen fehl, schreibt *Einstellungen → Anfragen
  protokollieren* ein Protokoll. Es enthält Zeit, Name, Dauer und Ergebniscodes jeder
  Anfrage und den Zustand des Roboters, aber keine Anmeldedaten, keine Namen und keine
  Antworten des Servers. Es bleibt auf dem Telefon, bis du es kopierst oder löschst.

## Probleme
- **„Die Anmeldung ist abgelaufen“:** Melde dich mit deinem Passwort neu an.
- **„Der Server von Dreame antwortet gerade nicht“:** Meist ist die Cloud gestört, dann hat auch
  die Dreamehome-App Probleme. Die Tasten am Roboter funktionieren weiterhin.
- **„In diesem Konto gibt es keinen Saugroboter“:** Richte den Roboter zuerst in der
  Dreamehome-App ein und melde dich mit demselben Konto und derselben Region an.
- **„Es ist unklar, ob der Befehl beim Roboter angekommen ist“:** Die App wiederholt einen
  Befehl nie von selbst. Sieh nach dem Roboter, bevor du es noch einmal versuchst.
- **Leere Seite oder graues *Anmelden*:** Starte die App über SSH auf dem Telefon mit
  `sailfish-qml cleanfish`, dann siehst du die Fehlermeldungen.
- Auf dem Rückweg zur Station bietet die App keine Pause an, nur *Stopp*.

## Probleme melden
Bitte lege ein [Issue](https://github.com/hkirn/cleanfish/issues) an. Hilfreich sind:
- Modell und Firmware des Roboters und die Version von Cleanfish, alles auf der Seite *Info*
- die Version von Sailfish OS und die Region des Kontos
- was du getan hast, was du erwartet hast und was die Dreamehome-App anzeigt
- das Protokoll der Anfragen, falls du es eingeschaltet hattest

**Veröffentliche keine** Passwörter, Tokens und auch nicht deine Karte, sie ist der Grundriss
deiner Wohnung. Mache Bildschirmfotos mit einem Demo-Roboter oder verdecke die Karte und den
Namen des Roboters.

Auch Rückmeldungen zu Robotern, die funktionieren, helfen. Bisher ist nur ein Modell getestet.

## Aufbau
| Pfad | Inhalt |
|---|---|
| `qml/` | Oberfläche (Silica) |
| `python/cleanfish/backend.py` | Brücke zwischen QML und Python (PyOtherSide) |
| `python/cleanfish/core/` | Neutrales Modell für Roboter, Status und Befehle |
| `python/cleanfish/providers/` | Dreame-Cloud und simulierte Demo-Roboter |
| `third_party/python-dreame-client` | Bibliothek als Git-Submodul, unverändert benutzt |
| `python/vendor/` | Python-Pakete, geholt mit `tools/vendor.sh` |
| `rpm/cleanfish.spec` | Paket |

## Entwicklung
Das Submodul ohne `--recursive` holen, sein eigenes Submodul wird nicht gebraucht:

    git submodule update --init

Tests mit simulierter Cloud:

    python3 -m unittest discover -s python/tests

Bauen und installieren mit dem Sailfish-SDK:

    mkdir -p build-aarch64 && cd build-aarch64
    sfdk -c target=SailfishOS-5.1.0.11-aarch64 build ..
    ../deploy.sh

`deploy.sh` braucht den Entwicklermodus und die Fernverbindung des Telefons. Es fragt nach der
IP-Adresse und zweimal nach dem Passwort des Entwicklermodus.

## Entstehung
Den Code hat überwiegend Claude geschrieben, ein KI-Modell von Anthropic. Der Entwickler hat
ihn auf einem Telefon mit einem echten Roboter getestet.

## Lizenz und Dank
MIT, siehe [LICENSE](LICENSE). Die Lizenzen der mitgelieferten Pakete liegen in
`python/vendor/LICENSES` und in der Bibliothek.

Der Zugriff auf die Cloud beruht auf
[dreame-vacuum](https://github.com/Tasshack/dreame-vacuum) von Tasshack (MIT). Danke für die
Arbeit, die darin steckt!

„Dreame“ und „Dreamehome“ sind Namen ihrer jeweiligen Inhaber und werden nur verwendet, um zu
beschreiben, womit diese App arbeitet.
