import requests
import textwrap

BASE_URL = "https://api.tvmaze.com"
OMDB_API_KEY = "31b29b3e"


def print_header(titel):
    print("\n" + "=" * 60)
    print(titel)
    print("=" * 60)


def print_wrapped(tekst, breedte=70):
    if not tekst:
        return
    tekst = tekst.replace("<p>", "").replace("</p>", "")
    tekst = tekst.replace("<b>", "").replace("</b>", "")
    tekst = tekst.replace("<i>", "").replace("</i>", "")
    wrapped = textwrap.fill(tekst, width=breedte)
    print(wrapped)


def vraag_int(prompt, min_value=None, max_value=None):
    while True:
        invoer = input(prompt).strip()
        if invoer == "":
            print("Ongeldige invoer. Lege invoer is niet toegestaan.")
            continue
        try:
            getal = int(invoer)
        except ValueError:
            print("Voer een geldig getal in.")
            continue
        if min_value is not None and getal < min_value:
            print("Het getal moet minimaal", min_value, "zijn.")
            continue
        if max_value is not None and getal > max_value:
            print("Het getal mag maximaal", max_value, "zijn.")
            continue
        return getal


def zoek_series_bij_api(zoekterm):
    url = BASE_URL + "/search/shows"
    params = {"q": zoekterm}
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as fout:
        print("Fout bij het ophalen van zoekresultaten:", fout)
        return []
    return response.json()


def haal_details_op(show_id):
    url = BASE_URL + "/shows/" + str(show_id)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as fout:
        print("Fout bij het ophalen van details:", fout)
        return None
    return response.json()


def haal_afleveringen_op(show_id):
    url = BASE_URL + "/shows/" + str(show_id) + "/episodes"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as fout:
        print("Fout bij het ophalen van afleveringen:", fout)
        return []
    return response.json()


def haal_tv_gids_op(datum_string, land_code="NL"):
    url = BASE_URL + "/schedule"
    params = {"country": land_code, "date": datum_string}
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as fout:
        print("Fout bij het ophalen van de tv-gids:", fout)
        return []
    return response.json()


def haal_omdb_details_op(titel):
    params = {"apikey": OMDB_API_KEY, "t": titel}
    try:
        response = requests.get("https://www.omdbapi.com/", params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as fout:
        print("Fout bij het ophalen van OMDb-gegevens:", fout)
        return None
    data = response.json()
    if data.get("Response") == "False":
        print("Geen gegevens gevonden:", data.get("Error", "Onbekende fout"))
        return None
    return data


def zoek_op_titel():
    print_header("Zoeken op titel")
    zoekterm = input("Voer een (deel van een) serietitel in: ").strip()
    if zoekterm == "":
        print("Lege invoer. Zoeken wordt afgebroken.")
        return
    resultaten = zoek_series_bij_api(zoekterm)
    if len(resultaten) == 0:
        print("Geen resultaten gevonden.")
        return
    max_aantal = min(10, len(resultaten))
    print("\nGevonden series (maximaal", max_aantal, "):")
    for index in range(max_aantal):
        item = resultaten[index]
        show = item.get("show", {})
        naam = show.get("name", "Onbekende titel")
        premiered = show.get("premiered", "")
        jaar = premiered[0:4] if premiered else "????"
        summary = show.get("summary", "")
        print("\n[" + str(index + 1) + "]", naam, "(" + jaar + ")")
        print_wrapped(summary, 70)
    print("\n[0] Terug naar hoofdmenu")
    keuze = vraag_int("Kies een nummer voor meer details (0-" + str(max_aantal) + "): ", 0, max_aantal)
    if keuze == 0:
        return
    gekozen_show = resultaten[keuze - 1].get("show", {})
    toon_details(gekozen_show)


def toon_details(show):
    print_header("Details van serie")
    show_id = show.get("id")
    naam = show.get("name", "Onbekende titel")
    genres = show.get("genres", [])
    rating_dict = show.get("rating") or {}
    rating = rating_dict.get("average")
    premiered = show.get("premiered", "")
    site = show.get("officialSite")
    summary = show.get("summary", "")
    print("Titel      :", naam)
    if premiered:
        print("Gestart    :", premiered)
    if genres:
        print("Genres     :", ", ".join(genres))
    if rating is not None:
        print("Rating     :", rating)
    if site:
        print("Website    :", site)
    if summary:
        print("\nSamenvatting:")
        print_wrapped(summary, 70)
    if show_id is None:
        print("\nGeen afleveringsinformatie beschikbaar.")
        return
    afleveringen = haal_afleveringen_op(show_id)
    if len(afleveringen) == 0:
        print("\nGeen afleveringen gevonden.")
        return
    print("\nTotaal aantal afleveringen:", len(afleveringen))
    eerste = afleveringen[0]
    laatste = afleveringen[-1]
    print("\nEerste aflevering:")
    print("Seizoen", eerste.get("season"),
          "Aflevering", eerste.get("number"),
          "-", eerste.get("name"),
          "(uitzenddatum:", eerste.get("airdate"), ")")
    print("Laatste bekende aflevering:")
    print("Seizoen", laatste.get("season"),
          "Aflevering", laatste.get("number"),
          "-", laatste.get("name"),
          "(uitzenddatum:", laatste.get("airdate"), ")")


def bekijk_tv_gids():
    print_header("Series op tv (NL)")
    datum = input("Voer een datum in (YYYY-MM-DD): ").strip()
    if datum == "":
        print("Lege invoer. Tv-gids wordt afgebroken.")
        return
    gids_items = haal_tv_gids_op(datum, "NL")
    if len(gids_items) == 0:
        print("Geen uitzendingen gevonden voor deze datum.")
        return
    max_aantal = min(10, len(gids_items))
    print("\nEerste", max_aantal, "uitzendingen op", datum, ":\n")
    for index in range(max_aantal):
        item = gids_items[index]
        show = item.get("show", {})
        naam = show.get("name", "Onbekende titel")
        airtime = item.get("airtime", "??:??")
        network_dict = show.get("network") or {}
        zender = network_dict.get("name", "Onbekende zender")
        print("[" + str(index + 1) + "]", airtime, "-", naam, "(zender:", zender + ")")
    print("\n[0] Terug naar hoofdmenu")
    keuze = vraag_int("Kies een nummer om details te zien (0-" + str(max_aantal) + "): ", 0, max_aantal)
    if keuze == 0:
        return
    gekozen_show = gids_items[keuze - 1].get("show", {})
    toon_details(gekozen_show)


def zoek_imdb_score():
    print_header("IMDb-scores opzoeken")
    titel = input("Voer een film- of serietitel in: ").strip()
    if titel == "":
        print("Lege invoer. Zoeken wordt afgebroken.")
        return
    data = haal_omdb_details_op(titel)
    if not data:
        return
    print("\nTitel      :", data.get("Title", "Onbekend"))
    print("Jaar       :", data.get("Year", "Onbekend"))
    print("Type       :", data.get("Type", "Onbekend"))
    print("Genre      :", data.get("Genre", "Onbekend"))
    print("Regisseur  :", data.get("Director", "Onbekend"))
    print("IMDb-score :", data.get("imdbRating", "Onbekend"))
    ratings = data.get("Ratings", [])
    rotten = "Onbekend"
    for r in ratings:
        if r.get("Source") == "Rotten Tomatoes":
            rotten = r.get("Value")
            break
    print("Rotten Tomatoes:", rotten)


def hoofdmenu():
    while True:
        print_header("PyMovies / PySeries - Hoofdmenu")
        print("1. Zoeken op titel (series)")
        print("2. Bekijk tv-gids (NL)")
        print("3. IMDb-scores opzoeken")
        print("4. Afsluiten")
        keuze = input("Voer je keuze in (1-4): ").strip()
        if keuze == "1":
            zoek_op_titel()
        elif keuze == "2":
            bekijk_tv_gids()
        elif keuze == "3":
            zoek_imdb_score()
        elif keuze == "4":
            print("Tot ziens!")
            break
        else:
            print("Ongeldige keuze.")


if __name__ == "__main__":
    hoofdmenu()
