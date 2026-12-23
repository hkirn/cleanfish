#!/usr/bin/env python3
"""Fill translations/cleanfish-de.ts with the German texts below.

Run lupdate first (see AGENTS.md). Exit code 1 = a text has no translation.
"""

import pathlib
import sys
import xml.etree.ElementTree as ET

DE = {
    "Sweeping":
        "Saugt",
    "Mopping":
        "Wischt",
    "Sweeping and mopping":
        "Saugt und wischt",
    "Idle":
        "Bereit",
    "Paused":
        "Pausiert",
    "Error":
        "Fehler",
    "Returning to the station":
        "Fährt zur Station",
    "Charging":
        "Lädt",
    "Drying the mops":
        "Trocknet die Mopps",
    "Washing the mops":
        "Wäscht die Mopps",
    "Washing paused":
        "Waschen pausiert",
    "Returning to wash the mops":
        "Fährt zum Moppwaschen",
    "Mapping":
        "Erstellt eine Karte",
    "Fully charged":
        "Vollständig geladen",
    "Updating the firmware":
        "Aktualisiert die Firmware",
    "Returning to attach the mops":
        "Fährt zurück, um die Mopps anzubringen",
    "Returning to remove the mops":
        "Fährt zurück, um die Mopps abzulegen",
    "Checking the water":
        "Prüft das Wasser",
    "Filling up water":
        "Füllt Wasser nach",
    "Emptying the dust box":
        "Saugt den Staubbehälter ab",
    "Returning to empty the dust box":
        "Fährt zum Absaugen",
    "Remote control":
        "Fernsteuerung",
    "Smart charging":
        "Intelligentes Laden",
    "Second cleaning":
        "Zweite Reinigung",
    "Spot cleaning":
        "Punktreinigung",
    "Waiting for a task":
        "Wartet auf einen Auftrag",
    "Cleaning the station":
        "Stationsreinigung",
    "Returning to drain":
        "Fährt zum Abpumpen",
    "Draining":
        "Pumpt Wasser ab",
    "Draining water":
        "Pumpt Wasser automatisch ab",
    "Emptying":
        "Leert den Behälter",
    "Drying the dust bag":
        "Trocknet den Staubbeutel",
    "Drying the dust bag paused":
        "Trocknen des Staubbeutels pausiert",
    "Running a shortcut":
        "Führt eine Kurzwahl aus",
    "Changing the mops":
        "Wechselt die Mopps",
    "Attaching the mops":
        "Bringt die Mopps an",
    "Removing the mops":
        "Legt die Mopps ab",
    "Entering the station":
        "Fährt in die Station",
    "Leaving the station":
        "Verlässt die Station",
    "Not charging":
        "Lädt nicht",
    "Returning to charge":
        "Fährt zum Laden",
    "Returning to dry the mops":
        "Fährt zum Mopptrocknen",
    "Quiet":
        "Leise",
    "Standard":
        "Standard",
    "Strong":
        "Stark",
    "Turbo":
        "Turbo",
    "Main brush":
        "Hauptbürste",
    "Side brush":
        "Seitenbürste",
    "Filter":
        "Filter",
    "Sensors":
        "Sensoren",
    "Mop pads":
        "Mopp-Pads",
    "Wheels are in the air":
        "Räder hängen in der Luft",
    "Check the cliff sensors":
        "Absturzsensoren prüfen",
    "Bumper is stuck":
        "Stoßfänger klemmt",
    "Robot is tilted":
        "Roboter steht schräg",
    "Dust box is missing":
        "Staubbehälter fehlt",
    "Water tank is empty":
        "Wassertank ist leer",
    "Dust box is full":
        "Staubbehälter ist voll",
    "Main brush is blocked":
        "Hauptbürste ist blockiert",
    "Left wheel is blocked":
        "Linkes Rad ist blockiert",
    "Right wheel is blocked":
        "Rechtes Rad ist blockiert",
    "Station not found":
        "Station nicht gefunden",
    "Battery is low":
        "Akku ist schwach",
    "Battery is low, switching off":
        "Akku ist schwach, schaltet sich ab",
    "Charging error":
        "Ladefehler",
    "Battery error":
        "Akkufehler",
    "Path is blocked":
        "Weg ist versperrt",
    "Blocked by an obstacle":
        "Durch ein Hindernis blockiert",
    "Filter is blocked or wet":
        "Filter ist verstopft oder nass",
    "Laser sensor error":
        "Fehler am Lasersensor",
    "Laser sensor is blocked":
        "Lasersensor ist blockiert",
    "Robot is in a no-go zone":
        "Roboter steht in einer Sperrzone",
    "Target cannot be reached":
        "Ziel ist nicht erreichbar",
    "Remove the mops":
        "Mopps abnehmen",
    "A mop has come off":
        "Ein Mopp hat sich gelöst",
    "A mop does not turn":
        "Ein Mopp dreht sich nicht",
    "Mops could not be attached":
        "Mopps konnten nicht angebracht werden",
    "Check the mops":
        "Sitz der Mopps prüfen",
    "Mops are missing":
        "Mopps fehlen",
    "Mops not detected":
        "Mopps nicht erkannt",
    "Dirty water tank is missing":
        "Schmutzwassertank fehlt",
    "Dirty water tank is full":
        "Schmutzwassertank ist voll",
    "Check the dirty water tank":
        "Schmutzwassertank prüfen",
    "Dirty water tank is blocked":
        "Schmutzwassertank ist verstopft",
    "Dirty water pump error":
        "Fehler an der Schmutzwasserpumpe",
    "Check the clean water tank":
        "Frischwassertank prüfen",
    "Clean water tank is empty":
        "Frischwassertank ist leer",
    "Dust bag is full or the duct is blocked":
        "Staubbeutel ist voll oder der Luftkanal verstopft",
    "Lid of the station is open or the dust bag is missing":
        "Stationsdeckel ist offen oder der Staubbeutel fehlt",
    "Dust bag is full":
        "Staubbeutel ist voll",
    "Clean the washboard":
        "Waschplatte reinigen",
    "Fill up the clean water tank":
        "Frischwassertank auffüllen",
    "Water level in the station is too high":
        "Wasserstand in der Station ist zu hoch",
    "Water level in the washboard is too high":
        "Wasserstand in der Waschplatte ist zu hoch",
    "Washboard does not work":
        "Waschplatte funktioniert nicht",
    "Draining failed":
        "Abpumpen fehlgeschlagen",
    "Washing the mops failed":
        "Moppwäsche fehlgeschlagen",
    "No mops in the station":
        "Keine Mopps in der Station",
    "Station has no power":
        "Station hat keinen Strom",
    "Station error":
        "Fehler an der Station",
    "Could not return to the station":
        "Rückkehr zur Station fehlgeschlagen",
    "Robot is stuck":
        "Roboter hängt fest",
    "Stuck under furniture":
        "Hängt unter Möbeln fest",
    "Stuck in a narrow passage":
        "Hängt in einer engen Stelle fest",
    "Stuck on a threshold":
        "Hängt an einer Schwelle fest",
    "Stuck in a low area":
        "Hängt in einem niedrigen Bereich fest",
    "Stuck on a ramp":
        "Hängt an einer Rampe fest",
    "Stuck at an obstacle":
        "Hängt an einem Hindernis fest",
    "Stuck on a slippery surface":
        "Hängt auf rutschigem Boden fest",
    "Stuck on a carpet":
        "Hängt auf einem Teppich fest",
    "Stuck in a curtain":
        "Hängt an einem Vorhang fest",
    "Floor is slippery":
        "Boden ist rutschig",
    "Internal error of the robot":
        "Interner Fehler des Roboters",
    "Unknown error":
        "Unbekannter Fehler",
    "Unknown warning":
        "Unbekannte Warnung",
    "Sweep":
        "Saugen",
    "Mop":
        "Wischen",
    "Sweep and mop":
        "Saugen und wischen",
    "Mop after sweeping":
        "Wischen nach dem Saugen",
    "Login failed. Please check your credentials and the region. Do not try too often, the server might lock the account.":
        "Anmeldung fehlgeschlagen. Bitte prüfe Zugangsdaten und Region. Versuche es nicht zu oft, sonst sperrt der Server womöglich das Konto.",
    "The login has expired. Please log in again.":
        "Die Anmeldung ist abgelaufen. Bitte melde dich neu an.",
    "There is no robot vacuum in this account.":
        "In diesem Konto gibt es keinen Saugroboter.",
    "No connection to the server.":
        "Keine Verbindung zum Server.",
    "Too many requests. Please wait a while.":
        "Zu viele Anfragen. Bitte warte eine Weile.",
    "The robot does not answer. Is it switched on and online?":
        "Der Roboter antwortet nicht. Ist er eingeschaltet und online?",
    "This is not possible in the current state of the robot.":
        "Das ist im aktuellen Zustand des Roboters nicht möglich.",
    "The robot refused the command.":
        "Der Roboter hat den Befehl abgelehnt.",
    "It is unclear whether the robot received the command. Please check the robot before you try again.":
        "Es ist unklar, ob der Befehl beim Roboter angekommen ist. Bitte sieh nach, bevor du es noch einmal versuchst.",
    "The server reported an error.":
        "Der Server hat einen Fehler gemeldet.",
    "Internal error. See the system log for details.":
        "Interner Fehler. Einzelheiten stehen im Systemprotokoll.",
    "Your login is stored encrypted. After a restart of the phone you have to release it once. Sailfish OS then asks for the device lock.":
        "Deine Anmeldung ist verschlüsselt gespeichert. Nach einem Neustart des Telefons musst du sie einmal freigeben. Sailfish OS fragt dann nach der Gerätesperre.",
    "The saved login was not released. Try again or log in with your password.":
        "Die gespeicherte Anmeldung wurde nicht freigegeben. Versuche es noch einmal oder melde dich mit deinem Passwort an.",
    "The login could not be saved. You have to log in again after closing the app.":
        "Die Anmeldung konnte nicht gespeichert werden. Nach dem Schließen der App musst du dich neu anmelden.",
    "The saved login could not be deleted. The app does not use it any more.":
        "Die gespeicherte Anmeldung konnte nicht gelöscht werden. Die App verwendet sie nicht mehr.",
    "Starting the cleaning":
        "Reinigung wird gestartet",
    "Use saved login":
        "Gespeicherte Anmeldung verwenden",
    "Logging in…":
        "Anmelden …",
    "Try with a demo robot":
        "Mit Demo-Roboter ausprobieren",
    "Log in":
        "Anmelden",
    "Log out":
        "Abmelden",
    "Use the account of the Dreamehome app.":
        "Verwende das Konto der Dreamehome-App.",
    "E-mail address or phone number":
        "E-Mail-Adresse oder Telefonnummer",
    "Region":
        "Region",
    "Europe":
        "Europa",
    "USA":
        "USA",
    "Singapore":
        "Singapur",
    "Russia":
        "Russland",
    "China":
        "China",
    "Stay logged in":
        "Angemeldet bleiben",
    "Stores the login encrypted in Sailfish Secrets, but never your password.":
        "Speichert die Anmeldung verschlüsselt in Sailfish Secrets, aber nie dein Passwort.",
    "About":
        "Info",
    "Settings":
        "Einstellungen",
    "Licenses":
        "Lizenzen",
    "Refresh":
        "Aktualisieren",
    "Choose robot":
        "Roboter wählen",
    "Unofficial app for robot vacuums of the Dreamehome cloud, not affiliated with Dreame.":
        "Inoffizielle App für Saugroboter der Dreamehome-Cloud, nicht mit Dreame verbunden.",
    "Robot":
        "Roboter",
    "Model":
        "Modell",
    "Firmware":
        "Firmware",
    "Software":
        "Software",
    "Open project website":
        "Projektseite öffnen",
    "License text not available.":
        "Lizenztext nicht verfügbar.",
    "Refresh automatically":
        "Automatisch aktualisieren",
    "Only while the app is visible":
        "Nur solange die App sichtbar ist",
    "every %1 seconds":
        "alle %1 Sekunden",
    "Time to cancel before starting":
        "Bedenkzeit vor dem Start",
    "A new cleaning of the whole home only starts after a few seconds. Continuing a paused one is not delayed.":
        "Eine neue Reinigung der ganzen Wohnung beginnt erst nach einigen Sekunden. Das Fortsetzen nach einer Pause wird nicht verzögert.",
    "Consumables":
        "Verschleißteile",
    "%1 of operation left":
        "noch %1 Betriebszeit",
    "Consumables: %1 %2 %":
        "Verschleißteile: %1 %2 %",
    "Offline":
        "Offline",
    "As of %1":
        "Stand %1",
    "Reading status…":
        "Status wird gelesen …",
    "Error %1: %2":
        "Fehler %1: %2",
    "Battery %1":
        "Akku %1",
    "Pause":
        "Pause",
    "Continue":
        "Weiter",
    "Start":
        "Start",
    "Stop":
        "Stopp",
    "To station":
        "Station",
    "Locate":
        "Orten",
    "Area":
        "Fläche",
    "Duration":
        "Dauer",
    "Mode":
        "Modus",
    "Suction":
        "Saugstufe",
    "Mop station":
        "Mopp-Station",
}

path = pathlib.Path(__file__).resolve().parents[1] / "translations" / "cleanfish-de.ts"
tree = ET.parse(path)
sources = []
for message in tree.getroot().iter("message"):
    source, translation = message.find("source").text, message.find("translation")
    sources.append(source)
    if source in DE:
        translation.text = DE[source]
        translation.attrib.pop("type", None)
tree.write(path, encoding="utf-8", xml_declaration=True)
missing = [s for s in sources if s not in DE]
print("missing:", missing or "none")
print("unused:", sorted(set(DE) - set(sources)) or "none")
sys.exit(bool(missing))
