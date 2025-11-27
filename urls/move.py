import asyncio
import aiohttp
import os
import glob
import re
from concurrent.futures import ThreadPoolExecutor
from pyppeteer import launch
from pyppeteer_stealth import stealth
from datetime import datetime
import time
import logging
from urllib.parse import urljoin, urlparse
from typing import List, Optional, Set

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

german_cities_400 = [
    {"name": "Berlin", "population": 3664088},
    {"name": "Hamburg", "population": 1852478},
    {"name": "München", "population": 1487708},
    {"name": "Köln", "population": 1083498},
    {"name": "Frankfurt am Main", "population": 759224},
    {"name": "Stuttgart", "population": 630305},
    {"name": "Düsseldorf", "population": 619477},
    {"name": "Leipzig", "population": 601866},
    {"name": "Dortmund", "population": 586852},
    {"name": "Essen", "population": 579432},
    {"name": "Bremen", "population": 563290},
    {"name": "Dresden", "population": 554649},
    {"name": "Hannover", "population": 534049},
    {"name": "Nürnberg", "population": 510632},
    {"name": "Duisburg", "population": 495885},
    {"name": "Bochum", "population": 364628},
    {"name": "Wuppertal", "population": 354382},
    {"name": "Bielefeld", "population": 334195},
    {"name": "Bonn", "population": 327258},
    {"name": "Münster", "population": 315293},
    {"name": "Karlsruhe", "population": 306502},
    {"name": "Mannheim", "population": 309370},
    {"name": "Augsburg", "population": 295135},
    {"name": "Wiesbaden", "population": 278342},
    {"name": "Gelsenkirchen", "population": 259645},
    {"name": "Mönchengladbach", "population": 259996},
    {"name": "Braunschweig", "population": 248292},
    {"name": "Kiel", "population": 246243},
    {"name": "Chemnitz", "population": 243521},
    {"name": "Aachen", "population": 245885},
    {"name": "Halle (Saale)", "population": 238061},
    {"name": "Magdeburg", "population": 235775},
    {"name": "Freiburg im Breisgau", "population": 230940},
    {"name": "Krefeld", "population": 226844},
    {"name": "Lübeck", "population": 216530},
    {"name": "Oberhausen", "population": 210216},
    {"name": "Erfurt", "population": 213692},
    {"name": "Mainz", "population": 217118},
    {"name": "Rostock", "population": 208400},
    {"name": "Kassel", "population": 201048},
    {"name": "Hagen", "population": 188814},
    {"name": "Hamm", "population": 179238},
    {"name": "Saarbrücken", "population": 179634},
    {"name": "Mülheim an der Ruhr", "population": 170921},
    {"name": "Potsdam", "population": 182112},
    {"name": "Ludwigshafen am Rhein", "population": 172253},
    {"name": "Oldenburg", "population": 168210},
    {"name": "Leverkusen", "population": 163838},
    {"name": "Osnabrück", "population": 164374},
    {"name": "Solingen", "population": 159360},
    {"name": "Heidelberg", "population": 158741},
    {"name": "Herne", "population": 156621},
    {"name": "Neuss", "population": 154139},
    {"name": "Darmstadt", "population": 159878},
    {"name": "Paderborn", "population": 152531},
    {"name": "Regensburg", "population": 152610},
    {"name": "Ingolstadt", "population": 136952},
    {"name": "Würzburg", "population": 127810},
    {"name": "Fürth", "population": 128497},
    {"name": "Wolfsburg", "population": 124151},
    {"name": "Ulm", "population": 126405},
    {"name": "Offenbach am Main", "population": 130280},
    {"name": "Heilbronn", "population": 126458},
    {"name": "Pforzheim", "population": 125542},
    {"name": "Göttingen", "population": 118911},
    {"name": "Bottrop", "population": 117383},
    {"name": "Trier", "population": 110636},
    {"name": "Recklinghausen", "population": 111734},
    {"name": "Reutlingen", "population": 115762},
    {"name": "Bremerhaven", "population": 113634},
    {"name": "Koblenz", "population": 114024},
    {"name": "Bergisch Gladbach", "population": 111966},
    {"name": "Jena", "population": 111407},
    {"name": "Remscheid", "population": 112613},
    {"name": "Erlangen", "population": 112385},
    {"name": "Moers", "population": 103725},
    {"name": "Siegen", "population": 102355},
    {"name": "Hildesheim", "population": 101693},
    {"name": "Salzgitter", "population": 104548},
    {"name": "Cottbus", "population": 99678},
    {"name": "Gütersloh", "population": 100664},
    {"name": "Kaiserslautern", "population": 99662},
    {"name": "Schwerin", "population": 95609},
    {"name": "Witten", "population": 95876},
    {"name": "Hanau", "population": 96846},
    {"name": "Esslingen am Neckar", "population": 92717},
    {"name": "Ludwigsburg", "population": 93358},
    {"name": "Iserlohn", "population": 92148},
    {"name": "Düren", "population": 91586},
    {"name": "Tübingen", "population": 91123},
    {"name": "Flensburg", "population": 91864},
    {"name": "Gießen", "population": 93629},
    {"name": "Zwickau", "population": 87654},
    {"name": "Ratingen", "population": 86506},
    {"name": "Lünen", "population": 85972},
    {"name": "Villingen-Schwenningen", "population": 85686},
    {"name": "Konstanz", "population": 84736},
    {"name": "Marl", "population": 84195},
    {"name": "Worms", "population": 83447},
    {"name": "Velbert", "population": 81589},
    {"name": "Minden", "population": 81575},
    {"name": "Dessau-Roßlau", "population": 79654},
    {"name": "Neumünster", "population": 79487},
    {"name": "Norderstedt", "population": 79149},
    {"name": "Delmenhorst", "population": 77519},
    {"name": "Bamberg", "population": 76700},
    {"name": "Viersen", "population": 77183},
    {"name": "Rheine", "population": 76115},
    {"name": "Marburg", "population": 76361},
    {"name": "Lüneburg", "population": 75599},
    {"name": "Troisdorf", "population": 75555},
    {"name": "Bayreuth", "population": 74048},
    {"name": "Dorsten", "population": 74155},
    {"name": "Detmold", "population": 73934},
    {"name": "Castrop-Rauxel", "population": 73598},
    {"name": "Arnsberg", "population": 73487},
    {"name": "Landshut", "population": 73153},
    {"name": "Brandenburg an der Havel", "population": 72404},
    {"name": "Bocholt", "population": 71142},
    {"name": "Aschaffenburg", "population": 71006},
    {"name": "Celle", "population": 69785},
    {"name": "Kempten (Allgäu)", "population": 68907},
    {"name": "Fulda", "population": 67980},
    {"name": "Lippstadt", "population": 67787},
    {"name": "Dinslaken", "population": 67022},
    {"name": "Aalen", "population": 67816},
    {"name": "Kerpen", "population": 66462},
    {"name": "Herford", "population": 66434},
    {"name": "Rüsselsheim am Main", "population": 65920},
    {"name": "Weimar", "population": 65090},
    {"name": "Plauen", "population": 64997},
    {"name": "Sindelfingen", "population": 64595},
    {"name": "Neuwied", "population": 64581},
    {"name": "Dormagen", "population": 64237},
    {"name": "Neubrandenburg", "population": 63772},
    {"name": "Grevenbroich", "population": 63734},
    {"name": "Rosenheim", "population": 63591},
    {"name": "Herten", "population": 62990},
    {"name": "Bergheim", "population": 62578},
    {"name": "Schwäbisch Gmünd", "population": 61816},
    {"name": "Garbsen", "population": 61349},
    {"name": "Friedrichshafen", "population": 61239},
    {"name": "Wesel", "population": 60633},
    {"name": "Hürth", "population": 60071},
    {"name": "Offenburg", "population": 60103},
    {"name": "Stralsund", "population": 59363},
    {"name": "Greifswald", "population": 59332},
    {"name": "Langenfeld (Rheinland)", "population": 59177},
    {"name": "Neu-Ulm", "population": 58613},
    {"name": "Unna", "population": 58526},
    {"name": "Euskirchen", "population": 58488},
    {"name": "Frankfurt (Oder)", "population": 58018},
    {"name": "Göppingen", "population": 57836},
    {"name": "Hameln", "population": 57342},
    {"name": "Stolberg (Rheinland)", "population": 56776},
    {"name": "Meerbusch", "population": 56559},
    {"name": "Eschweiler", "population": 55911},
    {"name": "Görlitz", "population": 55938},
    {"name": "Sankt Augustin", "population": 55642},
    {"name": "Hilden", "population": 55589},
    {"name": "Waiblingen", "population": 55449},
    {"name": "Baden-Baden", "population": 55449},
    {"name": "Lingen (Ems)", "population": 55353},
    {"name": "Langenhagen", "population": 55203},
    {"name": "Nordhorn", "population": 55135},
    {"name": "Hattingen", "population": 54849},
    {"name": "Bad Homburg vor der Höhe", "population": 54222},
    {"name": "Bad Salzuflen", "population": 54117},
    {"name": "Schweinfurt", "population": 54032},
    {"name": "Pulheim", "population": 54029},
    {"name": "Neustadt an der Weinstraße", "population": 53484},
    {"name": "Wetzlar", "population": 53331},
    {"name": "Passau", "population": 52869},
    {"name": "Menden (Sauerland)", "population": 52510},
    {"name": "Ahlen", "population": 52312},
    {"name": "Kleve", "population": 52142},
    {"name": "Frechen", "population": 52027},
    {"name": "Wolfenbüttel", "population": 52029},
    {"name": "Ibbenbüren", "population": 51787},
    {"name": "Bad Kreuznach", "population": 51528},
    {"name": "Gummersbach", "population": 51112},
    {"name": "Ravensburg", "population": 50798},
    {"name": "Speyer", "population": 50741},
    {"name": "Willich", "population": 50699},
    {"name": "Rheda-Wiedenbrück", "population": 48621},
    {"name": "Böblingen", "population": 50461},
    {"name": "Peine", "population": 49987},
    {"name": "Elmshorn", "population": 49955},
    {"name": "Lörrach", "population": 49504},
    {"name": "Erkrath", "population": 49418},
    {"name": "Bornheim", "population": 49333},
    {"name": "Cuxhaven", "population": 49291},
    {"name": "Straubing", "population": 47794},
    {"name": "Soest", "population": 47663},
    {"name": "Stade", "population": 47633},
    {"name": "Meppen", "population": 35363},
    {"name": "Kehl", "population": 37193},
    {"name": "Melle", "population": 46773},
    {"name": "Oberursel (Taunus)", "population": 46926},
    {"name": "Hof", "population": 45825},
    {"name": "Filderstadt", "population": 46260},
    {"name": "Gotha", "population": 45928},
    {"name": "Bünde", "population": 45420},
    {"name": "Dülmen", "population": 46100},
    {"name": "Bietigheim-Bissingen", "population": 43246},
    {"name": "Nettetal", "population": 42451},
    {"name": "Schwabach", "population": 41057},
    {"name": "Brühl", "population": 44143},
    {"name": "Albstadt", "population": 45212},
    {"name": "Weinheim", "population": 45356},
    {"name": "Erftstadt", "population": 50312},
    {"name": "Rottenburg am Neckar", "population": 43689},
    {"name": "Kaufbeuren", "population": 44193},
    {"name": "Neunkirchen", "population": 46134},
    {"name": "Kirchheim unter Teck", "population": 40867},
    {"name": "Wismar", "population": 42919},
    {"name": "Laatzen", "population": 41622},
    {"name": "Borken", "population": 43296},
    {"name": "Freising", "population": 48500},
    {"name": "Memmingen", "population": 44100},
    {"name": "Kaarst", "population": 43924},
    {"name": "Bensheim", "population": 40884},
    {"name": "Weiden in der Oberpfalz", "population": 42743},
    {"name": "Landau in der Pfalz", "population": 46733},
    {"name": "Dachau", "population": 47500},
    {"name": "Fellbach", "population": 45671},
    {"name": "Fulda", "population": 67980},
    {"name": "Bitterfeld-Wolfen", "population": 39132},
    {"name": "Singen (Hohentwiel)", "population": 48133},
    {"name": "Hemer", "population": 34112},
    {"name": "Löhne", "population": 40511},
    {"name": "Schorndorf", "population": 39465},
    {"name": "Oranienburg", "population": 46215},
    {"name": "Gifhorn", "population": 42879},
    {"name": "Stendal", "population": 38902},
    {"name": "Mechernich", "population": 27891},
    {"name": "Wernigerode", "population": 32275},
    {"name": "Barsinghausen", "population": 34262},
    {"name": "Nürtingen", "population": 41093},
    {"name": "Lehrte", "population": 44000},
    {"name": "Hoyerswerda", "population": 31845},
    {"name": "Andernach", "population": 30113},
    {"name": "Biberach an der Riß", "population": 33332},
    {"name": "Pirna", "population": 38061},
    {"name": "Königswinter", "population": 41124},
    {"name": "Crailsheim", "population": 34839},
    {"name": "Backnang", "population": 37239},
    {"name": "Wesseling", "population": 37787},
    {"name": "Limburg an der Lahn", "population": 35880},
    {"name": "Schwäbisch Hall", "population": 40838},
    {"name": "Weißwasser", "population": 15550},
    {"name": "Germering", "population": 41069},
    {"name": "Heinsberg", "population": 41640},
    {"name": "Amberg", "population": 42207},
    {"name": "Neustadt am Rübenberge", "population": 44435},
    {"name": "Waltrop", "population": 29552},
    {"name": "Goslar", "population": 50753},
    {"name": "Geldern", "population": 34372},
    {"name": "Rheinfelden (Baden)", "population": 32969},
    {"name": "Bad Oeynhausen", "population": 48647},
    {"name": "Bühl", "population": 29234},
    {"name": "Plettenberg", "population": 25226},
    {"name": "Riesa", "population": 29284},
    {"name": "Vechta", "population": 32805},
    {"name": "Emmendingen", "population": 28333},
    {"name": "Tuttlingen", "population": 36133},
    {"name": "Werne", "population": 29503},
    {"name": "Leinfelden-Echterdingen", "population": 40223},
    {"name": "Sankt Ingbert", "population": 35232},
    {"name": "Maintal", "population": 39546},
    {"name": "Ahaus", "population": 39375},
    {"name": "Cham", "population": 16953},
    {"name": "Schwedt", "population": 29747},
    {"name": "Balingen", "population": 34453},
    {"name": "Friedberg", "population": 29921},
    {"name": "Mörfelden-Walldorf", "population": 34880},
    {"name": "Würselen", "population": 38681},
    {"name": "Ettlingen", "population": 39313},
    {"name": "Bückeburg", "population": 19466},
    {"name": "Gevelsberg", "population": 31093},
    {"name": "Sprockhövel", "population": 24883},
    {"name": "Rosenfeld", "population": 6350},
    {"name": "Bad Vilbel", "population": 34118},
    {"name": "Hennef (Sieg)", "population": 47797},
    {"name": "Hofheim am Taunus", "population": 39582},
    {"name": "Völklingen", "population": 38916},
    {"name": "Lohmar", "population": 30884},
    {"name": "Osterholz-Scharmbeck", "population": 30298},
    {"name": "Nordhausen", "population": 41679},
    {"name": "Mühlheim am Main", "population": 29127},
    {"name": "Niederkassel", "population": 38647},
    {"name": "Bretten", "population": 29592},
    {"name": "Springe", "population": 28882},
    {"name": "Kelkheim (Taunus)", "population": 28944},
    {"name": "Schwelm", "population": 28510},
    {"name": "Rinteln", "population": 25236},
    {"name": "Schloss Holte-Stukenbrock", "population": 27119},
    {"name": "Pfaffenhofen an der Ilm", "population": 26257},
    {"name": "Schönebeck", "population": 30983},
    {"name": "Eisleben", "population": 23347},
    {"name": "Winnenden", "population": 28334},
    {"name": "Bad Nauheim", "population": 32199},
    {"name": "Überlingen", "population": 22534},
    {"name": "Idar-Oberstein", "population": 28334},
    {"name": "Lüdenscheid", "population": 71986},
    {"name": "Nagold", "population": 22609},
    {"name": "Schwanewede", "population": 20426},
    {"name": "Wallenhorst", "population": 22712},
    {"name": "Schleswig", "population": 25112},
    {"name": "Ottobrunn", "population": 21914},
    {"name": "Meißen", "population": 28080},
    {"name": "Wegberg", "population": 27968},
    {"name": "Warburg", "population": 23376},
    {"name": "Hattersheim am Main", "population": 27829},
    {"name": "Baunatal", "population": 27804},
    {"name": "Haltern am See", "population": 37750},
    {"name": "Wetter (Ruhr)", "population": 27067},
    {"name": "Aschersleben", "population": 27416},
    {"name": "Cloppenburg", "population": 35983},
    {"name": "Ilmenau", "population": 38929},
    {"name": "Wiesloch", "population": 26658},
    {"name": "Lauf an der Pegnitz", "population": 26252},
    {"name": "Waldshut-Tiengen", "population": 23544},
    {"name": "Werl", "population": 24712},
    {"name": "Winsen (Luhe)", "population": 35321},
    {"name": "Ehingen", "population": 26252},
    {"name": "Taunusstein", "population": 30494},
    {"name": "Mühlacker", "population": 26031},
    {"name": "Jülich", "population": 33219},
    {"name": "Bad Hersfeld", "population": 30117},
    {"name": "Beckum", "population": 36527},
    {"name": "Höxter", "population": 28740},
    {"name": "Selm", "population": 27062},
    {"name": "Helmstedt", "population": 25306},
    {"name": "Eckernförde", "population": 21568},
    {"name": "Sundern", "population": 27737},
    {"name": "Homburg", "population": 41808},
    {"name": "St. Wendel", "population": 25759},
    {"name": "Olpe", "population": 24724},
    {"name": "Grimma", "population": 28218},
    {"name": "Marktoberdorf", "population": 18568},
    {"name": "Wangen im Allgäu", "population": 27061},
    {"name": "Bad Neuenahr-Ahrweiler", "population": 28089},
    {"name": "Leichlingen", "population": 28031},
    {"name": "Bad Zwischenahn", "population": 29324},
    {"name": "Westerstede", "population": 22956},
    {"name": "Merseburg", "population": 33873},
    {"name": "Ennepetal", "population": 30364},
    {"name": "Coesfeld", "population": 36714},
    {"name": "Sehnde", "population": 24128},
    {"name": "Kornwestheim", "population": 33801},
    {"name": "Herzogenrath", "population": 46567},
    {"name": "Waldkraiburg", "population": 23166},
    {"name": "Riedstadt", "population": 23914},
    {"name": "Rösrath", "population": 28375},
    {"name": "Schöningen", "population": 11322},
    {"name": "Wülfrath", "population": 21098},
    {"name": "Steinfurt", "population": 34890},
    {"name": "Wittmund", "population": 20442},
    {"name": "Burgdorf", "population": 30420},
    {"name": "Harsewinkel", "population": 25329},
    {"name": "Lennestadt", "population": 25329},
    {"name": "Neuruppin", "population": 30733},
    {"name": "Einbeck", "population": 30733},
    {"name": "Geesthacht", "population": 30294},
    {"name": "Wegscheid", "population": 5399},
    {"name": "Schramberg", "population": 21385},
    {"name": "Bad Honnef", "population": 25761},
    {"name": "Merzig", "population": 29989},
    {"name": "Heiligenhaus", "population": 26315},
    {"name": "Schmallenberg", "population": 24993},
    {"name": "Sondershausen", "population": 21220},
    {"name": "Verden", "population": 27441},
    {"name": "Günzburg", "population": 20567},
    {"name": "Roth", "population": 25194},
    {"name": "Puchheim", "population": 20767},
    {"name": "Reinheim", "population": 16803},
    {"name": "Horb am Neckar", "population": 25194},
    {"name": "Bad Mergentheim", "population": 23482},
    {"name": "Karben", "population": 21889},
    {"name": "Lübbecke", "population": 25638},
    {"name": "Weil am Rhein", "population": 30573},
    {"name": "Waldbröl", "population": 19322},
    {"name": "Radevormwald", "population": 22207},
    {"name": "Tönisvorst", "population": 29789},
    {"name": "Senftenberg", "population": 23567},
    {"name": "Bad Harzburg", "population": 21703},
    {"name": "Mosbach", "population": 23216},
    {"name": "Wittenberge", "population": 17045},
    {"name": "Zweibrücken", "population": 34193},
    {"name": "Starnberg", "population": 23326},
    {"name": "Gaggenau", "population": 29805},
    {"name": "Haar", "population": 21890},
    {"name": "Metzingen", "population": 22011},
    {"name": "Aichach", "population": 21568},
    {"name": "Lichtenfels", "population": 20108},
    {"name": "Sonneberg", "population": 23756},
    {"name": "Lüneburg", "population": 75599},
    {"name": "Radebeul", "population": 33995},
    {"name": "Wermelskirchen", "population": 34532},
    {"name": "Blieskastel", "population": 20567},
    {"name": "Weiterstadt", "population": 26115},
    {"name": "Herdecke", "population": 22534},
    {"name": "Kitzingen", "population": 22011},
    {"name": "Wangen im Allgäu", "population": 27061},
    {"name": "Altenburg", "population": 31569},
    {"name": "Waltrop", "population": 29552},
    {"name": "Schmalkalden", "population": 19466},
    {"name": "Quickborn", "population": 21568},
    {"name": "Werder", "population": 26658},
    {"name": "Hamminkeln", "population": 27220},
    {"name": "Traunreut", "population": 21098},
    {"name": "Heppenheim", "population": 26252},
    {"name": "Westerland", "population": 8923},
    {"name": "Bad Säckingen", "population": 17354}
]
cities = [c["name"] for c in german_cities_400]


# Configuration
CONFIG = {
    "sleep_cookie": 7,
    "sleep_scroll": 5,
    "max_scroll_iterations": 20,
    "max_workers": 4,  # Control concurrent browser instances for city scraping
    "max_email_workers": 4,
    "timeout": 30000,
    "headless": True,
    "gps_shift_increment": 0.024,
    "max_gps_shifts": 3,
    "city_change_delay": 5,
    "drag_timeout": 10000,
    "drag_delay": 4,
    "max_zoom_attempts": 4
}

# Contact-related keywords for finding email addresses
CONTACT_KEYWORDS = [
    'contact', 'kontakt', 'impressum', 'imprint', 'about', 'über-uns',
    'message', 'nachricht', 'write', 'schreiben', 'email', 'e-mail',
    'mail', 'get-in-touch', 'reach', 'connect', 'anfrage'
]

class CityScraper:
    def __init__(self, config: dict):
        self.config = config
        self.session = None
        self.city_links_file = "all_city_links.txt"
        self.all_city_links = set()
        
    async def init_session(self):
        self.session = aiohttp.ClientSession()
        
    async def close_session(self):
        if self.session:
            await self.session.close()

    def extract_gps_from_url(self, url: str) -> tuple:
        """Extract GPS coordinates from Google Maps URL"""
        try:
            pattern = r'@([-]?\d+\.\d+),([-]?\d+\.\d+)'
            match = re.search(pattern, url)
            if match:
                lat = float(match.group(1))
                lng = float(match.group(2))
                return lat, lng
            return None, None
        except Exception as e:
            logger.error(f"Error extracting GPS from URL: {e}")
            return None, None

    async def simulate_drag(self, page, direction: str, drag_distance: int = 300):
        """Simulate dragging the map in a specific direction"""
        try:
            # Get the map container - try multiple selectors
            map_selectors = [
                'div#scene > div.widget-scene > canvas',
                '.widget-scene canvas',
                'canvas',
                '#scene canvas'
            ]
            
            map_element = None
            for selector in map_selectors:
                map_element = await page.querySelector(selector)
                if map_element:
                    break
            
            if not map_element:
                logger.warning("Map element not found for dragging")
                return False

            # Get the bounding box of the map
            bounding_box = await map_element.boundingBox()
            if not bounding_box:
                logger.warning("Could not get map bounding box")
                return False

            # Calculate start point (center of map)
            start_x = bounding_box['x'] + bounding_box['width'] / 2
            start_y = bounding_box['y'] + bounding_box['height'] / 2

            # Calculate end point based on direction
            if direction == "north":
                end_x = start_x
                end_y = start_y - drag_distance
            elif direction == "south":
                end_x = start_x
                end_y = start_y + drag_distance
            elif direction == "east":
                end_x = start_x + drag_distance
                end_y = start_y
            elif direction == "west":
                end_x = start_x - drag_distance
                end_y = start_y
            else:
                logger.warning(f"Invalid direction: {direction}")
                return False

            logger.info(f"Simulating drag {direction}: from ({start_x:.1f}, {start_y:.1f}) to ({end_x:.1f}, {end_y:.1f})")

            # Perform the drag operation
            await page.mouse.move(start_x, start_y)
            await page.mouse.down()
            await asyncio.sleep(0.5)
            await page.mouse.move(end_x, end_y, steps=10)
            await asyncio.sleep(0.5)
            await page.mouse.up()

            await asyncio.sleep(self.config["drag_delay"])
            return True

        except Exception as e:
            logger.error(f"Error simulating drag {direction}: {e}")
            return False

    async def zoom_out_and_in(self, page):
        """Zoom out and then zoom in to refresh the map view"""
        try:
            logger.info("Zooming out and in to refresh map...")
            
            # Method 1: Use keyboard shortcuts for zooming
            # Zoom out with minus key
            await page.keyboard.press('-')
            await asyncio.sleep(1)
            
            # Zoom in with plus key
            await page.keyboard.press('+')
            await asyncio.sleep(1)
            
            logger.info("Zoom out/in completed using keyboard shortcuts")
            return True

        except Exception as e:
            logger.error(f"Error during keyboard zoom out/in: {e}")
            # Fallback method: Use JavaScript to trigger zoom
            try:
                logger.info("Trying JavaScript zoom method...")
                
                # Zoom out by modifying map parameters
                await page.evaluate("""() => {
                    // Try to find Google Maps zoom controls
                    const zoomOutButton = document.querySelector('button[aria-label="Zoom out"]') || 
                                        document.querySelector('[jsaction="zoom.out"]') ||
                                        document.querySelector('.zoom-out');
                    if (zoomOutButton) {
                        zoomOutButton.click();
                        return true;
                    }
                    
                    // Alternative: try to find any zoom-related elements
                    const buttons = document.querySelectorAll('button');
                    for (let button of buttons) {
                        if (button.textContent.includes('-') || button.getAttribute('aria-label')?.includes('Zoom out')) {
                            button.click();
                            return true;
                        }
                    }
                    return false;
                }""")
                
                await asyncio.sleep(1)
                
                # Zoom in
                await page.evaluate("""() => {
                    const zoomInButton = document.querySelector('button[aria-label="Zoom in"]') || 
                                       document.querySelector('[jsaction="zoom.in"]') ||
                                       document.querySelector('.zoom-in');
                    if (zoomInButton) {
                        zoomInButton.click();
                        return true;
                    }
                    
                    const buttons = document.querySelectorAll('button');
                    for (let button of buttons) {
                        if (button.textContent.includes('+') || button.getAttribute('aria-label')?.includes('Zoom in')) {
                            button.click();
                            return true;
                        }
                    }
                    return false;
                }""")
                
                await asyncio.sleep(1)
                logger.info("Zoom out/in completed using JavaScript method")
                return True
                
            except Exception as e2:
                logger.error(f"Error during JavaScript zoom out/in: {e2}")
                return False

    async def return_to_center(self, page, initial_url):
        """Return to the initial center position by reloading the original URL"""
        try:
            if initial_url:
                logger.info("Returning to center by reloading initial URL")
                await page.goto(initial_url, {
                    "waitUntil": "networkidle2", 
                    "timeout": self.config["timeout"]
                })
                await asyncio.sleep(3)
                return True
            return False
        except Exception as e:
            logger.error(f"Error returning to center: {e}")
            return False

    async def wait_for_search_button(self, page, timeout: int = 10000):
        """Wait for the specific search button to appear"""
        try:
            logger.info("Waiting for 'In diesem Gebiet suchen' button...")
            
            # Try multiple selectors for the button
            button_selectors = [
                'button[aria-label="In diesem Gebiet suchen"]',
                'button.NlVald.UUrkN.cDZBKc',
                'button[jsaction="search.refresh"]',
                '//button[contains(., "In diesem Gebiet suchen")]'
            ]
            
            for selector in button_selectors:
                try:
                    if selector.startswith('//'):
                        # XPath selector
                        button = await page.waitForXPath(selector, {'timeout': timeout/len(button_selectors)})
                    else:
                        # CSS selector
                        button = await page.waitForSelector(selector, {'timeout': timeout/len(button_selectors)})
                    
                    if button:
                        logger.info("Found 'In diesem Gebiet suchen' button")
                        return button
                except Exception as e:
                    logger.debug(f"Button not found with selector {selector}: {e}")
                    continue
            
            logger.warning("Search button not found with any selector")
            return None
            
        except Exception as e:
            logger.warning(f"Timeout waiting for search button: {e}")
            return None

    async def perform_search_in_area_with_retry(self, page):
        """Click the 'In diesem Gebiet suchen' button with zoom retry if not found"""
        max_attempts = self.config["max_zoom_attempts"]
        
        for attempt in range(1, max_attempts + 1):
            logger.info(f"Search attempt {attempt}/{max_attempts}")
            
            # Try to find and click the button
            search_success = await self.perform_search_in_area(page)
            
            if search_success:
                return True
            else:
                if attempt < max_attempts:
                    logger.info(f"Search button not found, attempting zoom out/in (attempt {attempt})")
                    zoom_success = await self.zoom_out_and_in(page)
                    if zoom_success:
                        await asyncio.sleep(2)  # Wait for map to stabilize
                        # Try dragging again slightly to trigger the search button
                        await self.simulate_drag(page, "north", 50)
                        await asyncio.sleep(1)
                else:
                    logger.warning(f"All {max_attempts} search attempts failed")
        
        return False

    async def perform_search_in_area(self, page):
        """Click the specific 'In diesem Gebiet suchen' button"""
        try:
            # Find the button using the specific attributes from your HTML
            button_selectors = [
                'button[aria-label="In diesem Gebiet suchen"][jsaction="search.refresh"].NlVald.UUrkN.cDZBKc',
                'button[aria-label="In diesem Gebiet suchen"]',
                'button.NlVald.UUrkN.cDZBKc',
                'button[jsaction="search.refresh"]'
            ]
            
            search_button = None
            for selector in button_selectors:
                try:
                    search_button = await page.waitForSelector(selector, {'timeout': 5000})
                    if search_button:
                        logger.info(f"Found button with selector: {selector}")
                        break
                except Exception as e:
                    logger.debug(f"Button not found with selector {selector}: {e}")
                    continue
            
            if not search_button:
                # Try XPath as fallback
                try:
                    search_button = await page.waitForXPath(
                        '//button[contains(., "In diesem Gebiet suchen")]',
                        {'timeout': 3000}
                    )
                except Exception as e:
                    logger.debug(f"Button not found with XPath: {e}")
            
            if search_button:
                logger.info("Clicking 'In diesem Gebiet suchen' button")
                
                # First check if button is visible and enabled
                is_visible = await search_button.isIntersectingViewport()
                is_enabled = await page.evaluate('(button) => !button.disabled', search_button)
                
                if not is_visible:
                    logger.info("Button not in viewport, scrolling to it")
                    await search_button.scrollIntoView()
                    await asyncio.sleep(1)
                
                if is_enabled:
                    # Try multiple click methods
                    try:
                        # Method 1: Direct click
                        await search_button.click()
                        logger.info("Button clicked successfully")
                        await asyncio.sleep(3)
                        return True
                    except Exception as e:
                        logger.warning(f"Direct click failed: {e}, trying JavaScript click")
                        try:
                            # Method 2: JavaScript click
                            await page.evaluate('(button) => button.click()', search_button)
                            logger.info("Button clicked via JavaScript")
                            await asyncio.sleep(3)
                            return True
                        except Exception as e2:
                            logger.warning(f"JavaScript click failed: {e2}, trying mouse click")
                            try:
                                # Method 3: Mouse click on coordinates
                                box = await search_button.boundingBox()
                                if box:
                                    await page.mouse.click(box['x'] + box['width']/2, box['y'] + box['height']/2)
                                    logger.info("Button clicked via mouse coordinates")
                                    await asyncio.sleep(3)
                                    return True
                            except Exception as e3:
                                logger.error(f"All click methods failed: {e3}")
                                return False
                else:
                    logger.warning("Button is disabled, cannot click")
                    return False
            else:
                logger.warning("Search button not found")
                return False
            
        except Exception as e:
            logger.error(f"Error clicking search button: {e}")
            return False

    async def scroll_results(self, page):
        """Scroll down the results panel and extract links"""
        links = []
        try:
            last_height = 0
            no_change_count = 0
            
            for iteration in range(self.config["max_scroll_iterations"]):
                # Scroll the results panel
                await page.evaluate("""() => {
                    const panel = document.querySelector('div[role="feed"]');
                    if (panel) {
                        panel.scrollBy(0, panel.scrollHeight);
                    }
                }""")
                await asyncio.sleep(self.config["sleep_scroll"])

                # Check if new height loaded
                new_height = await page.evaluate("""() => {
                    const panel = document.querySelector('div[role="feed"]');
                    return panel ? panel.scrollHeight : 0;
                }""")
                
                # Extract links
                current_links = await page.evaluate("""() => {
                    return Array.from(document.querySelectorAll('a.lcr4fd.S9kvJb'))
                        .map(a => a.href)
                        .filter(href => href.startsWith('http'));
                }""")
                
                # Add new links to our collection
                for link in current_links:
                    if link not in links:
                        links.append(link)
                
                logger.info(f"Scroll iteration {iteration + 1}: Found {len(current_links)} links, total: {len(links)}, height: {new_height}")

                # Check if we should stop scrolling
                if new_height == last_height:
                    no_change_count += 1
                    if no_change_count >= 2:
                        logger.info("No new content loaded, stopping scroll")
                        break
                else:
                    no_change_count = 0
                
                last_height = new_height

            return links

        except Exception as e:
            logger.error(f"Error during scrolling: {e}")
            return links

    async def scrape_with_drag_simulation(self, city: str, url: str, page) -> List[str]:
        """Scrape by simulating drag in each direction and searching in the new area"""
        all_links = set()
        directions = ["north", "east", "south", "west"]
        
        initial_url = url  # Store the initial URL for returning to center
        
        try:
            logger.info(f"{city}: Starting drag-based scraping from URL: {url}")

            # Navigate to initial URL
            await page.goto(url, {
                "waitUntil": "networkidle2", 
                "timeout": self.config["timeout"]
            })

            # Decline cookies
            try:
                await page.waitForSelector('button[aria-label="Alle ablehnen"]', timeout=5000)
                await page.click('button[aria-label="Alle ablehnen"]')
                await asyncio.sleep(self.config["sleep_cookie"])
                logger.info(f"{city}: Cookie banner dismissed")
            except Exception as e:
                logger.debug(f"{city}: No cookie banner found: {e}")

            # Do initial scroll to get baseline links
            initial_links = await self.scroll_results(page)
            for link in initial_links:
                if not link.startswith("https://www.google.com/"):
                    all_links.add(link)
            
            logger.info(f"{city}: Initial search found {len(initial_links)} links, {len(all_links)} unique")

            # For each direction, drag 3 times and search
            for direction in directions:
                logger.info(f"{city}: Starting drag simulation in direction: {direction}")
                
                # Return to center only when starting a new direction
                await self.return_to_center(page, initial_url)
                logger.info(f"{city}: Returned to center for new direction: {direction}")
                
                for attempt in range(1, self.config["max_gps_shifts"] + 1):
                    logger.info(f"{city}: {direction} attempt {attempt}")
                    
                    # Simulate drag in the specified direction
                    drag_success = await self.simulate_drag(page, direction)
                    
                    if drag_success:
                        # Wait for search button to appear
                        search_button = await self.wait_for_search_button(page)
                        
                        if search_button:
                            # Perform search in the new area
                            search_success = await self.perform_search_in_area(page)
                        else:
                            # If button not found, try with zoom retry
                            logger.info(f"Search button not found initially, trying with zoom retry")
                            search_success = await self.perform_search_in_area_with_retry(page)
                        
                        if search_success:
                            # Scroll and extract links from new area
                            new_links = await self.scroll_results(page)
                            
                            # Process new links
                            before_count = len(all_links)
                            new_unique_links = 0
                            
                            for link in new_links:
                                if (not link.startswith("https://www.google.com/") and 
                                    link not in all_links):
                                    all_links.add(link)
                                    new_unique_links += 1
                            
                            after_count = len(all_links)
                            logger.info(f"{city}: {direction} attempt {attempt} - Found {len(new_links)} links ({new_unique_links} new), Total: {len(all_links)}")
                        else:
                            logger.warning(f"{city}: {direction} attempt {attempt} - Could not perform search in area")
                    else:
                        logger.warning(f"{city}: {direction} attempt {attempt} - Drag simulation failed")
                    
                    # Continue from latest position for next attempt in same direction
                    # No need to return to center between attempts in the same direction
                    if attempt < self.config["max_gps_shifts"]:
                        logger.info(f"{city}: Continuing from latest position for next {direction} attempt")
                        await asyncio.sleep(1)

            logger.info(f"{city}: Drag-based scraping completed. Total unique links: {len(all_links)}")
            return list(all_links)

        except Exception as e:
            logger.error(f"{city}: Error during drag-based scraping: {e}")
            return list(all_links)

    async def scrape_city(self, city: str) -> List[str]:
        """Main method to scrape city with drag simulation using dedicated browser instance"""
        url = f"https://www.google.com/maps/search/softwareunternehmen+in+der+N%C3%A4he+von+{city}"
        
        browser = None
        try:
            logger.info(f"Starting scrape for city: {city}")
            
            browser = await launch(
                headless=self.config["headless"],
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--disable-accelerated-2d-canvas",
                    "--no-first-run",
                    "--no-zygote",
                    "--disable-gpu"
                ],
                executablePath=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            )
            
            page = await browser.newPage()
            await page.setViewport({'width': 1366, 'height': 768})
            await stealth(page)
            
            # Perform drag-based scraping
            links = await self.scrape_with_drag_simulation(city, url, page)
            return links
            
        except Exception as e:
            logger.error(f"{city}: Error during scraping: {e}")
            return []
            
        finally:
            if browser:
                await browser.close()
                logger.info(f"{city}: Browser closed")

    async def save_links(self, city: str, links: List[str]):
        """Save links to a city-specific file"""
        filename = f'{datetime.now().strftime("%Y%m%d_%H%M%S")}_{city.replace(" ", "_")}_links.txt'
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for link in links:
                    f.write(f'{link}\n')
            logger.info(f"{city}: Saved {len(links)} links to {filename}")
            return filename
        except Exception as e:
            logger.error(f"{city}: Error saving links: {e}")
            return None

async def process_city(scraper: CityScraper, city: str):
    """Process a single city: scrape links and save results"""
    links = await scraper.scrape_city(city)
    filename = await scraper.save_links(city, links)
    return city, len(links), filename

async def run_parallel_scraping():
    """Run scraping for all cities in parallel with limited concurrency"""
    scraper = CityScraper(CONFIG)
    
    # Semaphore to limit concurrent browser instances
    semaphore = asyncio.Semaphore(CONFIG["max_workers"])
    
    async def bounded_process(city):
        async with semaphore:
            return await process_city(scraper, city)
    
    logger.info(f"Starting parallel scraping for {len(cities)} cities with {CONFIG['max_workers']} workers")
    start_time = time.time()
    
    # Create tasks for all cities
    tasks = [bounded_process(city) for city in cities]
    
    # Wait for all tasks to complete
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Process results
    successful = 0
    total_links = 0
    for result in results:
        if isinstance(result, Exception):
            logger.error(f"City processing failed: {result}")
        else:
            city, link_count, filename = result
            logger.info(f"Completed {city}: {link_count} links")
            total_links += link_count
            successful += 1
    
    end_time = time.time()
    logger.info(f"City scraping completed. {successful}/{len(cities)} cities processed, {total_links} total links in {end_time - start_time:.2f} seconds")
    
    await scraper.close_session()
    return successful, total_links

# Email extraction functions (keep the same as your original parallel version)
def get_most_recent_txt_files(count=5):
    """Get the most recent .txt files in the current directory"""
    txt_files = glob.glob("*_links.txt")
    
    # Filter out our output files
    txt_files = [f for f in txt_files if not f.startswith('career_links') and not f.endswith('_processed.txt')]
    
    # Sort by modification time, most recent first
    txt_files.sort(key=os.path.getmtime, reverse=True)
    
    return txt_files[:count]

def read_urls_from_file(filename):
    """Read URLs from a text file"""
    urls = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                url = line.strip()
                if url and url.startswith(('http://', 'https://')):
                    urls.append(url)
    except Exception as e:
        logger.error(f"Error reading {filename}: {e}")
    
    return urls

def is_already_processed(url, processed_file):
    """Check if URL was already processed"""
    if not os.path.exists(processed_file):
        return False
    
    try:
        with open(processed_file, 'r', encoding='utf-8') as f:
            processed_urls = [line.split('|')[0].strip() for line in f if line.strip()]
            return url in processed_urls
    except:
        return False

def save_result(source_url, result_link, result_type, output_file):
    """Save result to file with append mode"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    with open(output_file, "a", encoding='utf-8') as f:
        f.write(f"{result_link}\n")

async def extract_emails(page) -> List[str]:
    """Extract email addresses from the page"""
    try:
        content = await page.content()
        # Regex pattern for email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, content)
        
        # Filter out common false positives
        filtered_emails = []
        for email in emails:
            if not any(domain in email.lower() for domain in ['example.com', 'domain.com', 'email.com']):
                filtered_emails.append(email)
        
        return list(set(filtered_emails))  # Remove duplicates
    except Exception as e:
        logger.error(f"Error extracting emails: {e}")
        return []

async def extract_contact_links(page) -> List[str]:
    """Extract contact-related links"""
    contact_links = []
    
    try:
        links = await page.querySelectorAllEval('a', '''elements => elements.map(el => ({
            href: el.href,
            text: el.innerText.toLowerCase(),
            class: el.className.toLowerCase(),
            id: el.id.toLowerCase()
        }))''')
        
        for link in links:
            href = link['href']
            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                continue
            
            try:
                absolute_url = urljoin(page.url, href)
                parsed_url = urlparse(absolute_url)
                
                if not parsed_url.scheme.startswith('http'):
                    continue
                
                url_path = parsed_url.path.lower()
                link_text = link['text']
                link_class = link['class']
                link_id = link['id']
                
                combined_text = f"{url_path} {link_text} {link_class} {link_id}"
                
                # Check for contact keywords
                for keyword in CONTACT_KEYWORDS:
                    if (keyword in url_path or 
                        keyword in link_text or 
                        keyword in link_class or
                        keyword in link_id):
                        contact_links.append(absolute_url)
                        break
            except:
                continue
    
    except Exception as e:
        logger.error(f"Error extracting contact links: {e}")
    
    return contact_links

def select_top_contact_links(links: List[str], max_links=5) -> List[str]:
    """Select the top most likely contact links"""
    if not links:
        return []
    
    # Remove duplicates while preserving order
    seen = set()
    unique_links = []
    for link in links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)
    
    # Prioritize links with specific contact-related paths
    priority_patterns = [
        '/contact', '/kontakt', '/impressum', '/imprint', 
        '/about', '/uber-uns', '/email', '/mail'
    ]
    
    prioritized_links = []
    other_links = []
    
    for link in unique_links:
        link_lower = link.lower()
        is_priority = any(pattern in link_lower for pattern in priority_patterns)
        
        if is_priority:
            prioritized_links.append(link)
        else:
            other_links.append(link)
    
    # Combine prioritized links with other links
    result_links = prioritized_links + other_links
    return result_links[:max_links]

async def find_email_address(page, url) -> tuple:
    """Find email address by searching main page and contact links"""
    visited_urls = set()
    
    async def search_page_for_emails(current_url):
        """Search a specific page for email addresses"""
        if current_url in visited_urls:
            return None
        visited_urls.add(current_url)
        
        try:
            logger.info(f"🔍 Searching: {current_url}")
            await page.goto(current_url, {'waitUntil': 'networkidle2', 'timeout': 30000})
            await asyncio.sleep(3)  # Wait for page to fully load
            
            # Look for email addresses
            emails = await extract_emails(page)
            if emails:
                best_email = emails[0]  # Take first email found
                logger.info(f"📧 Found email: {best_email}")
                return best_email
            
            return None
            
        except Exception as e:
            logger.error(f"🚨 Error processing {current_url}: {str(e)}")
            return None
    
    # Step 1: Search main page first
    email = await search_page_for_emails(url)
    if email:
        return email, "email"
    
    # Step 2: If no email on main page, find and search contact links
    try:
        await page.goto(url, {'waitUntil': 'networkidle2', 'timeout': 30000})
        await asyncio.sleep(3)
        
        contact_links = await extract_contact_links(page)
        top_contact_links = select_top_contact_links(contact_links, 5)
        
        logger.info(f"🔗 Found {len(top_contact_links)} contact links to search")
        
        # Search each contact link for emails
        for i, contact_link in enumerate(top_contact_links, 1):
            logger.info(f"📋 Searching contact link {i}/{len(top_contact_links)}: {contact_link}")
            email = await search_page_for_emails(contact_link)
            if email:
                return email, "email"
            
            # Small delay between requests
            if i < len(top_contact_links):
                await asyncio.sleep(1)
        
        logger.info("❌ No email address found after searching all contact links")
        return "?", "not_found"
        
    except Exception as e:
        logger.error(f"🚨 Error processing main page {url}: {str(e)}")
        return "?", "error"

async def process_url_batch(url_batch, batch_id, output_file, processed_file):
    """Process a batch of URLs with a dedicated browser instance"""
    browser = await launch(
        headless=CONFIG["headless"],
        args=[
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage"
        ],
        executablePath=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    )
    
    try:
        page = await browser.newPage()
        await page.setViewport({'width': 1366, 'height': 768})
        await stealth(page)
        await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        
        processed_count = 0
        found_count = 0
        
        for i, url in enumerate(url_batch, 1):
            # Skip if already processed
            if is_already_processed(url, processed_file):
                logger.info(f"⏭️ Skipping already processed: {url}")
                continue
            
            logger.info(f"📊 Batch {batch_id}: {i}/{len(url_batch)}")
            logger.info(f"🌐 Processing: {url}")
            
            # Find email address
            result_email, result_type = await find_email_address(page, url)
            
            # Save result
            if result_email != "?" and not 'png' in result_email:
                save_result(url, result_email, result_type, output_file)
                found_count += 1
            
            # Mark as processed regardless of result
            save_result(url, result_email, result_type, processed_file)
            processed_count += 1
            
            # Small delay between sites
            if i < len(url_batch):
                await asyncio.sleep(2)
        
        logger.info(f"✅ Batch {batch_id} complete: Processed {processed_count}, Found {found_count}")
        return processed_count, found_count
        
    finally:
        await browser.close()

async def run_email_extraction():
    """Run email extraction with parallel processing"""
    # Get recent text files
    recent_files = get_most_recent_txt_files()
    logger.info(f"Found {len(recent_files)} recent text files: {recent_files}")
    
    if not recent_files:
        logger.info("No recent .txt files found!")
        return 0, 0
    
    # Collect all URLs from recent files
    all_urls = []
    for file in recent_files:
        urls = read_urls_from_file(file)
        logger.info(f"Found {len(urls)} URLs in {file}")
        all_urls.extend(urls)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_urls = []
    for url in all_urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)
    
    logger.info(f"Total unique URLs to process: {len(unique_urls)}")
    
    if not unique_urls:
        logger.info("No URLs found to process!")
        return 0, 0
    
    output_ts = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    # Files for output and tracking
    output_file = f"{output_ts}_mails.txt"
    processed_file = "processed_urls.txt"
    
    # Split URLs into batches for parallel processing
    batch_size = max(1, len(unique_urls) // CONFIG["max_email_workers"])
    url_batches = [unique_urls[i:i + batch_size] for i in range(0, len(unique_urls), batch_size)]
    
    logger.info(f"Split {len(unique_urls)} URLs into {len(url_batches)} batches for parallel processing")
    
    # Create tasks for each batch
    tasks = []
    for i, batch in enumerate(url_batches):
        task = process_url_batch(batch, i + 1, output_file, processed_file)
        tasks.append(task)
    
    # Run batches in parallel with semaphore to limit concurrent browsers
    semaphore = asyncio.Semaphore(CONFIG["max_email_workers"])
    
    async def bounded_process(batch_id, batch):
        async with semaphore:
            return await process_url_batch(batch, batch_id, output_file, processed_file)
    
    # Create bounded tasks
    bounded_tasks = [bounded_process(i + 1, batch) for i, batch in enumerate(url_batches)]
    
    # Execute all batches in parallel
    start_time = time.time()
    results = await asyncio.gather(*bounded_tasks)
    end_time = time.time()
    
    # Calculate totals
    total_processed = sum(result[0] for result in results)
    total_found = sum(result[1] for result in results)
    
    logger.info(f"\n🎉 Email extraction complete!")
    logger.info(f"⏱️  Time taken: {end_time - start_time:.2f} seconds")
    logger.info(f"✅ Total processed: {total_processed} URLs")
    logger.info(f"✅ Found emails: {total_found}")
    logger.info(f"📁 Results saved to: {output_file}")
    logger.info(f"📁 Processed URLs tracked in: {processed_file}")
    
    return total_processed, total_found

async def main():
    """Main function that runs city scraping first, then email extraction"""
    try:
        # Step 1: Run city scraping in parallel
        logger.info("🚀 Starting parallel city scraping phase...")
        successful_cities, total_links = await run_parallel_scraping()
        
        if successful_cities > 0:
            logger.info(f"🏙️ City scraping completed! {successful_cities} cities processed, {total_links} total links found")
            logger.info("Starting email extraction...")
            
            # Step 2: Run email extraction with parallel processing
            total_processed, total_found = await run_email_extraction()
            
            logger.info(f"🎊 All tasks completed! Processed {total_processed} URLs, found {total_found} emails")
        else:
            logger.error("❌ City scraping failed, skipping email extraction")
            
    except Exception as e:
        logger.error(f"💥 Unexpected error in main: {e}")
    except KeyboardInterrupt:
        logger.info("⏹️ Process interrupted by user")

if __name__ == "__main__":
    asyncio.run(main())